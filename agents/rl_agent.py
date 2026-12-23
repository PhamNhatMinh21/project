"""Agent học tăng cường Q-Learning mô phỏng gợi ý lịch tái khám và giáo dục sức khỏe."""

import random
from typing import Any, Dict, List, Tuple
import numpy as np
from agents.bilingual import RL_ACTIONS_BILINGUAL, tr
from agents.schemas import AgentMessage, BaseAgent

RL_ACTIONS: Dict[int, Dict[str, str]] = {k: v["en"] for k, v in RL_ACTIONS_BILINGUAL.items()}


# Môi trường mô phỏng 12 trạng thái rời rạc
# g: Mức độ rủi ro CNN chấm
# m: Có bị chuyển hóa nặng ko
# c: Có xung đột CNN và RL ko
# 0: 6-12 tháng, 1: 1-3 tháng, 2: 1-2 tuần
class PatientFollowupSimEnv:
    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)
        self.states: List[Tuple[int, int, int]] = [(g, m, c) for g in (0, 1, 2) for m in (0, 1) for c in (0, 1)]
        self.state_to_idx = {s: i for i, s in enumerate(self.states)}
        self.num_states = len(self.states)
        self.num_actions = len(RL_ACTIONS)

    def compute_reward_and_next_state(self, state: Tuple[int, int, int], action: int) -> Tuple[float, Tuple[int, int, int]]:
        g, m, c = state
        ideal = 2 if (g == 2 or c == 1 or (g == 1 and m == 1)) else (1 if (g == 1 or m == 1) else 0)
        reward = 12.0 if action == ideal else (-15.0 * (ideal - action) if action < ideal else -4.0 * (action - ideal))

        # action: mức độ khẩn cấp, AI chọn
        # ideal: đáp án chuẩn
        next_g = g
        if action >= ideal and g > 0 and self.rng.random() < 0.65:
            next_g = max(0, g - 1)
        elif action < ideal and g < 2 and self.rng.random() < 0.70:
            next_g = min(2, g + 1)
        return reward, (next_g, m, c)


class RLAgent(BaseAgent):
    def __init__(self, episodes: int = 800, alpha: float = 0.15, gamma: float = 0.90, epsilon: float = 0.20):
        super().__init__(name="RLAgent", model_version="tabular_qlearning_sim_v1.0")
        self.env = PatientFollowupSimEnv(seed=42)
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.episodes = episodes
        self.q_table = np.zeros((self.env.num_states, self.env.num_actions), dtype=np.float32)
        self.training_avg_reward = 0.0
        self._train_q_learning()

    # Huấn luyện bảng Q-value bằng chiến lược epsilon-greedy
    def _train_q_learning(self) -> None:
        rng = random.Random(42)
        rewards: List[float] = []
        for _ in range(self.episodes):
            state = rng.choice(self.env.states)
            ep_reward = 0.0
            for _ in range(5):
                s_idx = self.env.state_to_idx[state]
                action = rng.randint(0, self.env.num_actions - 1) if rng.random() < self.epsilon else int(np.argmax(self.q_table[s_idx]))
                r, next_state = self.env.compute_reward_and_next_state(state, action)
                ns_idx = self.env.state_to_idx[next_state]
                td_error = r + self.gamma * float(np.max(self.q_table[ns_idx])) - float(self.q_table[s_idx, action])
                self.q_table[s_idx, action] += self.alpha * td_error
                state = next_state
                ep_reward += r
            rewards.append(ep_reward)
        self.training_avg_reward = round(float(np.mean(rewards[-100:])), 2)

    @staticmethod
    def _extract_discrete_state(context: Dict[str, Any]) -> Tuple[int, int, int]:
        feats = context.get("validated_data", {}).get("cleaned_features", {})
        dl_out = context.get("dl_prediction", {})
        rule_out = context.get("rule_evaluation", {})

        stage = max(0, min(2, int(dl_out.get("predicted_stage_code", 0))))
        metabolic_cnt = int(feats.get("HighBP", 0) == 1) + int(feats.get("HighChol", 0) == 1) + int(float(feats.get("BMI", 22.0)) >= 28.0)
        cardio = int(feats.get("Stroke", 0) == 1 or feats.get("HeartDiseaseorAttack", 0) == 1 or bool(rule_out.get("conflict_with_dl", False)))
        return (stage, int(metabolic_cnt >= 2), cardio)

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        lang = str(context.get("lang", "en")).strip().lower()
        lang_key = "en" if lang == "en" else "vi"
        state = self._extract_discrete_state(context)
        q_vals = self.q_table[self.env.state_to_idx[state]].tolist()
        best_idx = int(np.argmax(q_vals))
        plan = RL_ACTIONS_BILINGUAL[best_idx][lang_key]

        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "simulation_only": True,
                "mdp_state": {
                    "state_tuple": list(state),
                    "stage_level": state[0],
                    "metabolic_syndrome_flag": state[1],
                    "cardio_or_conflict_flag": state[2],
                },
                "q_values": {RL_ACTIONS[i]["code"]: round(float(q_vals[i]), 3) for i in range(self.env.num_actions)},
                "selected_action_index": best_idx,
                "recommended_followup": plan["followup_interval"],
                "recommended_education_module": plan["education_module"],
                "action_rationale": plan["description"],
                "training_avg_reward_last100": self.training_avg_reward,
                "safety_notice": tr(
                    lang,
                    "Đầu ra của RLAgent được mô phỏng từ MDP để xếp lịch theo dõi và giáo dục sức khỏe, tuyệt đối không kê đơn thuốc.",
                    "RLAgent outputs are generated from a synthetic Markov Decision Process simulation for follow-up scheduling and education only, never for medication prescription.",
                ),
            },
            model_version=self.model_version,
        )
