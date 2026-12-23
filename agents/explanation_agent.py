"""Agent tổng hợp báo cáo giải thích lâm sàng có dẫn chứng và khuyến cáo an toàn."""

import os
from typing import Any, Dict, List
from agents.bilingual import display_entity, display_relation, tr
from agents.schemas import AgentMessage, BaseAgent


class ExplanationAgent(BaseAgent):
    def __init__(self, use_llm: bool = False):
        super().__init__(name="ExplanationAgent", model_version="grounded_explainer_v1.0")
        self.use_llm = use_llm
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = os.getenv("GEMINI_MODEL_NAME", "gemini-3.5-flash-lite")

    # Dựng báo cáo chuẩn 5 mục tách biệt dự đoán CNN, luật lâm sàng, đồ thị tri thức, RL và miễn trừ y khoa
    def _build_structured_report(self, context: Dict[str, Any]) -> str:
        validated = context.get("validated_data", {})
        dl_out = context.get("dl_prediction", {})
        rule_out = context.get("rule_evaluation", {})
        kg_out = context.get("kg_rag_result", {})
        rl_out = context.get("rl_recommendation", {})
        agg = context.get("coordinator_aggregation", {})
        question = str(context.get("user_question", "")).strip()
        lang = str(context.get("lang", "en")).strip().lower()
        vi = lang != "en"

        risks = validated.get("active_risk_factors_vi" if vi else "active_risk_factors_en") or validated.get("active_risk_factors", [])
        age = validated.get("approx_age_years", "N/A")
        bmi = validated.get("cleaned_features", {}).get("BMI", 0.0)
        final_level = agg.get("final_risk_level_display") if vi else agg.get("final_risk_level", "Undetermined")
        dl_ok = bool(agg.get("dl_available", "error" not in dl_out and "score" in dl_out))
        score = dl_out.get("score")
        stage = dl_out.get("predicted_stage_label", "Chưa xác định" if vi else "Undetermined (1D-CNN Unavailable)")

        lines: List[str] = [
            "## BÁO CÁO HỖ TRỢ QUYẾT ĐỊNH LÂM SÀNG & TƯ VẤN ĐÁI THÁO ĐƯỜNG" if vi
            else "## DIABETES CLINICAL DECISION SUPPORT & CONSULTATION REPORT"
        ]
        if question:
            q_lbl = "Câu hỏi tư vấn" if vi else "User Consultation Query"
            lines.append(f"**{q_lbl}:** *\"{question}\"*")
        lines.append("\n### 1. Đánh giá từ tổ hợp mạng 1D-CNN" if vi else "\n### 1. Deep Learning Ensemble Assessment")

        if dl_ok and score is not None:
            lines.append(
                f"- **Kết luận nguy cơ hệ thống:** **{final_level}** (Xác suất đồng thuận CNN: `{float(score):.2%}`, Mức độ: **{stage}**)." if vi
                else f"- **System Risk Decision:** **{final_level}** (CNN Consensus Probability: `{float(score):.2%}`, Stage: **{stage}**)."
            )
        else:
            err = dl_out.get("error", "DLPredictionAgent failed.")
            lines.append(
                f"- **Kết luận nguy cơ (Chế độ khóa an toàn):** **{final_level}** (1D-CNN không khả dụng: `{err}`)." if vi
                else f"- **System Risk Decision (Fail-Safe Mode):** **{final_level}** (1D-CNN Unavailable: `{err}`)."
            )

        risk_str = ", ".join(risks) if risks else ("Không ghi nhận yếu tố nguy cơ lớn" if vi else "No major clinical risk factors detected")
        lines.append(
            f"- **Tóm tắt chỉ số bệnh nhân:** Tuổi ~`{age}`, BMI = `{bmi:.1f}`, Yếu tố nguy cơ (`{len(risks)}`): {risk_str}." if vi
            else f"- **Patient Clinical Summary:** Age ~`{age}` yrs, BMI = `{bmi:.1f}`, Active Risk Factors (`{len(risks)}`): {risk_str}."
        )

        bd = dl_out.get("model_breakdown", {})
        cohort_specs = [
            ("Model 1", "BRFSS 2015", bd.get("model_1_ds1_brfss2015", {}), 253680),
            ("Model 2", "BRFSS 2021", bd.get("model_2_ds2_brfss2021", {}), 433323),
            ("Model 3", "Balanced 300k", bd.get("model_3_ds3_balanced300k", {}), 300000),
        ]
        if all(item[2] for item in cohort_specs):
            lines.append("- **Dự đoán chi tiết từng mô hình (`TabularCNN1D_3Layer`):**" if vi else "- **Individual 1D-CNN Cohort Predictions (`TabularCNN1D_3Layer`):**")
            for idx, (m_lbl, ds_lbl, m_info, def_rows) in enumerate(cohort_specs, 1):
                rows = m_info.get("dataset_rows", def_rows)
                cls_lbl = ("Dương tính" if int(m_info.get("prediction", 0)) == 1 else "Âm tính") if vi else f"Class `{m_info.get('prediction', 0)}`"
                unit_s = "mẫu" if vi else "samples"
                lines.append(f"  {idx}. `{m_lbl}` *({ds_lbl} - {rows:,} {unit_s})*: `{m_info.get('probability', 0.0):.2%}` ({cls_lbl}).")
            agree_lbl = "Mức đồng thuận giữa 3 mô hình" if vi else "Inter-Model Agreement"
            lines.append(f"- **{agree_lbl}:** `{dl_out.get('positive_votes', '0/3')}` ($\\sigma = {dl_out.get('model_std_dev', 0.0):.4f}$).")

        triggered = rule_out.get("triggered_rules", [])
        rule_lvl = rule_out.get("rule_risk_level_display") if vi else rule_out.get("rule_risk_level", "Low")
        lines.extend([
            "\n### 2. Đánh giá theo Tập luật lâm sàng tường minh" if vi else "\n### 2. Explicit Clinical Rule Evaluation",
            f"- **Mức nguy cơ theo luật:** **{rule_lvl}** (Điểm: `{rule_out.get('rule_risk_score', 0.0):.2f}`, Kích hoạt: `{len(triggered)}`)." if vi
            else f"- **Rule-Based Risk Level:** **{rule_lvl}** (Score: `{rule_out.get('rule_risk_score', 0.0):.2f}`, Triggered: `{len(triggered)}`).",
        ])
        if triggered:
            for r in triggered:
                lines.append(f"  - **[{r['rule_id']} - {r['severity']}]** ({r['condition']}): {r['message']}")
        else:
            lines.append("  - Không phát hiện cảnh báo nguy cơ cao từ tập luật." if vi else "  - No high-risk clinical rules were triggered.")

        if agg.get("requires_human_review", not dl_ok):
            lines.append(
                "- **Cờ kiểm tra chuyên khoa (`requires_human_review = True`):** Khuyến nghị bác sĩ chuyên khoa xem xét trực tiếp." if vi
                else "- **Human Review Flag (`requires_human_review = True`):** Direct review by a qualified healthcare professional is recommended."
            )

        lines.append("\n### 3. Dẫn chứng Đồ thị tri thức & Đoạn văn y khoa" if vi else "\n### 3. Medical Knowledge Graph & Passage Evidence")
        kb_stats = kg_out.get("kb_stats", {})
        if kb_stats:
            lines.append(
                f"- **Trạng thái KB:** `{kb_stats.get('neo4j_connection_status', 'N/A')}` | "
                f"{'Cạnh Neo4j khớp' if vi else 'Live Matched Edges'}: `{kb_stats.get('neo4j_live_matched_edges', 0)}`"
            )

        gemini_ans = str(kg_out.get("gemini_rag_answer", "")).strip()
        if gemini_ans:
            lines.append("- **Tóm tắt tư vấn có dẫn chứng:**" if vi else "- **Grounded Consultation Summary:**")
            lines.extend(f"  > {ln.strip()}" for ln in gemini_ans.splitlines() if ln.strip())

        src_lbl = "Nguồn" if vi else "Source"
        for idx, fact in enumerate(kg_out.get("one_hop_triples", [])[:5], 1):
            s_disp = display_entity(fact["subject"], lang)
            p_disp = display_relation(fact["predicate"], lang)
            o_disp = display_entity(fact["object"], lang)
            lines.append(f"  - `[KG-{idx}]` **{s_disp}** -> *{p_disp}* -> **{o_disp}**: {fact.get('evidence', '')} ([{src_lbl}]({fact.get('source_url', '#')}))")
        for idx, fact in enumerate(kg_out.get("two_hop_triples", [])[:2], 1):
            v_disp = display_entity(fact.get("via", ""), lang)
            s_disp = display_entity(fact["subject"], lang)
            p_disp = display_relation(fact["predicate"], lang)
            o_disp = display_entity(fact["object"], lang)
            lines.append(f"  - `[2HOP-{idx}]` **{v_disp}** -> **{s_disp}** -> *{p_disp}* -> **{o_disp}**: {fact.get('evidence', '')}")
        for idx, doc in enumerate(kg_out.get("passages", [])[:3], 1):
            snip = doc.get("text", "")
            snip = (snip[:260].rstrip() + "...") if len(snip) > 260 else snip
            lines.append(f"  - `[DOC-{idx}]` *{doc.get('title', '')} - {doc.get('section', '')}*: \"{snip}\" ([{src_lbl}]({doc.get('source_url', '#')}))")

        if rl_out:
            lines.extend([
                "\n### 4. Lộ trình theo dõi & Giáo dục sức khỏe (RLAgent)" if vi else "\n### 4. Simulated Follow-up & Educational Pathway",
                f"- **{'Lịch tái khám đề xuất' if vi else 'Follow-up Schedule'}:** {rl_out.get('recommended_followup', '')}",
                f"- **{'Nội dung giáo dục' if vi else 'Education Module'}:** {rl_out.get('recommended_education_module', '')}",
                f"- **{'Cơ sở đề xuất' if vi else 'Rationale'}:** {rl_out.get('action_rationale', '')}",
            ])

        lines.extend([
            "\n### 5. Khuyến cáo an toàn lâm sàng" if vi else "\n### 5. Clinical Safety Disclaimer",
            tr(
                lang,
                "> **Khuyến cáo tham khảo:** Hệ thống hỗ trợ sàng lọc và tra cứu thông tin y khoa, **không thay thế chẩn đoán hoặc đơn thuốc của bác sĩ**. "
                "Chẩn đoán xác định đái tháo đường cần thực hiện xét nghiệm máu tại cơ sở y tế (FPG >= 126 mg/dL, 2h-OGTT >= 200 mg/dL hoặc HbA1c >= 6.5%).",
                "> **Disclaimer:** This decision-support prototype is for screening and educational reference only, "
                "**not a substitute for formal medical diagnosis or physician prescription**. "
                "Confirming diabetes requires certified laboratory tests (FPG >= 126 mg/dL, 2h-OGTT >= 200 mg/dL, or HbA1c >= 6.5%).",
            ),
        ])
        return "\n".join(lines)

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        report = self._build_structured_report(context)
        kg_out = context.get("kg_rag_result", {})
        llm_summary = ""

        if self.use_llm and self.gemini_api_key:
            try:
                from google import genai
                client = genai.Client(api_key=self.gemini_api_key)
                lang_name = "English" if str(context.get("lang", "en")).strip().lower() == "en" else "Vietnamese"
                prompt = (
                    f"Based strictly on the structured report below, write a concise 4-sentence executive summary in {lang_name} "
                    "preserving citation tags [KG-...] without unverified claims:\n\n" + report
                )
                llm_summary = (client.models.generate_content(model=self.gemini_model, contents=prompt).text or "").strip()
            except Exception:
                llm_summary = ""

        final_text = f"### Executive Summary\n{llm_summary}\n\n---\n\n{report}" if llm_summary else report
        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "explanation_report": final_text,
                "used_llm_synthesis": bool(llm_summary),
                "citations_count": len(kg_out.get("one_hop_triples", [])) + len(kg_out.get("passages", [])),
                "safety_disclaimer_included": True,
            },
            model_version=self.model_version,
        )
