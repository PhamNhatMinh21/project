"""Agent kiểm tra hợp lệ và chuẩn hóa vector đặc trưng bệnh nhân."""

import math
from typing import Any, Dict, List, Tuple
from agents.bilingual import tr
from agents.schemas import AgentMessage, BaseAgent

# Danh sách đặc trưng theo từng định dạng tập dữ liệu
FEATURES_DS1_21 = [
    "HighBP", "HighChol", "CholCheck", "BMI", "Smoker", "Stroke",
    "HeartDiseaseorAttack", "PhysActivity", "Fruits", "Veggies",
    "HvyAlcoholConsump", "AnyHealthcare", "NoDocbcCost", "GenHlth",
    "MentHlth", "PhysHlth", "DiffWalk", "Sex", "Age", "Education", "Income",
]

FEATURES_DS3_18 = [
    "HighBP", "HighChol", "CholCheck", "BMI", "Smoker", "Stroke",
    "HeartDiseaseorAttack", "PhysActivity", "AnyHealthcare", "NoDocbcCost",
    "GenHlth", "MentHlth", "PhysHlth", "DiffWalk", "Sex", "Age", "Education", "Income",
]

FEATURES_DS2_RAW_18 = [
    "_RFHYPE6", "_RFCHOL3", "_CHOLCH3", "_BMI5", "SMOKE100", "CVDSTRK3",
    "_MICHD", "EXERANY2", "PRIMINS1", "MEDCOST1", "GENHLTH", "MENTHLTH",
    "PHYSHLTH", "DIFFWALK", "_SEX", "_AGEG5YR", "_EDUCAG", "_INCOMG1",
]

REQUIRED_CORE_FEATURES = [
    "HighBP", "HighChol", "BMI", "Smoker", "Stroke",
    "HeartDiseaseorAttack", "PhysActivity", "GenHlth", "DiffWalk", "Sex", "Age",
]

DEFAULT_OPTIONAL_FEATURES = {
    "CholCheck": 1.0, "Fruits": 1.0, "Veggies": 1.0, "HvyAlcoholConsump": 0.0,
    "AnyHealthcare": 1.0, "NoDocbcCost": 0.0, "MentHlth": 0.0, "PhysHlth": 0.0,
    "Education": 4.0, "Income": 5.0,
}

FEATURE_RANGES: Dict[str, Tuple[float, float]] = {
    "HighBP": (0.0, 1.0), "HighChol": (0.0, 1.0), "CholCheck": (0.0, 1.0),
    "BMI": (10.0, 100.0), "Smoker": (0.0, 1.0), "Stroke": (0.0, 1.0),
    "HeartDiseaseorAttack": (0.0, 1.0), "PhysActivity": (0.0, 1.0),
    "Fruits": (0.0, 1.0), "Veggies": (0.0, 1.0), "HvyAlcoholConsump": (0.0, 1.0),
    "AnyHealthcare": (0.0, 1.0), "NoDocbcCost": (0.0, 1.0),
    "GenHlth": (1.0, 5.0), "MentHlth": (0.0, 30.0), "PhysHlth": (0.0, 30.0),
    "DiffWalk": (0.0, 1.0), "Sex": (0.0, 1.0), "Age": (1.0, 13.0),
    "Education": (1.0, 6.0), "Income": (1.0, 8.0),
}

BINARY_FEATURES = {
    "HighBP", "HighChol", "CholCheck", "Smoker", "Stroke", "HeartDiseaseorAttack",
    "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump", "AnyHealthcare",
    "NoDocbcCost", "DiffWalk", "Sex",
}

INTEGER_FEATURES = {"GenHlth", "MentHlth", "PhysHlth", "Education", "Income"}


# Chuyển tuổi thật (18..120) sang nhóm tuổi BRFSS (1..13)
def years_to_brfss_age_category(age_value: float) -> Tuple[float, int]:
    if 1.0 <= age_value <= 13.0:
        cat = int(age_value)
        return float(cat), int(18 + (cat - 1) * 5 + 2)
    years = int(age_value)
    if years <= 24:
        return 1.0, years
    if years >= 80:
        return 13.0, years
    cat = max(1, min(13, ((years - 25) // 5) + 2))
    return float(cat), years


# Chuyển đặc trưng chuẩn sang mã khảo sát gốc của BRFSS 2021 (Dataset 2)
def convert_clean_to_ds2_raw_18(f: Dict[str, float]) -> List[float]:
    return [
        2.0 if f["HighBP"] == 1.0 else 1.0,
        2.0 if f["HighChol"] == 1.0 else 1.0,
        1.0 if f["CholCheck"] == 1.0 else 2.0,
        round(f["BMI"] * 100.0, 0),
        1.0 if f["Smoker"] == 1.0 else 2.0,
        1.0 if f["Stroke"] == 1.0 else 2.0,
        1.0 if f["HeartDiseaseorAttack"] == 1.0 else 2.0,
        1.0 if f["PhysActivity"] == 1.0 else 2.0,
        1.0 if f["AnyHealthcare"] == 1.0 else 88.0,
        1.0 if f["NoDocbcCost"] == 1.0 else 2.0,
        f["GenHlth"],
        88.0 if f["MentHlth"] == 0.0 else f["MentHlth"],
        88.0 if f["PhysHlth"] == 0.0 else f["PhysHlth"],
        1.0 if f["DiffWalk"] == 1.0 else 2.0,
        1.0 if f["Sex"] == 1.0 else 2.0,
        f["Age"],
        min(4.0, max(1.0, round(f["Education"] * 4.0 / 6.0))),
        min(7.0, max(1.0, f["Income"])),
    ]


class PatientDataAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="PatientDataAgent", model_version="data_validator_v1.0")

    def _error_msg(self, request_id: str, errors: List[str]) -> AgentMessage:
        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="error",
            payload={"is_valid": False, "validation_errors": errors},
            model_version=self.model_version,
        )

    @staticmethod
    def _collect_risk_factors(f: Dict[str, float], lang: str = "en") -> List[str]:
        risks: List[str] = []
        if f["HighBP"] == 1.0:
            risks.append(tr(lang, "Tăng huyết áp (HighBP)", "High Blood Pressure (HighBP)"))
        if f["HighChol"] == 1.0:
            risks.append(tr(lang, "Mỡ máu cao (HighChol)", "High Cholesterol (HighChol)"))
        if f["BMI"] >= 30.0:
            risks.append(tr(lang, f"Béo phì (BMI = {f['BMI']:.1f})", f"Obesity (BMI = {f['BMI']:.1f})"))
        elif f["BMI"] >= 25.0:
            risks.append(tr(lang, f"Thừa cân (BMI = {f['BMI']:.1f})", f"Overweight (BMI = {f['BMI']:.1f})"))
        if f["HeartDiseaseorAttack"] == 1.0 or f["Stroke"] == 1.0:
            risks.append(tr(lang, "Tiền sử bệnh tim mạch hoặc đột quỵ", "History of Cardiovascular Disease or Stroke"))
        if f["PhysActivity"] == 0.0:
            risks.append(tr(lang, "Ít vận động thể lực", "Physical Inactivity"))
        if f["Smoker"] == 1.0:
            risks.append(tr(lang, "Hút thuốc lá", "Smoking History"))
        if f["GenHlth"] >= 4.0:
            risks.append(tr(lang, "Sức khỏe tổng quát kém (GenHlth >= 4)", "Fair/Poor General Health (GenHlth >= 4)"))
        return risks

    # Kiểm tra miền giá trị, kiểu số nguyên/nhị phân và tạo 3 vector đầu vào cho CNN
    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        raw_input = context.get("patient_data", {})
        if not isinstance(raw_input, dict) or not raw_input:
            return self._error_msg(request_id, ["Patient data dictionary is empty or invalid."])

        missing = [
            f"Missing required clinical feature: '{k}'."
            for k in REQUIRED_CORE_FEATURES
            if k not in raw_input or raw_input[k] is None
        ]
        if missing:
            return self._error_msg(request_id, missing)

        merged = {**DEFAULT_OPTIONAL_FEATURES, **{k: v for k, v in raw_input.items() if v is not None}}
        errors: List[str] = []
        warnings: List[str] = []
        cleaned: Dict[str, float] = {}
        approx_age_years = 45

        for name in FEATURES_DS1_21:
            raw_val = merged.get(name)
            if isinstance(raw_val, bool):
                errors.append(f"Feature '{name}' must be numeric (0/1 or valid number), got boolean '{raw_val}'.")
                continue
            try:
                val = float(raw_val)
            except (TypeError, ValueError):
                errors.append(f"Feature '{name}' has non-numeric value '{raw_val}'.")
                continue
            if not math.isfinite(val):
                errors.append(f"Feature '{name}' has non-finite value '{raw_val}'.")
                continue

            if name == "Age":
                if 1.0 <= val <= 13.0:
                    if not val.is_integer():
                        errors.append(f"Feature 'Age' BRFSS category ({val}) must be an integer between 1 and 13.")
                        continue
                    cleaned["Age"], approx_age_years = years_to_brfss_age_category(val)
                elif 18.0 <= val <= 120.0:
                    cleaned["Age"], approx_age_years = years_to_brfss_age_category(val)
                    warnings.append(f"Converted chronological age ({int(val)} years) to BRFSS age category ({int(cleaned['Age'])}).")
                else:
                    errors.append(f"Feature 'Age' ({val}) is out of valid range (integer category 1-13 or age 18-120).")
                continue

            min_v, max_v = FEATURE_RANGES[name]
            if not (min_v <= val <= max_v):
                errors.append(f"Feature '{name}' = {val} is out of valid clinical range [{min_v}, {max_v}].")
                continue

            if name in BINARY_FEATURES:
                if not val.is_integer() or int(val) not in (0, 1):
                    errors.append(f"Binary feature '{name}' = {val} must be strictly integer 0 or 1.")
                    continue
                cleaned[name] = float(int(val))
            elif name in INTEGER_FEATURES:
                if not val.is_integer():
                    errors.append(f"Discrete feature '{name}' = {val} must be an integer in [{int(min_v)}, {int(max_v)}].")
                    continue
                cleaned[name] = float(int(val))
            else:
                cleaned[name] = val

        if errors:
            return self._error_msg(request_id, errors)

        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "is_valid": True,
                "cleaned_features": cleaned,
                "approx_age_years": approx_age_years,
                "vectors": {
                    "ds1_21": [cleaned[c] for c in FEATURES_DS1_21],
                    "ds2_18": convert_clean_to_ds2_raw_18(cleaned),
                    "ds3_18": [cleaned[c] for c in FEATURES_DS3_18],
                },
                "active_risk_factors": self._collect_risk_factors(cleaned, lang=str(context.get("lang", "en"))),
                "active_risk_factors_en": self._collect_risk_factors(cleaned, lang="en"),
                "active_risk_factors_vi": self._collect_risk_factors(cleaned, lang="vi"),
                "warnings": warnings,
            },
            model_version=self.model_version,
        )
