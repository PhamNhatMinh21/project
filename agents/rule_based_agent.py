"""Agent suy luận tập luật lâm sàng tường minh và phát hiện xung đột với CNN."""

from typing import Any, Dict, List
from agents.bilingual import RULE_LEVEL_VI, RULE_TEXTS
from agents.schemas import AgentMessage, BaseAgent


class RuleBasedAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="RuleBasedAgent", model_version="clinical_rules_v1.0")

    # Đánh giá các luật nguy cơ chuyển hóa/tim mạch và đối chiếu chéo với dự đoán CNN
    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        validated = context.get("validated_data", {})
        features = validated.get("cleaned_features", {})
        approx_age = validated.get("approx_age_years", 45)
        dl_out = context.get("dl_prediction", {})
        lang = "en" if str(context.get("lang", "en")).strip().lower() == "en" else "vi"

        if not features:
            return AgentMessage(
                request_id=request_id,
                agent=self.name,
                status="error",
                payload={"error": "No validated patient features available for rule evaluation."},
                model_version=self.model_version,
            )

        triggered: List[Dict[str, str]] = []
        risk_points = 0.0

        def add_rule(rule_id: str, severity: str, condition: str, points: float = 0.0) -> None:
            nonlocal risk_points
            risk_points += points
            msg_pair = RULE_TEXTS.get(rule_id, {})
            triggered.append({
                "rule_id": rule_id,
                "severity": severity,
                "condition": condition,
                "message": msg_pair.get(lang, msg_pair.get("en", rule_id)),
            })

        high_bp = features.get("HighBP", 0.0) == 1.0 # huyết áp cao
        high_chol = features.get("HighChol", 0.0) == 1.0 # béo phì
        bmi = float(features.get("BMI", 22.0))
        smoker = features.get("Smoker", 0.0) == 1.0
        stroke = features.get("Stroke", 0.0) == 1.0 # đột quỵ
        heart_dis = features.get("HeartDiseaseorAttack", 0.0) == 1.0
        phys_act = features.get("PhysActivity", 1.0) == 1.0 #hđ thể chất
        gen_hlth = float(features.get("GenHlth", 2.0)) # sức khỏe tổng quát
        diff_walk = features.get("DiffWalk", 0.0) == 1.0 # có khó khăn khi đi lại ko
        age_cat = float(features.get("Age", 5.0))

        # Nhóm luật hội chứng chuyển hóa và BMI (R1 - R3)
        if high_bp and high_chol and bmi >= 30.0:
            add_rule("R1_METABOLIC_TRIAD", "HIGH", f"HighBP=1 AND HighChol=1 AND BMI={bmi:.1f} (>=30)", 0.40)
        elif (high_bp and high_chol) or (high_bp and bmi >= 28.0) or (high_chol and bmi >= 28.0):
            add_rule("R2_DUAL_METABOLIC_RISK", "MEDIUM", f"HighBP={int(high_bp)}, HighChol={int(high_chol)}, BMI={bmi:.1f}", 0.25)

        if bmi >= 35.0:
            add_rule("R3_SEVERE_OBESITY", "HIGH", f"BMI={bmi:.1f} >= 35.0", 0.25)
        elif bmi >= 25.0 and not (high_bp and high_chol and bmi >= 30.0):
            add_rule("R3B_OVERWEIGHT", "LOW", f"BMI={bmi:.1f} >= 25.0", 0.10)

        # Nhóm luật tiền sử tim mạch, tuổi tác và hút thuốc (R4 - R6)
        if stroke or heart_dis:
            add_rule("R4_CARDIOVASCULAR_HISTORY", "HIGH", f"Stroke={int(stroke)} OR HeartDisease={int(heart_dis)}", 0.25)
        if age_cat >= 8.0 and (not phys_act or diff_walk or gen_hlth >= 4.0):
            age_unit = "tuổi" if lang == "vi" else "yrs"
            add_rule("R5_AGE_FUNCTIONAL_DECLINE", "MEDIUM", f"AgeCat={int(age_cat)} (~{approx_age} {age_unit}), GenHlth={int(gen_hlth)}", 0.20)
        if smoker and (high_bp or high_chol or heart_dis):
            add_rule("R6_SMOKING_VASCULAR_SYNERGY", "MEDIUM", "Smoker=1 AND (HighBP=1 OR HighChol=1 OR HeartDisease=1)", 0.15)

        rule_score = round(min(1.0, risk_points), 4)
        rule_level = (
            "Very High" if rule_score >= 0.65
            else "High" if rule_score >= 0.45
            else "Moderate" if rule_score >= 0.20
            else "Low"
        )
        rule_level_display = RULE_LEVEL_VI.get(rule_level, rule_level) if lang == "vi" else rule_level

        # Đối chiếu xung đột giữa CNN và tập luật (R0, R7, R8)
        dl_available = (
            not context.get("dl_failed", False)
            and bool(dl_out)
            and ("error" not in dl_out)
            and ("score" in dl_out)
            and ("prediction" in dl_out)
        )
        conflict = False
        if dl_available:
            dl_pred = dl_out.get("prediction", 0)
            dl_score = float(dl_out.get("score", 0.0))
            dl_uncertain = bool(dl_out.get("is_uncertain", False))
            if dl_pred == 0 and rule_score >= 0.50:
                conflict = True
                add_rule("R7_DL_RULE_CONFLICT_FALSE_NEGATIVE_GUARD", "HIGH", f"CNN=0 ({dl_score:.2f}) vs Rule={rule_score:.2f} ({rule_level_display})") # âm tính giả
            elif dl_pred == 1 and dl_score >= 0.65 and rule_score < 0.15:
                conflict = True
                add_rule("R8_DL_RULE_CONFLICT_REVIEW", "MEDIUM", f"CNN=1 ({dl_score:.2f}) vs Rule={rule_score:.2f}") # lạ
        else:
            dl_uncertain = True
            add_rule("R0_DL_UNAVAILABLE_FAILSAFE", "HIGH", "DLPredictionAgent unavailable") # CNN hỏng, ko dự đoán

        requires_review = bool(
            (not dl_available) or conflict or dl_uncertain
            or rule_level in ("High", "Very High") or stroke or heart_dis
        )

        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "dl_available": dl_available,
                "rule_risk_score": rule_score,
                "rule_risk_level": rule_level,
                "rule_risk_level_display": rule_level_display,
                "triggered_rules_count": len(triggered),
                "triggered_rules": triggered,
                "conflict_with_dl": conflict,
                "requires_human_review": requires_review,
            },
            evidence=triggered,
            model_version=self.model_version,
        )
