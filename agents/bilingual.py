"""Từ điển song ngữ Anh - Việt dùng chung cho toàn bộ các Agent và Đồ thị tri thức."""

from typing import Dict

TEN_QUAN_HE_VI: Dict[str, str] = {
    "CO_TRIEU_CHUNG": "Có triệu chứng",
    "CO_YEU_TO_NGUY_CO": "Có yếu tố nguy cơ",
    "CO_BIEN_CHUNG": "Có thể gây biến chứng",
    "DUOC_CHAN_DOAN_BANG": "Được chẩn đoán bằng",
    "DUOC_THEO_DOI_BANG": "Được theo dõi bằng",
    "DUOC_TAM_SOAT_BANG": "Được tầm soát bằng",
    "DIEU_TRI_BANG": "Được điều trị/kiểm soát bằng",
    "PHONG_NGUA_BANG": "Được phòng ngừa bằng",
    "LA_PHAN_LOAI_CUA": "Là một phân loại của",
}

TEN_QUAN_HE_EN: Dict[str, str] = {
    "CO_TRIEU_CHUNG": "Has symptom",
    "CO_YEU_TO_NGUY_CO": "Has risk factor",
    "CO_BIEN_CHUNG": "Causes complication",
    "DUOC_CHAN_DOAN_BANG": "Diagnosed by",
    "DUOC_THEO_DOI_BANG": "Monitored by",
    "DUOC_TAM_SOAT_BANG": "Screened by",
    "DIEU_TRI_BANG": "Treated/managed with",
    "PHONG_NGUA_BANG": "Prevented by",
    "LA_PHAN_LOAI_CUA": "Is a subtype of",
}

ENTITY_NAME_EN: Dict[str, str] = {
    "Albumin niệu": "Urine Albumin (ACR)",
    "Bong võng mạc": "Retinal Detachment",
    "Bệnh thận đái tháo đường": "Diabetic Kidney Disease",
    "Bệnh tim mạch": "Cardiovascular Disease",
    "Bệnh võng mạc đái tháo đường": "Diabetic Retinopathy",
    "Chăm sóc bàn chân": "Foot Care",
    "Chế độ dinh dưỡng": "Healthy Diet / Nutrition",
    "Chụp OCT": "OCT Eye Scan",
    "Chụp mạch huỳnh quang": "Fluorescein Angiography",
    "Cắt cụt chi dưới": "Lower Limb Amputation",
    "HbA1c": "HbA1c Test",
    "Hôn mê tăng áp lực thẩm thấu": "Hyperosmolar Coma",
    "Hút thuốc lá": "Tobacco Smoking",
    "Hạ đường huyết": "Hypoglycemia",
    "Insulin": "Insulin Therapy",
    "Khám mắt": "Eye Examination",
    "Khám đáy mắt": "Fundus Examination",
    "Khát nhiều": "Excessive Thirst (Polydipsia)",
    "Kiểm soát huyết áp": "Blood Pressure Control",
    "Loét bàn chân": "Foot Ulcer",
    "Metformin": "Metformin",
    "Mù lòa": "Blindness",
    "Mệt mỏi": "Fatigue",
    "Nghiệm pháp dung nạp glucose": "Oral Glucose Tolerance Test (OGTT)",
    "Nhiễm khuẩn tiết niệu": "Urinary Tract Infection",
    "Nhiễm toan ceton": "Diabetic Ketoacidosis (DKA)",
    "Nhìn mờ": "Blurred Vision",
    "Phù": "Edema (Swelling)",
    "Phẫu thuật dịch kính": "Vitrectomy Surgery",
    "Ruồi bay trước mắt": "Eye Floaters",
    "Rối loạn dung nạp glucose (IGT)": "Impaired Glucose Tolerance (IGT)",
    "Rối loạn lipid máu": "Dyslipidemia",
    "Rối loạn đường huyết lúc đói (IFG)": "Impaired Fasting Glucose (IFG)",
    "Sinh non": "Preterm Birth",
    "Statins": "Statins",
    "Sulfonylureas": "Sulfonylureas",
    "Sụt cân": "Unintended Weight Loss",
    "Thai lưu": "Stillbirth",
    "Thai to": "Macrosomia (Large Baby)",
    "Thuốc hạ đường huyết": "Oral Hypoglycemic Drugs",
    "Thuốc ức chế SGLT-2": "SGLT-2 Inhibitors",
    "Thuốc ức chế men chuyển": "ACE Inhibitors",
    "Thừa cân, béo phì": "Overweight & Obesity",
    "Tiêm thuốc nội nhãn": "Intravitreal Injection",
    "Tiền sản giật": "Preeclampsia",
    "Tiền sử gia đình": "Family History",
    "Tiền sử đái tháo đường thai kỳ": "Prior Gestational Diabetes",
    "Tiểu nhiều": "Frequent Urination (Polyuria)",
    "Tuổi cao": "Older Age",
    "Tăng huyết áp": "Hypertension (High BP)",
    "Tầm soát bệnh thận": "Kidney Disease Screening",
    "Tầm soát trước sinh": "Prenatal Screening",
    "Tê bì tay chân": "Peripheral Numbness",
    "Tổn thương mắt": "Ocular Damage",
    "Tổn thương thần kinh": "Nerve Damage (Neuropathy)",
    "Tổn thương thần kinh thị giác": "Optic Nerve Damage",
    "Tổn thương thận": "Kidney Damage / Failure",
    "Vàng da sơ sinh": "Neonatal Jaundice",
    "Vết thương lâu lành": "Slow-Healing Wounds",
    "Vận động thể lực": "Regular Physical Activity",
    "Ít vận động": "Physical Inactivity",
    "Ăn nhiều": "Excessive Hunger (Polyphagia)",
    "Đa ối": "Polyhydramnios",
    "Đau mắt": "Eye Pain",
    "Điều trị laser": "Laser Photocoagulation",
    "Đo đường huyết": "Blood Glucose Monitoring",
    "Đái tháo đường": "Diabetes Mellitus",
    "Đái tháo đường thai kỳ": "Gestational Diabetes",
    "Đái tháo đường tuýp 1": "Type 1 Diabetes",
    "Đái tháo đường tuýp 2": "Type 2 Diabetes",
    "Đói nhiều": "Frequent Hunger",
    "Đường huyết lúc đói": "Fasting Plasma Glucose (FPG)",
    "Đường huyết ngẫu nhiên": "Random Plasma Glucose",
    "Độ lọc cầu thận": "eGFR Kidney Function",
    "Đột quỵ": "Stroke",
}

ENTITY_NAME_TO_VI_CANONICAL: Dict[str, str] = {v.lower(): k for k, v in ENTITY_NAME_EN.items()}

STAGE_LABELS_BILINGUAL: Dict[int, Dict[str, str]] = {
    0: {"en": "Low Risk (Normal Metabolic Profile)", "vi": "Nguy cơ thấp (Chuyển hóa bình thường)"},
    1: {"en": "Moderate Risk / Prediabetes Borderline", "vi": "Nguy cơ trung bình / Tiền đái tháo đường"},
    2: {"en": "High Risk of Clinical Diabetes", "vi": "Nguy cơ cao Đái tháo đường lâm sàng"},
}

RULE_LEVEL_VI: Dict[str, str] = {
    "Very High": "Rất cao",
    "High": "Cao",
    "Moderate": "Trung bình",
    "Low": "Thấp",
    "Unknown (Fallback)": "Chưa xác định (Dự phòng)",
}

RULE_TEXTS: Dict[str, Dict[str, str]] = {
    "R1_METABOLIC_TRIAD": {
        "en": "Classic metabolic syndrome triad (Hypertension + Dyslipidemia + Obesity). Strongly associated with insulin resistance and Type 2 Diabetes.",
        "vi": "Bộ ba hội chứng chuyển hóa kinh điển (Tăng huyết áp + Mỡ máu cao + Béo phì), liên quan chặt chẽ tới kháng insulin và Đái tháo đường tuýp 2.",
    },
    "R2_DUAL_METABOLIC_RISK": {
        "en": "Two or more concurrent metabolic risk factors; fasting plasma glucose and HbA1c screening recommended.",
        "vi": "Có từ hai yếu tố nguy cơ chuyển hóa trở lên; khuyến nghị xét nghiệm đường huyết lúc đói và HbA1c để tầm soát.",
    },
    "R3_SEVERE_OBESITY": {
        "en": "Class II/III severe obesity (BMI >= 35), markedly elevating peripheral insulin resistance.",
        "vi": "Béo phì mức độ nặng (BMI >= 35), làm tăng mạnh tình trạng kháng insulin ngoại vi.",
    },
    "R3B_OVERWEIGHT": {
        "en": "Overweight/Obesity status (BMI >= 25); weight management and glycemic dietary control advised.",
        "vi": "Thừa cân/béo phì (BMI >= 25); cần kiểm soát cân nặng và điều chỉnh chế độ ăn hạn chế đường huyết tăng cao.",
    },
    "R4_CARDIOVASCULAR_HISTORY": {
        "en": "Prior history of coronary heart disease or stroke. Requires strict cardiometabolic monitoring and specialist evaluation.",
        "vi": "Có tiền sử bệnh tim mạch hoặc đột quỵ; cần theo dõi tim mạch - chuyển hóa chặt chẽ và khám chuyên khoa.",
    },
    "R5_AGE_FUNCTIONAL_DECLINE": {
        "en": "Older age combined with physical inactivity or fair/poor general health increases occult diabetes risk.",
        "vi": "Tuổi cao kèm ít vận động thể lực hoặc sức khỏe tổng quát giảm làm tăng nguy cơ đái tháo đường tiềm ẩn.",
    },
    "R6_SMOKING_VASCULAR_SYNERGY": {
        "en": "Smoking combined with vascular risk factors accelerates microvascular and macrovascular diabetic complications.",
        "vi": "Hút thuốc lá kết hợp yếu tố nguy cơ mạch máu thúc đẩy nhanh biến chứng vi mạch và mạch máu lớn.",
    },
    "R7_DL_RULE_CONFLICT_FALSE_NEGATIVE_GUARD": {
        "en": "REVIEW WARNING: CNN predicted low probability, but clinical rules identified major risk factors. False-Negative Guard activated for human clinical review.",
        "vi": "CẢNH BÁO ĐỐI CHIẾU: 1D-CNN dự đoán xác suất thấp nhưng luật lâm sàng ghi nhận nhiều yếu tố nguy cơ cao. Kích hoạt khóa chống bỏ sót ca bệnh để bác sĩ kiểm tra.",
    },
    "R8_DL_RULE_CONFLICT_REVIEW": {
        "en": "REVIEW WARNING: CNN detected non-linear risk patterns despite few explicit symbolic rule flags. Laboratory blood test verification is advised.",
        "vi": "CẢNH BÁO ĐỐI CHIẾU: 1D-CNN phát hiện mẫu nguy cơ phi tuyến dù ít luật lâm sàng kích hoạt. Nên kiểm tra lại bằng xét nghiệm máu chuyên sâu.",
    },
    "R0_DL_UNAVAILABLE_FAILSAFE": {
        "en": "SAFETY NOTICE: 1D-CNN ensemble prediction failed or is unavailable. Automated low-risk clearance is disabled; physician review is mandatory.",
        "vi": "CẢNH BÁO AN TOÀN: Cụm mô hình 1D-CNN tạm thời không khả dụng. Hệ thống khóa kết luận nguy cơ thấp tự động và yêu cầu bác sĩ đánh giá.",
    },
}

RL_ACTIONS_BILINGUAL: Dict[int, Dict[str, Dict[str, str]]] = {
    0: {
        "en": {
            "code": "FOLLOWUP_6M_BASIC_EDU",
            "followup_interval": "Routine wellness and glycemic check every 6 - 12 months",
            "education_module": "Module 1: Balanced Low-Glycemic Nutrition & 150 Mins/Week Aerobic Activity",
            "description": "Designed for low-risk profiles focusing on primary lifestyle prevention.",
        },
        "vi": {
            "code": "FOLLOWUP_6M_BASIC_EDU",
            "followup_interval": "Khám sức khỏe và kiểm tra đường huyết định kỳ mỗi 6 - 12 tháng",
            "education_module": "Học phần 1: Dinh dưỡng chỉ số đường huyết thấp & vận động 150 phút/tuần",
            "description": "Phù hợp cho hồ sơ nguy cơ thấp, tập trung duy trì lối sống phòng ngừa chủ động.",
        },
    },
    1: {
        "en": {
            "code": "FOLLOWUP_1_3M_METABOLIC_SCREEN",
            "followup_interval": "Laboratory screening (Fasting Plasma Glucose & HbA1c) within 1 - 3 months",
            "education_module": "Module 2: Prediabetes Reversal, 5-7% Weight Reduction & Blood Pressure/Lipid Control",
            "description": "Designed for borderline/prediabetic profiles or patients with metabolic syndrome.",
        },
        "vi": {
            "code": "FOLLOWUP_1_3M_METABOLIC_SCREEN",
            "followup_interval": "Làm xét nghiệm đường huyết lúc đói (FPG) & HbA1c trong vòng 1 - 3 tháng",
            "education_module": "Học phần 2: Kiểm soát tiền đái tháo đường, giảm 5-7% cân nặng & ổn định huyết áp/mỡ máu",
            "description": "Phù hợp cho hồ sơ ngưỡng tiền đái tháo đường hoặc có yếu tố hội chứng chuyển hóa.",
        },
    },
    2: {
        "en": {
            "code": "FOLLOWUP_1_2W_SPECIALIST_REVIEW",
            "followup_interval": "Direct consultation with an Endocrinologist / Physician within 1 - 2 weeks",
            "education_module": "Module 3: Diagnostic Confirmation Protocol & Micro/Macrovascular Complication Prevention",
            "description": "Designed for high-risk profiles or patients with cardiovascular comorbidities requiring prompt review.",
        },
        "vi": {
            "code": "FOLLOWUP_1_2W_SPECIALIST_REVIEW",
            "followup_interval": "Thăm khám trực tiếp bác sĩ Nội tiết / Đa khoa trong vòng 1 - 2 tuần",
            "education_module": "Học phần 3: Quy trình xét nghiệm chẩn đoán xác định & tầm soát biến chứng tim/thận/mắt",
            "description": "Phù hợp cho hồ sơ nguy cơ cao hoặc kèm bệnh lý tim mạch cần được bác sĩ đánh giá sớm.",
        },
    },
}


def tr(lang: str, vi_text: str, en_text: str) -> str:
    return en_text if str(lang or "vi").strip().lower() == "en" else vi_text


def display_entity(name: str, lang: str = "vi") -> str:
    if str(lang or "vi").strip().lower() == "en":
        return ENTITY_NAME_EN.get(name, name)
    return name


def display_relation(predicate: str, lang: str = "vi") -> str:
    if str(lang or "vi").strip().lower() == "en":
        return TEN_QUAN_HE_EN.get(predicate, predicate)
    return TEN_QUAN_HE_VI.get(predicate, predicate)
