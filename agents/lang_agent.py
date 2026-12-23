"""Agent chuẩn hóa ngôn ngữ, giải mã viết tắt y khoa và liên kết thực thể song ngữ Anh - Việt."""

import re
import unicodedata
from typing import Any, Dict, List

from agents.bilingual import ENTITY_NAME_EN, display_entity, tr
from agents.schemas import AgentMessage, BaseAgent

VI_DIACRITIC_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)

ABBREVIATION_RULES = [
    (r"\b(?:đtđ|dtd)\b", "đái tháo đường", "Đái tháo đường"),
    (r"\b(?:tđđ|tdd|td)\b", "tiểu đường", "Tiểu đường"),
    (r"\b(?:tha|ha\s*cao)\b", "tăng huyết áp", "Tăng huyết áp"),
    (r"\ba1c\b", "HbA1c", "HbA1c"),
    (r"\bogtt\b", "nghiệm pháp dung nạp glucose (OGTT)", "OGTT"),
    (r"\bfpg\b", "đường huyết lúc đói (FPG)", "FPG"),
    (r"\bigt\b", "rối loạn dung nạp glucose (IGT)", "IGT"),
    (r"\bifg\b", "rối loạn đường huyết lúc đói (IFG)", "IFG"),
    (r"\bsglt[-\s]?2\b", "thuốc ức chế SGLT-2", "SGLT-2"),
    (r"\begfr\b", "độ lọc cầu thận (eGFR)", "eGFR"),
    (r"\bbmi\b", "chỉ số khối cơ thể (BMI)", "BMI"),
]

VI_UNACCENTED_MARKERS = {
    "tieu duong", "dai thao duong", "huyet ap", "tang huyet ap", "duong huyet",
    "xet nghiem", "chan doan", "bien chung", "trieu chung", "dieu tri", "phong ngua",
    "vong mac", "benh than", "suy than", "mo mau", "beo phi", "thua can",
    "van dong", "an uong", "dinh duong", "thai ky", "tuyp", "the nao", "ra sao",
    "la gi", "khong", "nhieu", "thuoc", "nguy co", "kham", "kiem soat", "benh nhan",
}

EN_MEDICAL_AND_QUERY_MARKERS = {
    "diabetes", "diabetic", "gestational", "blood", "sugar",
    "symptoms", "symptom", "complications", "complication", "diagnosis",
    "diagnose", "screening", "treatment", "medication", "medications", "prevent",
    "prevention", "retinopathy", "kidney", "neuropathy", "stroke", "blindness",
    "obesity", "hypertension", "diet", "exercise", "dosage", "effects",
    "cause", "causes", "manage", "control",
    "what", "how", "which", "why", "when", "should", "does", "high", "risk", "patient",
}

INTENT_RULES = [
    ("definition_overview", r"\bla gi\b|\bdinh nghia\b|\bban chat\b|\bwhat is\b|\bdefine\b"),
    ("diagnosis_screening", r"chan doan|xet nghiem|tam soat|sang loc|diagnos|screen|test|criteria|threshold|hba1c|ogtt"),
    ("symptoms", r"trieu chung|dau hieu|bieu hien|symptom|sign"),
    ("complications", r"bien chung|hau qua|gay ra|dan den|complicat|blindness|kidney|stroke|ulcer|amputation|retinopathy|neuropathy"),
    ("risk_factors", r"nguy co|nguyen nhan|risk factor|cause"),
    ("treatment_medication", r"dieu tri|thuoc|uong thuoc|treat|therapy|medication|medicine|metformin|insulin|sulfonylurea|sglt|statin"),
    ("prevention_lifestyle", r"phong ngua|phong tranh|du phong|dinh duong|che do an|van dong|tap the duc|prevent|diet|nutrition|exercise|lifestyle"),
]

ENTITY_KEYWORDS_VI_EN = [
    ("Đái tháo đường tuýp 2", ["type 2 diabetes", "diabetes type 2", "tieu duong tuyp 2", "tieu duong type 2", "dai thao duong tuyp 2", "dai thao duong type 2"]),
    ("Đái tháo đường tuýp 1", ["type 1 diabetes", "diabetes type 1", "tieu duong tuyp 1", "tieu duong type 1", "dai thao duong tuyp 1", "dai thao duong type 1"]),
    ("Đái tháo đường thai kỳ", ["gestational diabetes", "tieu duong thai ky", "dai thao duong thai ky"]),
    ("Đái tháo đường", ["diabetes", "tieu duong", "dai thao duong"]),
    ("Bệnh võng mạc đái tháo đường", ["diabetic retinopathy", "retinopathy", "vong mac"]),
    ("Bệnh thận đái tháo đường", ["diabetic kidney disease", "benh than dai thao duong", "benh than tieu duong"]),
    ("Tổn thương thận", ["kidney failure", "kidney disease", "suy than", "ton thuong than"]),
    ("Tổn thương thần kinh", ["nerve damage", "neuropathy", "ton thuong than kinh", "bien chung than kinh"]),
    ("Bệnh tim mạch", ["heart disease", "heart attack", "cardiovascular", "benh tim mach", "nhoi mau co tim"]),
    ("Tăng huyết áp", ["high blood pressure", "hypertension", "tang huyet ap", "cao huyet ap", "huyet ap cao"]),
    ("Đột quỵ", ["stroke", "dot quy", "tai bien"]),
    ("Mù lòa", ["blindness", "vision loss", "mu loa"]),
    ("Loét bàn chân", ["foot ulcer", "foot ulcers", "loet ban chan"]),
    ("Cắt cụt chi dưới", ["lower limb amputation", "amputation", "cat cut chi"]),
    ("Thừa cân, béo phì", ["obesity", "obese", "overweight", "beo phi", "thua can"]),
    ("Hút thuốc lá", ["smoking", "tobacco", "hut thuoc"]),
    ("HbA1c", ["hba1c", "a1c", "hemoglobin a1c"]),
    ("Đường huyết lúc đói", ["fasting plasma glucose", "fasting blood glucose", "duong huyet luc doi", "fpg"]),
    ("Nghiệm pháp dung nạp glucose", ["oral glucose tolerance", "ogtt", "dung nap glucose"]),
    ("Rối loạn dung nạp glucose (IGT)", ["impaired glucose tolerance", "igt"]),
    ("Rối loạn đường huyết lúc đói (IFG)", ["impaired fasting glucose", "impaired fasting glycaemia", "ifg"]),
    ("Insulin", ["insulin"]),
    ("Metformin", ["metformin"]),
    ("Sulfonylureas", ["sulfonylureas", "sulfonylurea"]),
    ("Thuốc ức chế SGLT-2", ["sglt-2", "sglt2"]),
    ("Statins", ["statins", "statin"]),
    ("Chế độ dinh dưỡng", ["healthy diet", "diet", "nutrition", "che do an", "dinh duong", "an uong", "an com"]),
    ("Vận động thể lực", ["physical activity", "exercise", "van dong", "tap the duc", "luyen tap"]),
    ("Khám mắt", ["eye exam", "eye examination", "eye screening", "kham mat"]),
    ("Khát nhiều", ["thirsty", "polydipsia", "khat nhieu", "khat nuoc"]),
    ("Tiểu nhiều", ["polyuria", "urinate", "tieu nhieu", "di tieu nhieu"]),
    ("Sụt cân", ["losing weight", "weight loss", "sut can", "giam can"]),
]


def _fold_ascii(text: str) -> str:
    nfd = unicodedata.normalize("NFD", str(text or "").casefold().replace("đ", "d"))
    return re.sub(r"\s+", " ", "".join(c for c in nfd if unicodedata.category(c) != "Mn")).strip()


class LangAgent(BaseAgent):
    """Nhận diện ngôn ngữ (Việt có/không dấu, Anh, hỗn hợp), mở rộng viết tắt và tiền liên kết thực thể."""

    def __init__(self):
        super().__init__(name="LangAgent", model_version="bilingual_lang_v1.0")

    def analyze(self, user_question: str, ui_lang: str = "vi") -> Dict[str, Any]:
        raw = str(user_question or "").strip()
        ui_norm = "en" if str(ui_lang or "vi").strip().lower() == "en" else "vi"

        if not raw:
            return {
                "raw_query": "",
                "expanded_query": "",
                "normalized_ascii": "",
                "language_mode": "profile_driven",
                "detected_query_lang": ui_norm,
                "effective_lang": ui_norm,
                "abbreviations_expanded": [],
                "prelinked_entities": [],
                "prelinked_entities_display": [],
                "clinical_intents": ["risk_profile_screening"],
                "summary": tr(
                    ui_norm,
                    f"Chế độ chỉ số lâm sàng ({ui_norm.upper()}): đồng bộ báo cáo theo ngôn ngữ giao diện.",
                    f"Clinical profile mode ({ui_norm.upper()}): outputs synchronized with UI language.",
                ),
            }

        # Mở rộng từ viết tắt y khoa phổ biến nhưng giữ nguyên cấu trúc câu tự nhiên
        expanded = raw
        expanded_items: List[Dict[str, str]] = []
        for pat, full_vi, short_label in ABBREVIATION_RULES:
            if re.search(pat, expanded, flags=re.IGNORECASE):
                expanded = re.sub(pat, full_vi, expanded, flags=re.IGNORECASE)
                expanded_items.append({"tag": short_label, "expanded_to": full_vi})

        low_raw = raw.casefold()
        has_vi_accents = bool(VI_DIACRITIC_RE.search(raw))
        folded = _fold_ascii(expanded)

        vi_hits = sum(1 for m in VI_UNACCENTED_MARKERS if re.search(r"(?<!\w)" + re.escape(m) + r"(?!\w)", folded))
        en_hits = sum(1 for m in EN_MEDICAL_AND_QUERY_MARKERS if re.search(r"(?<!\w)" + re.escape(m) + r"(?!\w)", low_raw))

        # Kiểm tra ký tự đặc thù tiếng Việt không dấu nếu không có dấu thanh
        if not has_vi_accents and re.search(r"\b(?:va|cua|la|co|khong|ko|dc|duoc|bi|gay|cho|nhu|the nao|ra sao|bao nhieu)\b", folded):
            vi_hits += 1

        if (has_vi_accents or vi_hits >= 1) and en_hits >= 1:
            lang_mode = "mixed_vi_en"
            detected_lang = "vi" if (has_vi_accents or vi_hits >= en_hits) else ui_norm
            effective_lang = ui_norm
        elif has_vi_accents:
            lang_mode = "vi_accented"
            detected_lang = "vi"
            effective_lang = "vi"
        elif vi_hits >= 1:
            lang_mode = "vi_unaccented"
            detected_lang = "vi"
            effective_lang = "vi"
        elif en_hits >= 1:
            lang_mode = "en"
            detected_lang = "en"
            effective_lang = "en"
        else:
            lang_mode = "neutral"
            detected_lang = ui_norm
            effective_lang = ui_norm

        # Tiền liên kết thực thể đa ngôn ngữ (bao gồm cả thực thể cụ thể hơn thay vì thực thể cha trùng lặp)
        matched_raw: List[str] = []
        for canonical_vi, kws in ENTITY_KEYWORDS_VI_EN:
            if canonical_vi not in ENTITY_NAME_EN and not any(c in canonical_vi for c in ("Đái tháo đường", "HbA1c", "Insulin")):
                continue
            if any(re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", folded) for k in kws):
                if canonical_vi == "Đái tháo đường" and any("Đái tháo đường " in m for m in matched_raw):
                    continue
                if canonical_vi == "Tổn thương thận" and "Bệnh thận đái tháo đường" in matched_raw:
                    continue
                if canonical_vi not in matched_raw:
                    matched_raw.append(canonical_vi)

        intents = [intent for intent, pat in INTENT_RULES if re.search(pat, folded)]
        if not intents:
            intents = ["general_medical_qa"]

        prelinked_disp = [display_entity(e, effective_lang) for e in matched_raw[:5]]
        mode_labels = {
            "vi_accented": "Tiếng Việt có dấu",
            "vi_unaccented": "Tiếng Việt không dấu",
            "en": "English",
            "mixed_vi_en": "Hỗn hợp Việt – Anh",
            "neutral": "Ngắn / Trung tính",
        }
        mode_txt = mode_labels.get(lang_mode, lang_mode) if effective_lang == "vi" else lang_mode

        summary = tr(
            effective_lang,
            f"Nhận diện: {mode_txt} -> Ngôn ngữ phản hồi: {effective_lang.upper()} | "
            f"Thực thể liên kết ({len(matched_raw[:5])}): {', '.join(prelinked_disp) or 'Chưa khớp trực tiếp'} | "
            f"Ý định: {', '.join(intents)}",
            f"Detected: {mode_txt} -> Response lang: {effective_lang.upper()} | "
            f"Pre-linked entities ({len(matched_raw[:5])}): {', '.join(prelinked_disp) or 'None directly'} | "
            f"Intents: {', '.join(intents)}",
        )

        return {
            "raw_query": raw,
            "expanded_query": expanded,
            "normalized_ascii": folded,
            "language_mode": lang_mode,
            "detected_query_lang": detected_lang,
            "effective_lang": effective_lang,
            "abbreviations_expanded": expanded_items,
            "prelinked_entities": matched_raw[:5],
            "prelinked_entities_display": prelinked_disp,
            "clinical_intents": intents,
            "summary": summary,
        }

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        question = str(context.get("user_question", "")).strip()
        ui_lang = str(context.get("ui_lang", context.get("lang", "vi"))).strip().lower()
        analysis = self.analyze(question, ui_lang=ui_lang)
        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload=analysis,
            evidence=[
                {"entity": e, "display": d}
                for e, d in zip(analysis["prelinked_entities"], analysis["prelinked_entities_display"])
            ],
            model_version=self.model_version,
        )
