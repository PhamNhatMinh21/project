"""Agent dự đoán nguy cơ đái tháo đường bằng tổ hợp 3 mô hình 1D-CNN."""

import json
import os
import sys
from typing import Any, Dict, List
import numpy as np
import torch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.bilingual import STAGE_LABELS_BILINGUAL, tr
from agents.schemas import AgentMessage, BaseAgent
from cnn.cnn_models import TabularCNN1D_3Layer

STAGE_LABELS = {k: v["en"] for k, v in STAGE_LABELS_BILINGUAL.items()}

MODEL_SPECS = [
    ("m1", "cnn1d_same_ds1.pt", "model_1_ds1_brfss2015", "ds3_18", "Dataset_1_BRFSS_2015_253k", 253680),
    ("m2", "cnn1d_same_ds2.pt", "model_2_ds2_brfss2021", "ds2_18", "Dataset_2_BRFSS_2021_433k", 433323),
    ("m3", "cnn1d_same_ds3.pt", "model_3_ds3_balanced300k", "ds3_18", "Dataset_3_Balanced_Cohort_300k", 300000),
]


class DLPredictionAgent(BaseAgent):
    def __init__(self, models_dir: str = "cnn/models"):
        super().__init__(name="DLPredictionAgent", model_version="same_arch_1dcnn_3datasets_v1.0")
        if os.path.isabs(models_dir):
            self.models_dir = models_dir
        else:
            cand = os.path.join(PROJECT_ROOT, models_dir)
            self.models_dir = cand if os.path.exists(cand) else os.path.join(PROJECT_ROOT, "cnn", "models")
        self.models_loaded = False
        self.checkpoints: Dict[str, Dict[str, Any]] = {}
        self.stage1_threshold = 0.38
        self.stage2_threshold = 0.68
        self.stage_calibration_source = "default_uncalibrated"
        self.load_pretrained_models()

    # Nạp 3 checkpoint 1D-CNN cùng thống kê scaler và ngưỡng phân tầng đã hiệu chuẩn
    def load_pretrained_models(self) -> bool:
        paths = [(key, os.path.join(self.models_dir, fname)) for key, fname, *_ in MODEL_SPECS]
        if not all(os.path.exists(p) for _, p in paths):
            self.models_loaded = False
            return False

        loaded: Dict[str, Dict[str, Any]] = {}
        for key, path in paths:
            ckpt = torch.load(path, map_location="cpu", weights_only=False)
            model = TabularCNN1D_3Layer(input_dim=18, num_classes=2, dropout=0.3)
            model.load_state_dict(ckpt["model_state_dict"])
            model.eval()
            ckpt["model"] = model
            loaded[key] = ckpt

        self.checkpoints = loaded
        self.models_loaded = True

        cal_path = os.path.join(self.models_dir, "calibration_metrics.json")
        if os.path.exists(cal_path):
            try:
                with open(cal_path, "r", encoding="utf-8") as f:
                    best_th = json.load(f).get("stage_threshold_calibration", {}).get("calibrated_thresholds", {})
                if "stage1_threshold" in best_th and "stage2_threshold" in best_th:
                    self.stage1_threshold = float(best_th["stage1_threshold"])
                    self.stage2_threshold = float(best_th["stage2_threshold"])
                    self.stage_calibration_source = "empirical_brfss2021_3stage_eval"
            except Exception:
                pass
        return True

    @staticmethod
    def _scale_vector(vec: List[float], mean: List[float], scale: List[float]) -> torch.Tensor:
        arr = np.array(vec, dtype=np.float32)
        scaled = (arr - np.array(mean, dtype=np.float32)) / np.maximum(np.array(scale, dtype=np.float32), 1e-8)
        return torch.tensor(scaled, dtype=torch.float32).unsqueeze(0)

    # Suy luận đồng thời trên 3 mô hình CNN và tổng hợp xác suất, độ lệch chuẩn, mức nguy cơ
    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        if not self.models_loaded and not self.load_pretrained_models():
            return AgentMessage(
                request_id=request_id,
                agent=self.name,
                status="error",
                payload={"error": "Pre-trained 1D-CNN weights not found in 'models/'."},
                model_version=self.model_version,
            )

        vectors = context.get("validated_data", {}).get("vectors", {})
        if not (vectors.get("ds3_18") and vectors.get("ds2_18")):
            return AgentMessage(
                request_id=request_id,
                agent=self.name,
                status="error",
                payload={"error": "Missing 18-feature vectors from PatientDataAgent."},
                model_version=self.model_version,
            )

        probs: List[float] = []
        preds: List[int] = []
        breakdown: Dict[str, Dict[str, Any]] = {}

        with torch.no_grad():
            for ckpt_key, _, out_key, vec_key, default_ds, default_rows in MODEL_SPECS:
                ckpt = self.checkpoints[ckpt_key]
                x = self._scale_vector(vectors[vec_key], ckpt["scaler_mean"], ckpt["scaler_scale"])
                prob = float(torch.softmax(ckpt["model"](x), dim=1)[0, 1].item())
                pred = int(prob >= 0.5)
                probs.append(prob)
                preds.append(pred)
                breakdown[out_key] = {
                    "dataset": ckpt.get("dataset_name", default_ds),
                    "dataset_rows": ckpt.get("total_rows", default_rows),
                    "architecture": "TabularCNN1D_3Layer (18 features)",
                    "probability": round(prob, 4),
                    "prediction": pred,
                }

        ensemble_score = round(sum(probs) / len(probs), 4)
        model_std_dev = round(float(np.std(probs)), 4)
        pos_votes = sum(preds)
        is_uncertain = bool((pos_votes in (1, 2)) or (0.42 <= ensemble_score <= 0.58) or (model_std_dev >= 0.15))
        stage_code = 0 if ensemble_score < self.stage1_threshold else (1 if ensemble_score < self.stage2_threshold else 2)
        lang = str(context.get("lang", "en")).strip().lower()
        lang_key = "en" if lang == "en" else "vi"

        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "architecture": "TabularCNN1D_3Layer (Same Architecture across 3 Datasets, 18 features)",
                "prediction": int(ensemble_score >= 0.50),
                "score": ensemble_score,
                "predicted_stage_code": stage_code,
                "predicted_stage_label": STAGE_LABELS_BILINGUAL[stage_code][lang_key],
                "predicted_stage_label_en": STAGE_LABELS_BILINGUAL[stage_code]["en"],
                "stage_thresholds": {
                    "stage1_threshold": self.stage1_threshold,
                    "stage2_threshold": self.stage2_threshold,
                    "calibration_source": self.stage_calibration_source,
                },
                "prediabetes_screening_note": tr(
                    lang,
                    "Phân tầng nguy cơ dùng các ngưỡng hiệu chuẩn trên tổ hợp 1D-CNN; ngưỡng tiền đái tháo đường cần kiểm tra HbA1c/FPG.",
                    "Predicted stage uses calibrated binary-CNN ensemble probability bands; moderate/prediabetes band indicates elevated screening risk requiring HbA1c/FPG confirmation.",
                ),
                "positive_votes": f"{pos_votes}/3",
                "model_std_dev": model_std_dev,
                "is_uncertain": is_uncertain,
                "model_breakdown": breakdown,
            },
            model_version=self.model_version,
        )
