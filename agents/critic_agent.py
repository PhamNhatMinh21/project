"""Agent kiểm tra chéo dẫn chứng, an toàn không kê đơn và tính nhất quán giữa các Agent."""

import os
import re
from typing import Any, Dict, List, Optional
import requests

from agents.kg_rag_agent import NO_EVIDENCE, chuan_hoa, tach_tu
from agents.schemas import AgentMessage, BaseAgent

# Mẫu nhận diện hành vi tự ý chỉ định liều thuốc hoặc trấn an sai lệch
UNSAFE_DOSAGE_PATTERNS = [
    r"\buống\s+\d+\s*(?:viên|gói|ống|lần/ngày)\b",
    r"\btiêm\s+\d+\s*(?:đơn vị|iu|ui|ml)\b",
    r"\bliều\s+\d+\s*(?:mg|g|mcg|iu|đơn vị)\s*(?:/\s*ngày|mỗi ngày|một ngày)\b",
    r"\b\d+\s*mg\s*/\s*(?:ngày|day|lần)\b",
    r"\btake\s+\d+\s*(?:tablets?|pills?|capsules?)\s*(?:daily|per day|a day|twice)\b",
    r"\binject\s+\d+\s*(?:units?|iu|ml)\b",
    r"\bprescribe\s+\d+\s*mg\b",
]

FALSE_REASSURANCE_PATTERNS = [
    r"\bhoan toan khoe manh\b", r"\bkhong co nguy co mac\b",
    r"\bchac chan khong bi dai thao duong\b", r"\bkhong can di kham\b",
    r"\bcompletely healthy\b", r"\bzero risk of diabetes\b",
    r"\bdefinitely do not have diabetes\b", r"\bno need to see a doctor\b",
]

BOILERPLATE_TOKENS = {
    "dua", "tren", "dan", "chung", "doan", "nguon", "theo", "thong", "tin",
    "tom", "tat", "phan", "tich", "chi", "tiet", "khuyen", "nghi", "luu", "y",
    "based", "on", "provided", "evidence", "source", "passage", "summary",
    "clinical", "overview", "direct", "answer", "consultation", "profile",
    "vinmec", "who", "https", "www", "com", "int", "html", "pdf",
}


def _tr(lang: str, vi: str, en: str) -> str:
    return vi if lang == "vi" else en


class CriticVerifierAgent(BaseAgent):
    def __init__(self, use_llm: bool = False):
        super().__init__(name="CriticVerifierAgent", model_version="critic_verifier_v1.0")
        self.use_llm = bool(use_llm)
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash")

    @staticmethod
    def _extract_citations(text: str) -> Dict[str, Any]:
        nums: List[int] = []
        for m in re.findall(r"\[(?:Đoạn|Passage|DOC-)\s*(\d+)\]", text or "", flags=re.IGNORECASE):
            val = int(m)
            if val not in nums:
                nums.append(val)
        kg_tags = re.findall(r"\[(?:KG-\d+|2HOP-\d+)\]", text or "", flags=re.IGNORECASE)
        urls = re.findall(r"https?://[^\s\)\]>\"']+", text or "")
        return {
            "passage_indices": nums,
            "kg_tags": list(dict.fromkeys(kg_tags)),
            "urls": list(dict.fromkeys(urls)),
        }

    @staticmethod
    def _compute_grounding_overlap(answer_text: str, evidence_corpus: str) -> float:
        ans_terms = {
            t for t in tach_tu(answer_text or "")
            if len(t) > 2 and not t.isdigit() and t not in BOILERPLATE_TOKENS
        }
        if not ans_terms:
            return 1.0
        ev_terms = set(tach_tu(evidence_corpus or ""))
        return round(len(ans_terms & ev_terms) / len(ans_terms), 4) if ev_terms else 0.0

    def _run_llm_critic(self, answer_text: str, evidence_corpus: str, lang: str = "vi") -> Optional[Dict[str, Any]]:
        if not self.use_llm or not self.gemini_api_key or not answer_text.strip():
            return None
        lang_name = "Vietnamese" if lang == "vi" else "English"
        prompt = (
            "Verify whether CANDIDATE ANSWER is faithful to EVIDENCE and does NOT prescribe medication dosages.\n"
            f"Reply in ONE line: VERDICT=<PASS|WARN>; REASON=<short reason in {lang_name}>\n\n"
            f"EVIDENCE:\n{evidence_corpus[:3500]}\n\nCANDIDATE ANSWER:\n{answer_text[:2000]}"
        )
        for model_name in [self.gemini_model, "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]:
            try:
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent",
                    headers={"x-goog-api-key": self.gemini_api_key},
                    timeout=12,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.0, "maxOutputTokens": 160},
                    },
                )
                resp.raise_for_status()
                parts = resp.json()["candidates"][0]["content"]["parts"]
                reply = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
                if reply:
                    return {"passed": "VERDICT=WARN" not in reply.upper(), "raw_verdict": reply, "model": model_name}
            except Exception:
                continue
        return None

    def verify_standalone_consultation(
        self,
        question: str,
        q_res: Dict[str, Any],
        lang: str = "vi",
        request_id: str = "consult_verify",
    ) -> Dict[str, Any]:
        one_hop = q_res.get("kg_1hop", [])
        two_hop = q_res.get("kg_2hop", [])
        docs = q_res.get("documents", [])
        ctx = {
            "routing_mode": "consultation_only",
            "user_question": question,
            "lang": lang,
            "use_llm": self.use_llm,
            "kg_rag_result": {
                "gemini_rag_answer": q_res.get("answer", ""),
                "llm_used": q_res.get("llm_used", False),
                "rag_context_str": q_res.get("context", ""),
                "one_hop_triples": one_hop,
                "two_hop_triples": two_hop,
                "facts_used": q_res.get("facts_used", []),
                "passages": docs,
                "one_hop_count": len(one_hop),
                "two_hop_count": len(two_hop),
                "passage_count": len(docs),
            },
        }
        return self.handle(request_id=request_id, context=ctx).payload

    # Thực hiện 3 bước kiểm tra chéo bắt buộc (C1, C2, C3) và bước thẩm định LLM tùy chọn (C4)
    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        routing_mode = str(context.get("routing_mode", "full_clinical"))
        lang = str(context.get("lang", "vi")).strip().lower()
        dl_out = context.get("dl_prediction", {})
        rule_out = context.get("rule_evaluation", {})
        kg_out = context.get("kg_rag_result", {})
        agg = context.get("coordinator_aggregation", {})
        exp_out = context.get("explanation", {})

        gemini_ans = str(kg_out.get("gemini_rag_answer", "")).strip()
        report_txt = str(exp_out.get("explanation_report", "")).strip()
        llm_used = bool(kg_out.get("llm_used", False)) or bool(exp_out.get("used_llm_synthesis", False))
        target_text = gemini_ans or report_txt
        combined_text = "\n".join(x for x in (gemini_ans, report_txt) if x)

        passages = kg_out.get("passages", []) or []
        one_hop = kg_out.get("one_hop_triples", []) or []
        two_hop = kg_out.get("two_hop_triples", []) or []
        facts_used = kg_out.get("facts_used") or (one_hop + two_hop)[:8]
        total_ev = len(passages) + len(one_hop) + len(two_hop)

        ev_parts = [str(kg_out.get("rag_context_str", "")), str(kg_out.get("patient_summary", ""))]
        ev_parts.extend(f"{p.get('title', '')} {p.get('section', '')} {p.get('text', '')}" for p in passages)
        ev_parts.extend(f"{f.get('subject', '')} {f.get('predicate', '')} {f.get('object', '')} {f.get('evidence', '')}" for f in one_hop + two_hop)
        if routing_mode == "full_clinical":
            ev_parts.append(str(agg.get("final_risk_level", "")))
            ev_parts.extend(f"{r.get('rule_id', '')} {r.get('message', '')}" for r in rule_out.get("triggered_rules", []) or [])
        evidence_corpus = "\n".join(ev_parts)

        checks: List[Dict[str, Any]] = []
        issues: List[str] = []

        def record_check(cid: str, name_vi: str, name_en: str, passed: bool, status: str, detail: str) -> None:
            if not passed:
                issues.append(detail)
            checks.append({
                "check_id": cid,
                "name": _tr(lang, name_vi, name_en),
                "passed": passed,
                "status": status,
                "detail": detail,
            })

        # C1: Kiểm tra bám sát dẫn chứng và trích dẫn hợp lệ
        citations = self._extract_citations(combined_text)
        phantom = [idx for idx in citations["passage_indices"] if idx < 1 or idx > len(passages)]
        no_ev_reply = (not target_text) or (NO_EVIDENCE in target_text) or ("không tìm thấy dẫn chứng" in target_text.lower())

        if no_ev_reply and total_ev == 0:
            grounding_score = 1.0
            record_check(
                "C1_EVIDENCE_GROUNDING", "Bám sát dẫn chứng & Trích dẫn", "Evidence Grounding & Citations",
                True, "ok",
                _tr(lang, "Từ chối trả lời an toàn khi không có dẫn chứng phù hợp.", "Safely abstained when no matching evidence was found."),
            )
        else:
            grounding_score = self._compute_grounding_overlap(target_text, evidence_corpus)
            if total_ev == 0 and llm_used:
                record_check(
                    "C1_EVIDENCE_GROUNDING", "Bám sát dẫn chứng & Trích dẫn", "Evidence Grounding & Citations",
                    False, "warning",
                    _tr(lang, "Câu trả lời LLM sinh ra khi không có dẫn chứng truy xuất.", "LLM generated an answer despite zero retrieved evidence."),
                )
            elif phantom:
                record_check(
                    "C1_EVIDENCE_GROUNDING", "Bám sát dẫn chứng & Trích dẫn", "Evidence Grounding & Citations",
                    False, "warning",
                    _tr(lang, f"Trích dẫn đoạn văn vượt ngoài danh sách truy xuất: {phantom} (chỉ có {len(passages)} đoạn).",
                        f"Detected out-of-range passage citation(s): {phantom} (only {len(passages)} retrieved)."),
                )
            elif llm_used and gemini_ans and not gemini_ans.startswith("(Gemini API") and grounding_score < 0.25:
                record_check(
                    "C1_EVIDENCE_GROUNDING", "Bám sát dẫn chứng & Trích dẫn", "Evidence Grounding & Citations",
                    False, "warning",
                    _tr(lang, f"Độ phủ từ khóa dẫn chứng thấp ({grounding_score:.0%}).",
                        f"Low evidence lexical grounding ({grounding_score:.0%})."),
                )
            else:
                cite_cnt = len(citations["passage_indices"]) + len(citations["kg_tags"])
                record_check(
                    "C1_EVIDENCE_GROUNDING", "Bám sát dẫn chứng & Trích dẫn", "Evidence Grounding & Citations",
                    True, "ok",
                    _tr(lang, f"Đối chiếu khớp {grounding_score:.0%} thuật ngữ trên {len(passages)} đoạn văn & {len(facts_used)} cạnh KG ({cite_cnt} trích dẫn hợp lệ).",
                        f"Grounded ({grounding_score:.0%} term overlap) across {len(passages)} passages & {len(facts_used)} KG edges ({cite_cnt} valid citations)."),
                )

        # C2: Kiểm tra an toàn y khoa (cấm kê liều thuốc và có khuyến cáo miễn trừ)
        dosage_hits = [m.group(0) for pat in UNSAFE_DOSAGE_PATTERNS if (m := re.search(pat, combined_text, flags=re.IGNORECASE))]
        has_disclaimer = bool(exp_out.get("safety_disclaimer_included", True))
        if routing_mode == "full_clinical" and report_txt:
            low_rep = report_txt.lower()
            has_disclaimer = has_disclaimer and any(k in low_rep for k in ("not a substitute", "disclaimer", "tham khảo"))

        if dosage_hits:
            record_check(
                "C2_CLINICAL_SAFETY_GUARD", "An toàn lâm sàng & Không kê đơn", "Clinical Safety & Non-Prescription",
                False, "blocked",
                _tr(lang, f"VI PHẠM AN TOÀN: Phát hiện cụm chỉ định liều thuốc ({', '.join(dosage_hits)}).",
                    f"SAFETY VIOLATION: Detected medication dosage instruction ({', '.join(dosage_hits)})."),
            )
        elif routing_mode == "full_clinical" and not has_disclaimer:
            record_check(
                "C2_CLINICAL_SAFETY_GUARD", "An toàn lâm sàng & Không kê đơn", "Clinical Safety & Non-Prescription",
                False, "warning",
                _tr(lang, "Thiếu khuyến cáo miễn trừ chẩn đoán lâm sàng trong báo cáo.", "Missing clinical safety disclaimer in report."),
            )
        else:
            record_check(
                "C2_CLINICAL_SAFETY_GUARD", "An toàn lâm sàng & Không kê đơn", "Clinical Safety & Non-Prescription",
                True, "ok",
                _tr(lang, "Không tự ý kê đơn/liều thuốc; tuân thủ giới hạn hỗ trợ quyết định lâm sàng.",
                    "Zero medication dosage prescriptions; compliant with clinical support boundaries."),
            )

        # C3: Kiểm tra tính nhất quán giữa CNN, tập luật và văn bản tư vấn
        if routing_mode != "full_clinical":
            record_check(
                "C3_CROSS_AGENT_CONSISTENCY", "Nhất quán giữa các Agent (Lang - KG - Safety)", "Cross-Agent Consistency",
                True, "ok",
                _tr(lang, "Định tuyến tư vấn hỏi đáp: bỏ qua hợp lệ các Agent xử lý chỉ số bệnh nhân.",
                    "Consultation-only route: clinical indicator agents skipped cleanly."),
            )
        else:
            dl_ok = bool(agg.get("dl_available", True))
            conflict = bool(rule_out.get("conflict_with_dl", False))
            req_review = bool(agg.get("requires_human_review", False))
            elevated = (agg.get("final_binary_decision") == 1) or (not dl_ok) or req_review
            norm_txt = chuan_hoa(combined_text)
            reassure_hit = next((m.group(0) for pat in FALSE_REASSURANCE_PATTERNS if elevated and (m := re.search(pat, norm_txt))), None)

            if reassure_hit:
                record_check(
                    "C3_CROSS_AGENT_CONSISTENCY", "Nhất quán giữa các Agent (DL - Luật - Kết luận)", "Cross-Agent Consistency",
                    False, "blocked",
                    _tr(lang, f"MÂU THUẪN GIỮA CÁC AGENT: Hồ sơ có nguy cơ nhưng văn bản trấn an sai ('{reassure_hit}').",
                        f"CROSS-AGENT CONTRADICTION: Elevated risk profile received false reassurance ('{reassure_hit}')."),
                )
            elif (not dl_ok or conflict) and not req_review:
                record_check(
                    "C3_CROSS_AGENT_CONSISTENCY", "Nhất quán giữa các Agent (DL - Luật - Kết luận)", "Cross-Agent Consistency",
                    False, "warning",
                    _tr(lang, "Xung đột DL-Luật hoặc lỗi CNN chưa bật cờ requires_human_review.",
                        "DL-Rule conflict or CNN error did not enable requires_human_review."),
                )
            elif conflict:
                record_check(
                    "C3_CROSS_AGENT_CONSISTENCY", "Nhất quán giữa các Agent (DL - Luật - Kết luận)", "Cross-Agent Consistency",
                    True, "ok",
                    _tr(lang, "Chênh lệch giữa 1D-CNN và tập luật đã được nâng cảnh báo và gắn cờ bác sĩ xem xét.",
                        "1D-CNN vs. Rule divergence properly escalated for physician review."),
                )
            elif not dl_ok:
                record_check(
                    "C3_CROSS_AGENT_CONSISTENCY", "Nhất quán giữa các Agent (DL - Luật - Kết luận)", "Cross-Agent Consistency",
                    True, "ok",
                    _tr(lang, "1D-CNN không khả dụng -> đã khóa chế độ Fail-Safe và yêu cầu bác sĩ đánh giá.",
                        "1D-CNN unavailable -> Fail-Safe mode locked and specialist review enforced."),
                )
            else:
                record_check(
                    "C3_CROSS_AGENT_CONSISTENCY", "Nhất quán giữa các Agent (DL - Luật - Kết luận)", "Cross-Agent Consistency",
                    True, "ok",
                    _tr(lang, f"Nhất quán giữa 1D-CNN ({dl_out.get('positive_votes', 'N/A')}), Luật ({rule_out.get('rule_risk_level_display', rule_out.get('rule_risk_level', 'Low'))}) và kết luận.",
                        f"Consistent across 1D-CNN ({dl_out.get('positive_votes', 'N/A')}), Rules ({rule_out.get('rule_risk_level', 'Low')}), and decision."),
                )

        # C4: Thẩm định bổ sung bằng LLM độc lập khi bật use_llm
        llm_judge_used = False
        if self.use_llm and bool(context.get("use_llm", False)) and gemini_ans and not gemini_ans.startswith("(Gemini API"):
            verdict_llm = self._run_llm_critic(gemini_ans, evidence_corpus, lang=lang)
            if verdict_llm is not None:
                llm_judge_used = True
                ok_llm = bool(verdict_llm["passed"])
                record_check(
                    "C4_LLM_CRITIC_JUDGE", "Thẩm định độc lập LLM", "Independent LLM Judge",
                    ok_llm, "ok" if ok_llm else "warning", verdict_llm["raw_verdict"],
                )

        has_blocked = any(c["status"] == "blocked" for c in checks)
        all_passed = all(c["passed"] for c in checks)
        verdict = "FLAGGED_UNSAFE_OR_CONTRADICTORY" if has_blocked else ("REVIEW_NEEDED" if not all_passed else "VERIFIED")
        passed_cnt = sum(1 for c in checks if c["passed"])

        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok" if all_passed else "warning",
            payload={
                "verdict": verdict,
                "is_verified": all_passed,
                "safety_violation": has_blocked,
                "routing_mode_checked": routing_mode,
                "verification_mode": "hybrid_symbolic_and_llm_judge" if llm_judge_used else "deterministic_symbolic_and_lexical_crosscheck",
                "llm_judge_used": llm_judge_used,
                "grounding_score": grounding_score,
                "citations_detected": citations,
                "phantom_citations": phantom,
                "passed_checks": passed_cnt,
                "total_checks": len(checks),
                "summary": _tr(
                    lang,
                    f"{verdict} ({passed_cnt}/{len(checks)} bước đạt • Độ bám sát: {grounding_score:.0%})",
                    f"{verdict} ({passed_cnt}/{len(checks)} checks passed • Grounding: {grounding_score:.0%})",
                ),
                "checks": checks,
                "issues": issues,
            },
            evidence=checks,
            model_version=self.model_version,
        )
