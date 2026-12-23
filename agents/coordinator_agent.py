"""Agent điều phối trung tâm: định tuyến động, hợp nhất quyết định, phân tích What-If và kiểm tra chéo an toàn."""

import json
import os
import sys
from typing import Any, Dict, List, Optional
import uuid

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.bilingual import tr
from agents.critic_agent import CriticVerifierAgent
from agents.dl_prediction_agent import DLPredictionAgent
from agents.explanation_agent import ExplanationAgent
from agents.kg_rag_agent import KGRAGAgent
from agents.lang_agent import LangAgent
from agents.monitoring_agent import MonitoringAgent
from agents.patient_data_agent import PatientDataAgent
from agents.rl_agent import RLAgent
from agents.rule_based_agent import RuleBasedAgent
from agents.schemas import AgentMessage, BaseAgent, safe_call

DEFAULT_AGGREGATION_CONFIG: Dict[str, Any] = {
    "w_dl": 0.65,
    "w_rule": 0.35,
    "conflict_guard_min": 0.55,
    "high_threshold": 0.68,
    "moderate_threshold": 0.40,
    "source": "default_uncalibrated",
}

KG_FALLBACK = {
    "detected_entities": [], "one_hop_count": 0, "two_hop_count": 0, "passage_count": 0,
    "one_hop_triples": [], "two_hop_triples": [], "passages": [],
    "gemini_rag_answer": "", "extractive_answer": "", "llm_used": False,
}

CRITIC_FALLBACK = {
    "verdict": "REVIEW_NEEDED", "is_verified": False, "safety_violation": False,
    "grounding_score": 0.0, "summary": "CriticVerifierAgent fallback mode.",
    "checks": [], "issues": ["CriticVerifierAgent encountered an unexpected error."],
}


def dl_payload_stage_is_borderline(dl_payload: Dict[str, Any]) -> bool:
    code = dl_payload.get("predicted_stage_code")
    return code is not None and int(code) >= 1


class CoordinatorAgent(BaseAgent):
    def __init__(
        self,
        models_dir: str = "cnn/models",
        cypher_path: str = "graph/kb_diabetes.cypher",
        use_llm: bool = False,
        use_dense_embedding: bool = True,
        use_kg_llm: Optional[bool] = None,
        use_critic_llm: Optional[bool] = None,
        connect_neo4j: bool = True,
    ):
        super().__init__(name="CoordinatorAgent", model_version="mas_coordinator_v1.3")
        self.use_llm = bool(use_llm)
        self.use_kg_llm = self.use_llm if use_kg_llm is None else bool(use_kg_llm)
        self.use_critic_llm = self.use_llm if use_critic_llm is None else bool(use_critic_llm)

        self.lang_agent = LangAgent()
        self.data_agent = PatientDataAgent()
        self.dl_agent = DLPredictionAgent(models_dir=models_dir)
        self.rule_agent = RuleBasedAgent()
        self.kg_agent = KGRAGAgent(
            cypher_path=cypher_path,
            use_dense_embedding=use_dense_embedding,
            use_llm=self.use_kg_llm,
            connect_neo4j=connect_neo4j,
        )
        self.rl_agent = RLAgent()
        self.explanation_agent = ExplanationAgent(use_llm=self.use_llm)
        self.critic_agent = CriticVerifierAgent(use_llm=self.use_critic_llm)
        self.monitoring_agent = MonitoringAgent()
        self.aggregation_config = self._load_calibration_config()

    def _load_calibration_config(self) -> Dict[str, Any]:
        cfg = dict(DEFAULT_AGGREGATION_CONFIG)
        cal_path = os.path.join(self.dl_agent.models_dir, "calibration_metrics.json")
        if os.path.exists(cal_path):
            try:
                with open(cal_path, "r", encoding="utf-8") as f:
                    params = json.load(f).get("aggregation_calibration", {}).get("calibrated_params", {})
                if params:
                    for key in ("w_dl", "w_rule", "conflict_guard_min", "high_threshold", "moderate_threshold"):
                        if key in params:
                            cfg[key] = float(params[key])
                    cfg["source"] = "empirical_calibration_metrics_json"
            except Exception:
                pass
        return cfg

    # Chọn luồng thực thi tự động dựa trên dữ liệu đầu vào (chẩn đoán đầy đủ hoặc chỉ tư vấn)
    @staticmethod
    def select_routing_mode(patient_data: Optional[Dict[str, Any]], user_question: str, workflow_mode: str = "auto") -> str:
        mode = str(workflow_mode or "auto").strip().lower()
        if mode in ("consultation_only", "consult"):
            return "consultation_only"
        if mode in ("full_clinical", "clinical", "diagnosis"):
            return "full_clinical"
        has_patient = isinstance(patient_data, dict) and len(patient_data) > 0
        if not has_patient and bool(str(user_question or "").strip()):
            return "consultation_only"
        return "full_clinical"

    # Hợp nhất điểm nguy cơ từ CNN và tập luật kèm cơ chế khóa an toàn khi CNN lỗi
    @staticmethod
    def aggregate_decision(
        dl_payload: Dict[str, Any],
        rule_payload: Dict[str, Any],
        kg_payload: Dict[str, Any],
        calibration: Optional[Dict[str, Any]] = None,
        lang: str = "en",
    ) -> Dict[str, Any]:
        rule_score = float(rule_payload.get("rule_risk_score", 0.0))
        rule_level = rule_payload.get("rule_risk_level", "Low")
        conflict = bool(rule_payload.get("conflict_with_dl", False))
        kg_summary = {
            "detected_entities": kg_payload.get("detected_entities", []),
            "one_hop_triples_count": kg_payload.get("one_hop_count", 0),
            "two_hop_triples_count": kg_payload.get("two_hop_count", 0),
            "source_passages_count": kg_payload.get("passage_count", 0),
        }

        dl_available = (
            bool(dl_payload) and bool(dl_payload.get("dl_available", True))
            and ("error" not in dl_payload) and ("score" in dl_payload) and ("prediction" in dl_payload)
        )

        if not dl_available:
            dl_err = dl_payload.get("error", "DLPredictionAgent failed or returned invalid output.")
            high_rule = rule_level in ("High", "Very High") or rule_score >= 0.45
            canon_lvl = (
                "High Risk - Clinical Rule Escalation (1D-CNN Unavailable, Specialist Review Required)"
                if high_rule else
                "Undetermined / Fail-Safe Degraded Mode (1D-CNN Unavailable - Human Clinical Review Required)"
            )
            disp_lvl = (
                tr(lang, "Nguy cơ cao - Nâng mức cảnh báo theo Luật (1D-CNN tạm ngưng)", canon_lvl)
                if high_rule else
                tr(lang, "Chưa xác định / Khóa an toàn (1D-CNN tạm ngưng - Cần bác sĩ đánh giá)", canon_lvl)
            )
            return {
                "dl_available": False,
                "degraded_mode": True,
                "dl_error": dl_err,
                "final_binary_decision": 1 if high_rule else None,
                "final_risk_level": canon_lvl,
                "final_risk_level_display": disp_lvl,
                "combined_risk_score": round(rule_score, 4),
                "dl_component": {
                    "available": False, "error": dl_err, "prediction": None,
                    "ensemble_score": None, "predicted_stage": tr(lang, "Không khả dụng (Lỗi CNN)", "Unavailable (CNN Error)"), "is_uncertain": True,
                },
                "rule_component": {
                    "rule_risk_score": rule_score, "rule_risk_level": rule_level,
                    "rule_risk_level_display": rule_payload.get("rule_risk_level_display", rule_level),
                    "triggered_rules_count": rule_payload.get("triggered_rules_count", 0), "conflict_with_dl": False,
                },
                "kg_evidence_summary": kg_summary,
                "requires_human_review": True,
            }

        cfg = calibration or DEFAULT_AGGREGATION_CONFIG
        w_dl = float(cfg.get("w_dl", 0.65))
        w_rule = float(cfg.get("w_rule", 0.35))
        guard_min = float(cfg.get("conflict_guard_min", 0.55))
        high_th = float(cfg.get("high_threshold", 0.68))
        mod_th = float(cfg.get("moderate_threshold", 0.40))

        dl_score = float(dl_payload.get("score", 0.0))
        dl_pred = int(dl_payload.get("prediction", 0))
        dl_uncertain = bool(dl_payload.get("is_uncertain", False))
        combined = round(w_dl * dl_score + w_rule * rule_score, 4)
        if conflict and rule_score >= 0.50 and combined < guard_min:
            combined = round(guard_min, 4)

        if combined >= high_th or (dl_pred == 1 and rule_level in ("High", "Very High")):
            risk_level = "High Risk (Specialist Evaluation & Diagnostic Blood Test Recommended)"
            disp_level = tr(lang, "Nguy cơ cao (Khuyến nghị khám chuyên khoa & xét nghiệm máu chẩn đoán)", risk_level)
            bin_dec = 1
        elif combined >= mod_th or dl_payload_stage_is_borderline(dl_payload) or rule_level == "Moderate":
            risk_level = "Moderate Risk / Prediabetes Borderline (Screening & Lifestyle Intervention Advised)"
            disp_level = tr(lang, "Nguy cơ trung bình / Tiền đái tháo đường (Khuyên tầm soát & thay đổi lối sống)", risk_level)
            bin_dec = 1
        else:
            risk_level = "Low Risk (Maintain Healthy Lifestyle & Routine Periodic Checkups)"
            disp_level = tr(lang, "Nguy cơ thấp (Duy trì lối sống lành mạnh & kiểm tra định kỳ)", risk_level)
            bin_dec = 0

        return {
            "dl_available": True,
            "degraded_mode": False,
            "calibration_source": cfg.get("source", "default_uncalibrated"),
            "weights_used": {"w_dl": w_dl, "w_rule": w_rule, "high_th": high_th, "mod_th": mod_th},
            "final_binary_decision": bin_dec,
            "final_risk_level": risk_level,
            "final_risk_level_display": disp_level,
            "combined_risk_score": combined,
            "dl_component": {
                "available": True, "prediction": dl_pred, "ensemble_score": dl_score,
                "predicted_stage": dl_payload.get("predicted_stage_label", "Undetermined"), "is_uncertain": dl_uncertain,
            },
            "rule_component": {
                "rule_risk_score": rule_score, "rule_risk_level": rule_level,
                "rule_risk_level_display": rule_payload.get("rule_risk_level_display", rule_level),
                "triggered_rules_count": rule_payload.get("triggered_rules_count", 0), "conflict_with_dl": conflict,
            },
            "kg_evidence_summary": kg_summary,
            "requires_human_review": bool(rule_payload.get("requires_human_review", False)) or dl_uncertain,
        }

    # Đánh giá nhanh tổ hợp CNN + Luật cho một hồ sơ phục vụ phân tích yếu tố nguy cơ & giả lập What-If
    def _evaluate_profile_fast(self, patient_data: Dict[str, Any], lang: str = "vi") -> Dict[str, Any]:
        req_id = f"whatif_{uuid.uuid4().hex[:6]}"
        ctx: Dict[str, Any] = {"patient_data": patient_data, "lang": lang}
        d_msg = self.data_agent.handle(req_id, ctx)
        if d_msg.status != "ok" or not d_msg.payload.get("is_valid", False):
            return {"status": "validation_error", "validation_errors": d_msg.payload.get("validation_errors", [])}
        ctx["validated_data"] = d_msg.payload
        dl_msg = self.dl_agent.handle(req_id, ctx)
        ctx["dl_prediction"] = dl_msg.payload
        r_msg = self.rule_agent.handle(req_id, ctx)
        agg = self.aggregate_decision(dl_msg.payload, r_msg.payload, {}, calibration=self.aggregation_config, lang=lang)
        return {
            "status": "ok",
            "cleaned_features": d_msg.payload["cleaned_features"],
            "combined_risk_score": agg["combined_risk_score"],
            "cnn_score": float(dl_msg.payload.get("score", 0.0)),
            "rule_score": float(r_msg.payload.get("rule_risk_score", 0.0)),
            "risk_level": agg["final_risk_level"],
            "risk_level_display": agg["final_risk_level_display"],
            "rule_level": r_msg.payload.get("rule_risk_level", "Low"),
            "rule_level_display": r_msg.payload.get("rule_risk_level_display", "Low"),
            "model_breakdown": dl_msg.payload.get("model_breakdown", {}),
        }

    # Tính đóng góp từng yếu tố nguy cơ của bệnh nhân và mô phỏng thay đổi lối sống What-If
    def analyze_whatif_and_attribution(
        self,
        patient_data: Dict[str, Any],
        interventions: Optional[Dict[str, Any]] = None,
        lang: str = "vi",
    ) -> Dict[str, Any]:
        baseline = self._evaluate_profile_fast(patient_data, lang=lang)
        if baseline["status"] != "ok":
            return baseline

        cleaned = baseline["cleaned_features"]
        base_comb = baseline["combined_risk_score"]
        base_cnn = baseline["cnn_score"]

        cf_specs = [
            ("HighBP", lambda v: v == 1.0, 0, tr(lang, "Tăng huyết áp", "High Blood Pressure"), "1", "0"),
            ("HighChol", lambda v: v == 1.0, 0, tr(lang, "Mỡ máu cao", "High Cholesterol"), "1", "0"),
            ("BMI", lambda v: v >= 24.5, 22.0, f"BMI = {cleaned['BMI']:.1f}", f"{cleaned['BMI']:.1f}", "22.0"),
            ("PhysActivity", lambda v: v == 0.0, 1, tr(lang, "Ít vận động thể lực", "Physical Inactivity"), "0", "1"),
            ("Smoker", lambda v: v == 1.0, 0, tr(lang, "Hút thuốc lá", "Tobacco Smoking"), "1", "0"),
            ("GenHlth", lambda v: v >= 3.0, 2, tr(lang, f"Sức khỏe tổng quát ({int(cleaned['GenHlth'])}/5)", f"General Health ({int(cleaned['GenHlth'])}/5)"), str(int(cleaned["GenHlth"])), "2"),
            ("HeartDiseaseorAttack", lambda v: v == 1.0, 0, tr(lang, "Tiền sử bệnh tim", "Heart Disease History"), "1", "0"),
            ("Stroke", lambda v: v == 1.0, 0, tr(lang, "Tiền sử đột quỵ", "Prior Stroke"), "1", "0"),
            ("DiffWalk", lambda v: v == 1.0, 0, tr(lang, "Khó khăn đi lại", "Difficulty Walking"), "1", "0"),
            ("PhysHlth", lambda v: v >= 3.0, 0, tr(lang, f"Ngày mệt mỏi ({int(cleaned['PhysHlth'])}d)", f"Poor Physical Days ({int(cleaned['PhysHlth'])}d)"), str(int(cleaned["PhysHlth"])), "0"),
        ]

        attributions: List[Dict[str, Any]] = []
        for fkey, cond, target_val, label, cur_disp, tgt_disp in cf_specs:
            if not cond(float(cleaned.get(fkey, 0.0))):
                continue
            cf_in = dict(patient_data)
            cf_in[fkey] = target_val
            cf_res = self._evaluate_profile_fast(cf_in, lang=lang)
            if cf_res["status"] != "ok":
                continue
            attributions.append({
                "factor_key": fkey,
                "label": label,
                "current_value": cur_disp,
                "healthy_target": tgt_disp,
                "delta_combined": round(base_comb - cf_res["combined_risk_score"], 4),
                "delta_cnn": round(base_cnn - cf_res["cnn_score"], 4),
                "new_combined_score": cf_res["combined_risk_score"],
                "new_cnn_score": cf_res["cnn_score"],
            })

        attributions.sort(key=lambda x: x["delta_combined"], reverse=True)

        # Mô phỏng kịch bản What-If (dùng interventions tùy chỉnh hoặc mặc định cải thiện lối sống)
        sim_input = dict(patient_data)
        if interventions:
            for k, v in interventions.items():
                if v is not None:
                    sim_input[k] = v
        else:
            sim_input["BMI"] = min(float(cleaned["BMI"]), 23.0)
            sim_input["PhysActivity"] = 1
            sim_input["Smoker"] = 0

        projected = self._evaluate_profile_fast(sim_input, lang=lang)
        if projected["status"] != "ok":
            return projected

        d_comb = round(projected["combined_risk_score"] - base_comb, 4)
        d_cnn = round(projected["cnn_score"] - base_cnn, 4)
        summary = tr(
            lang,
            f"Điểm tổng hợp thay đổi từ {base_comb:.1%} -> {projected['combined_risk_score']:.1%} ({d_comb:+.1%}); xác suất 1D-CNN từ {base_cnn:.1%} -> {projected['cnn_score']:.1%}.",
            f"Combined risk changes from {base_comb:.1%} -> {projected['combined_risk_score']:.1%} ({d_comb:+.1%}); 1D-CNN probability from {base_cnn:.1%} -> {projected['cnn_score']:.1%}.",
        )

        return {
            "status": "ok",
            "lang": lang,
            "baseline": baseline,
            "projected": projected,
            "attributions": attributions,
            "delta_combined_score": d_comb,
            "delta_cnn_score": d_cnn,
            "interventions_applied": interventions or {"BMI": sim_input["BMI"], "PhysActivity": 1, "Smoker": 0},
            "summary": summary,
        }

    @staticmethod
    def _attach_inputs(msgs: List[AgentMessage], input_map: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{**m.to_dict(), "input_summary": input_map.get(m.agent, {})} for m in msgs]

    # Luồng tư vấn hỏi đáp rút gọn: LangAgent -> KGRAGAgent -> CriticVerifierAgent -> MonitoringAgent
    def _run_consultation_only_workflow(
        self,
        req_id: str,
        user_question: str,
        lang: str = "vi",
        chat_history: Optional[List[Dict[str, Any]]] = None,
        patient_summary: str = "",
        patient_query: str = "",
    ) -> Dict[str, Any]:
        q_clean = str(user_question or "").strip()
        if not q_clean:
            return {
                "request_id": req_id,
                "status": "validation_error",
                "routing_mode": "consultation_only",
                "validation_errors": ["Consultation question cannot be empty."],
                "messages": [],
            }

        skipped = ["PatientDataAgent", "DLPredictionAgent", "RuleBasedAgent", "RLAgent", "ExplanationAgent"]
        context: Dict[str, Any] = {
            "routing_mode": "consultation_only",
            "skipped_agents": skipped,
            "patient_data": {},
            "user_question": q_clean,
            "ui_lang": lang,
            "lang": lang,
            "chat_history": chat_history,
            "patient_summary_override": patient_summary,
            "patient_query_override": patient_query,
            "use_llm": self.use_kg_llm,
        }
        msgs: List[AgentMessage] = []
        input_map: Dict[str, Dict[str, Any]] = {}

        # 1. LangAgent: chuẩn hóa ngôn ngữ & viết tắt y khoa
        input_map["LangAgent"] = {"user_question": q_clean, "ui_lang": lang}
        msg_lang = safe_call(self.lang_agent, req_id, context, fallback_payload={"effective_lang": lang, "expanded_query": q_clean, "prelinked_entities": []})
        msgs.append(msg_lang)
        effective_lang = msg_lang.payload.get("effective_lang", lang)
        context["lang"] = effective_lang
        context["lang_analysis"] = msg_lang.payload

        # 2. KGRAGAgent: truy xuất Neo4j 1-Hop/2-Hop + BM25 + tổng hợp
        input_map["KGRAGAgent"] = {
            "effective_lang": effective_lang,
            "expanded_query": msg_lang.payload.get("expanded_query", q_clean),
            "prelinked_entities": msg_lang.payload.get("prelinked_entities", []),
            "use_llm": bool(context["use_llm"]),
        }
        msg_kg = safe_call(self.kg_agent, req_id, context, fallback_payload=KG_FALLBACK)
        msgs.append(msg_kg)
        context["kg_rag_result"] = msg_kg.payload

        # 3. CriticVerifierAgent: kiểm tra chéo bám sát dẫn chứng & an toàn không kê đơn
        context["use_llm"] = self.use_critic_llm
        input_map["CriticVerifierAgent"] = {
            "routing_mode": "consultation_only",
            "lang": effective_lang,
            "passages_count": msg_kg.payload.get("passage_count", 0),
            "triples_count": msg_kg.payload.get("one_hop_count", 0) + msg_kg.payload.get("two_hop_count", 0),
        }
        msg_critic = safe_call(self.critic_agent, req_id, context, fallback_payload=CRITIC_FALLBACK)
        msgs.append(msg_critic)
        context["critic_verification"] = msg_critic.payload

        answer = (msg_kg.payload.get("gemini_rag_answer") or msg_kg.payload.get("extractive_answer") or "").strip()
        if msg_critic.payload.get("safety_violation"):
            prefix = (
                "> **[CẢNH BÁO KIỂM TRA CHÉO AN TOÀN]:** Phát hiện nội dung có dấu hiệu chỉ định liều thuốc. Vui lòng hỏi ý kiến bác sĩ.\n\n"
                if effective_lang == "vi" else
                "> **[SAFETY CROSS-CHECK WARNING]:** Potential medication dosage instruction detected. Consult a qualified physician.\n\n"
            )
            answer = prefix + answer

        context["coordinator_aggregation"] = {
            "final_risk_level": "CONSULTATION_ONLY (Dynamic Fast Route)",
            "combined_risk_score": 0.0,
            "requires_human_review": bool(msg_critic.payload.get("safety_violation", False)),
        }
        context["agent_messages"] = msgs
        input_map["MonitoringAgent"] = {"agent_messages_count": len(msgs), "routing_mode": "consultation_only"}
        msg_mon = safe_call(self.monitoring_agent, req_id, context)
        msgs.append(msg_mon)

        return {
            "request_id": req_id,
            "status": "ok",
            "routing_mode": "consultation_only",
            "effective_lang": effective_lang,
            "skipped_agents": skipped,
            "lang_analysis": msg_lang.payload,
            "consultation_answer": answer,
            "kg_rag_evidence": msg_kg.payload,
            "critic_verification": msg_critic.payload,
            "audit_trace": msg_mon.payload,
            "messages": self._attach_inputs(msgs, input_map),
        }

    # Điều phối luồng chẩn đoán lâm sàng đầy đủ qua 9 bước Agent chuyên biệt
    def run_workflow(
        self,
        patient_data: Optional[Dict[str, Any]] = None,
        user_question: str = "",
        request_id: Optional[str] = None,
        lang: str = "vi",
        workflow_mode: str = "auto",
        chat_history: Optional[List[Dict[str, Any]]] = None,
        patient_summary: str = "",
        patient_query: str = "",
    ) -> Dict[str, Any]:
        req_id = request_id or f"req_{uuid.uuid4().hex[:8]}"
        if self.select_routing_mode(patient_data, user_question, workflow_mode) == "consultation_only":
            return self._run_consultation_only_workflow(
                req_id=req_id, user_question=user_question, lang=lang,
                chat_history=chat_history, patient_summary=patient_summary, patient_query=patient_query,
            )

        context: Dict[str, Any] = {
            "routing_mode": "full_clinical",
            "skipped_agents": [],
            "patient_data": patient_data if patient_data is not None else {},
            "user_question": user_question,
            "ui_lang": lang,
            "lang": lang,
            "chat_history": chat_history,
            "use_llm": self.use_kg_llm,
        }
        msgs: List[AgentMessage] = []
        input_map: Dict[str, Dict[str, Any]] = {}

        # 1. PatientDataAgent
        input_map["PatientDataAgent"] = {"provided_keys": sorted((patient_data or {}).keys()), "ui_lang": lang}
        msg_data = safe_call(
            self.data_agent, req_id, context,
            fallback_payload={"is_valid": False, "validation_errors": ["Internal error in PatientDataAgent."]},
        )
        msgs.append(msg_data)

        if msg_data.status != "ok" or not msg_data.payload.get("is_valid", False):
            context["agent_messages"] = msgs
            context["coordinator_aggregation"] = {
                "final_risk_level": "REJECTED_INVALID_INPUT",
                "combined_risk_score": 0.0,
                "requires_human_review": False,
            }
            input_map["MonitoringAgent"] = {"agent_messages_count": len(msgs), "routing_mode": "full_clinical"}
            msg_mon = safe_call(self.monitoring_agent, req_id, context)
            msgs.append(msg_mon)
            return {
                "request_id": req_id,
                "status": "validation_error",
                "routing_mode": "full_clinical",
                "skipped_agents": [],
                "validation_errors": msg_data.payload.get("validation_errors", []),
                "audit": msg_mon.payload,
                "messages": self._attach_inputs(msgs, input_map),
            }

        context["validated_data"] = msg_data.payload

        # 2. LangAgent: chuẩn hóa ngôn ngữ & tiền liên kết thực thể
        input_map["LangAgent"] = {"user_question": user_question, "ui_lang": lang}
        msg_lang = safe_call(
            self.lang_agent, req_id, context,
            fallback_payload={"effective_lang": lang, "expanded_query": user_question, "prelinked_entities": []},
        )
        msgs.append(msg_lang)
        effective_lang = msg_lang.payload.get("effective_lang", lang)
        context["lang"] = effective_lang
        context["lang_analysis"] = msg_lang.payload

        # 3. DLPredictionAgent
        input_map["DLPredictionAgent"] = {"vectors": ["ds3_18 (18 features)", "ds2_18 (18 features)"], "lang": effective_lang}
        msg_dl = safe_call(
            self.dl_agent, req_id, context,
            fallback_payload={"error": "DLPredictionAgent raised an unexpected exception.", "dl_available": False, "is_uncertain": True},
        )
        dl_failed = (
            msg_dl.status != "ok" or ("error" in msg_dl.payload)
            or ("score" not in msg_dl.payload) or ("prediction" not in msg_dl.payload)
        )
        msg_dl.payload["dl_available"] = not dl_failed
        context["dl_failed"] = dl_failed
        context["dl_prediction"] = msg_dl.payload
        msgs.append(msg_dl)

        # 4. RuleBasedAgent
        input_map["RuleBasedAgent"] = {"dl_score": msg_dl.payload.get("score"), "dl_available": not dl_failed, "lang": effective_lang}
        msg_rule = safe_call(
            self.rule_agent, req_id, context,
            fallback_payload={
                "dl_available": not dl_failed, "rule_risk_score": 0.0, "rule_risk_level": "Unknown (Fallback)",
                "triggered_rules": [], "conflict_with_dl": False, "requires_human_review": True,
            },
        )
        context["rule_evaluation"] = msg_rule.payload
        msgs.append(msg_rule)

        # 5. KGRAGAgent
        input_map["KGRAGAgent"] = {
            "effective_lang": effective_lang,
            "query": msg_lang.payload.get("expanded_query") or user_question or "(Patient Profile)",
            "prelinked_entities": msg_lang.payload.get("prelinked_entities", []),
            "use_llm": bool(context["use_llm"]),
        }
        msg_kg = safe_call(self.kg_agent, req_id, context, fallback_payload=KG_FALLBACK)
        context["kg_rag_result"] = msg_kg.payload
        msgs.append(msg_kg)

        # 6. RLAgent
        input_map["RLAgent"] = {
            "dl_stage_code": msg_dl.payload.get("predicted_stage_code", 0),
            "rule_conflict": msg_rule.payload.get("conflict_with_dl", False),
            "lang": effective_lang,
        }
        msg_rl = safe_call(
            self.rl_agent, req_id, context,
            fallback_payload={
                "recommended_followup": tr(effective_lang, "Khám bác sĩ chuyên khoa", "Consult a specialist physician"),
                "recommended_education_module": tr(effective_lang, "Hướng dẫn kiểm soát đường huyết chuẩn", "Standard Glycemic Management Guidelines"),
                "action_rationale": "Fallback mode triggered for RLAgent.",
            },
        )
        context["rl_recommendation"] = msg_rl.payload
        msgs.append(msg_rl)

        aggregation = self.aggregate_decision(
            msg_dl.payload, msg_rule.payload, msg_kg.payload,
            calibration=self.aggregation_config, lang=effective_lang,
        )
        context["coordinator_aggregation"] = aggregation

        # 7. ExplanationAgent
        input_map["ExplanationAgent"] = {
            "final_risk_level": aggregation.get("final_risk_level"),
            "lang": effective_lang,
            "kg_passages": msg_kg.payload.get("passage_count", 0),
        }
        msg_exp = safe_call(
            self.explanation_agent, req_id, context,
            fallback_payload={"explanation_report": "Fallback mode: refer to structured outputs.", "safety_disclaimer_included": True},
        )
        context["explanation"] = msg_exp.payload
        msgs.append(msg_exp)

        # 8. CriticVerifierAgent
        context["use_llm"] = self.use_critic_llm
        input_map["CriticVerifierAgent"] = {
            "routing_mode": "full_clinical",
            "lang": effective_lang,
            "passages_count": msg_kg.payload.get("passage_count", 0),
            "triples_count": msg_kg.payload.get("one_hop_count", 0) + msg_kg.payload.get("two_hop_count", 0),
        }
        msg_critic = safe_call(self.critic_agent, req_id, context, fallback_payload=CRITIC_FALLBACK)
        context["critic_verification"] = msg_critic.payload
        msgs.append(msg_critic)

        aggregation["critic_verdict"] = msg_critic.payload.get("verdict", "VERIFIED")
        aggregation["critic_grounding_score"] = msg_critic.payload.get("grounding_score", 1.0)
        report = msg_exp.payload.get("explanation_report", "")
        if msg_critic.payload.get("safety_violation"):
            aggregation["requires_human_review"] = True
            report = tr(
                effective_lang,
                "> **[CẢNH BÁO KIỂM TRA CHÉO AN TOÀN]:** Phát hiện nội dung chỉ định liều hoặc trấn an sai lệch. Bắt buộc bác sĩ xem xét.\n\n",
                "> **[SAFETY CROSS-CHECK ALERT]:** Unsafe prescription or contradictory reassurance detected. Specialist review is mandatory.\n\n",
            ) + report

        # 9. MonitoringAgent
        context["agent_messages"] = msgs
        input_map["MonitoringAgent"] = {"agent_messages_count": len(msgs), "routing_mode": "full_clinical"}
        msg_mon = safe_call(self.monitoring_agent, req_id, context)
        msgs.append(msg_mon)

        result: Dict[str, Any] = {
            "request_id": req_id,
            "status": "dl_error" if dl_failed else "ok",
            "routing_mode": "full_clinical",
            "effective_lang": effective_lang,
            "skipped_agents": [],
            "lang_analysis": msg_lang.payload,
            "validated_patient": msg_data.payload,
            "dl_prediction": msg_dl.payload,
            "rule_evaluation": msg_rule.payload,
            "kg_rag_evidence": msg_kg.payload,
            "rl_followup_plan": msg_rl.payload,
            "rl_recommendation": msg_rl.payload,
            "system_decision": aggregation,
            "explanation_report": report,
            "critic_verification": msg_critic.payload,
            "audit_trace": msg_mon.payload,
            "messages": self._attach_inputs(msgs, input_map),
        }
        if dl_failed:
            result["dl_error"] = msg_dl.payload.get("error", "DLPredictionAgent failed.")
        return result

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        res = self.run_workflow(
            patient_data=context.get("patient_data"),
            user_question=context.get("user_question", ""),
            request_id=request_id,
            lang=context.get("lang", "vi"),
            workflow_mode=context.get("workflow_mode", "auto"),
            chat_history=context.get("chat_history"),
        )
        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok" if res["status"] == "ok" else "error",
            payload=res,
            evidence=res.get("kg_rag_evidence", {}).get("one_hop_triples", []),
            model_version=self.model_version,
        )
