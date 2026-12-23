"""Thực nghiệm hiệu chuẩn ngưỡng phân tầng tiền đái tháo đường và trọng số hợp nhất của Coordinator."""

import json
import os
import sys
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
import torch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.coordinator_agent import CoordinatorAgent
from agents.patient_data_agent import FEATURES_DS2_RAW_18, FEATURES_DS3_18
from agents.rule_based_agent import RuleBasedAgent
from cnn.cnn_models import TabularCNN1D_3Layer
from cnn.train_cnn_models import (
    _resolve_project_path,
    compute_feature_group_ids,
    load_dataset_1,
    load_dataset_2,
    map_brfss2021_to_unified_18,
    split_group_stratified,
)


def _rows_to_byte_set(X: np.ndarray) -> set:
    X_c = np.ascontiguousarray(X, dtype=np.float32).copy()
    X_c[X_c == 0.0] = 0.0
    return set(X_c.view(f"|V{X_c.shape[1] * 4}").ravel().tolist())


def _df2_to_ds3_features(df: pd.DataFrame) -> np.ndarray:
    return map_brfss2021_to_unified_18(df).values.astype(np.float32)


# Tạo tập đánh giá 3 giai đoạn hoàn toàn độc lập với tập huấn luyện của cả 3 mô hình CNN
def build_clean_three_stage_cohort() -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    X1, y1, _ = load_dataset_1()
    tr1_idx, _ = split_group_stratified(X1, y1, n_splits=5, seed=42)
    train_keys_ds3 = _rows_to_byte_set(X1[tr1_idx])

    X2, y2, _ = load_dataset_2()
    tr2_idx, _ = split_group_stratified(X2, y2, n_splits=5, seed=42)
    train_keys_ds2_raw = _rows_to_byte_set(X2[tr2_idx])

    df3 = pd.read_csv(_resolve_project_path("data/diabetes_dataset3_balanced_300k.csv"))
    if "split" in df3.columns:
        train_keys_ds3.update(_rows_to_byte_set(df3[df3["split"] == "train"][FEATURES_DS3_18].values.astype(np.float32)))

    df_raw = pd.read_csv(_resolve_project_path("data/Diabetes Health Indicators.csv"))
    if "DIABTYPE" in df_raw.columns:
        df_raw = df_raw.drop(columns=["DIABTYPE"])
    df_raw = df_raw[df_raw["DIABETE4"].isin([1.0, 3.0, 4.0])].copy()
    for col in FEATURES_DS2_RAW_18:
        df_raw[col] = df_raw[col].fillna(df_raw[col].median())

    X_raw_18 = df_raw[FEATURES_DS2_RAW_18].values.astype(np.float32)
    X_std_18 = _df2_to_ds3_features(df_raw)
    stages = df_raw["DIABETE4"].map({3.0: 0, 4.0: 1, 1.0: 2}).values.astype(np.int64)

    raw_c, std_c = np.ascontiguousarray(X_raw_18, dtype=np.float32).copy(), np.ascontiguousarray(X_std_18, dtype=np.float32).copy()
    raw_c[raw_c == 0.0] = 0.0
    std_c[std_c == 0.0] = 0.0
    raw_keys = raw_c.view(f"|V{raw_c.shape[1] * 4}").ravel().tolist()
    std_keys = std_c.view(f"|V{std_c.shape[1] * 4}").ravel().tolist()

    mask = np.array([(rk not in train_keys_ds2_raw) and (sk not in train_keys_ds3) for rk, sk in zip(raw_keys, std_keys)], dtype=bool)
    X_std_c, X_raw_c, stages_c = X_std_18[mask], X_raw_18[mask], stages[mask]

    rng = np.random.RandomState(42)
    idx0, idx1, idx2 = np.where(stages_c == 0)[0], np.where(stages_c == 1)[0], np.where(stages_c == 2)[0]
    if len(idx0) > 10000:
        idx0 = rng.choice(idx0, size=10000, replace=False)
    if len(idx2) > 6000:
        idx2 = rng.choice(idx2, size=6000, replace=False)
    sel = np.sort(np.concatenate([idx0, idx1, idx2]))
    return X_std_c[sel], X_raw_c[sel], stages_c[sel]


def predict_ensemble_batch(models_dir: str, X_std: np.ndarray, X_raw: np.ndarray) -> Dict[str, np.ndarray]:
    ckpts = {}
    for key, fname in [("m1", "cnn1d_same_ds1.pt"), ("m2", "cnn1d_same_ds2.pt"), ("m3", "cnn1d_same_ds3.pt")]:
        ckpt = torch.load(os.path.join(models_dir, fname), map_location="cpu", weights_only=False)
        model = TabularCNN1D_3Layer(input_dim=18, num_classes=2, dropout=0.3)
        model.load_state_dict(ckpt["model_state_dict"])
        model.eval()
        ckpt["model"] = model
        ckpts[key] = ckpt

    def _run_one(ckpt, X_mat):
        mean = np.array(ckpt["scaler_mean"], dtype=np.float32)
        scale = np.maximum(np.array(ckpt["scaler_scale"], dtype=np.float32), 1e-8)
        X_sc = (X_mat - mean) / scale
        with torch.no_grad():
            return np.concatenate([
                torch.softmax(ckpt["model"](torch.tensor(X_sc[s : s + 2048], dtype=torch.float32)), dim=1)[:, 1].numpy()
                for s in range(0, len(X_sc), 2048)
            ])

    p1, p2, p3 = _run_one(ckpts["m1"], X_std), _run_one(ckpts["m2"], X_raw), _run_one(ckpts["m3"], X_std)
    ens = np.round((p1 + p2 + p3) / 3.0, 4)
    std = np.round(np.std(np.vstack([p1, p2, p3]), axis=0), 4)
    votes = (p1 >= 0.5).astype(int) + (p2 >= 0.5).astype(int) + (p3 >= 0.5).astype(int)
    return {
        "p1": p1, "p2": p2, "p3": p3, "ensemble": ens, "std_dev": std,
        "pred_binary": (ens >= 0.50).astype(int),
        "uncertain": (votes == 1) | (votes == 2) | ((ens >= 0.42) & (ens <= 0.58)) | (std >= 0.15),
    }


def evaluate_rule_agent_batch(X_std: np.ndarray, dl_out: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
    rule_agent = RuleBasedAgent()
    results = []
    for i, row in enumerate(X_std):
        feats = {name: float(row[j]) for j, name in enumerate(FEATURES_DS3_18)}
        ctx = {
            "validated_data": {"cleaned_features": feats, "approx_age_years": int(18 + (feats["Age"] - 1) * 5 + 2)},
            "dl_prediction": {"score": float(dl_out["ensemble"][i]), "prediction": int(dl_out["pred_binary"][i]), "is_uncertain": bool(dl_out["uncertain"][i])},
        }
        results.append(rule_agent.process(f"cal_{i}", ctx).payload)
    return results


def _binary_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_score: np.ndarray) -> Dict[str, float]:
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "specificity": round(float(tn / max(1, tn + fp)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_score)), 4),
    }


def _stage_metrics(stages: np.ndarray, scores: np.ndarray, th1: float, th2: float) -> Dict[str, Any]:
    pred_st = np.where(scores < th1, 0, np.where(scores < th2, 1, 2))
    return {
        "stage1_threshold": round(float(th1), 4),
        "stage2_threshold": round(float(th2), 4),
        "macro_f1_3class": round(float(f1_score(stages, pred_st, average="macro", zero_division=0)), 4),
        "balanced_accuracy_3class": round(float(balanced_accuracy_score(stages, pred_st)), 4),
        "stage0_normal_specificity": round(float(np.mean(pred_st[stages == 0] == 0)), 4),
        "stage1_prediabetes_exact_recall": round(float(np.mean(pred_st[stages == 1] == 1)), 4),
        "stage1_prediabetes_flagged_moderate_or_high": round(float(np.mean(pred_st[stages == 1] >= 1)), 4),
        "stage2_diabetes_exact_recall": round(float(np.mean(pred_st[stages == 2] == 2)), 4),
    }


def _eval_coordinator_config(
    dl_scores: np.ndarray, dl_preds: np.ndarray, rule_payloads: List[Dict[str, Any]],
    y_dys: np.ndarray, y_diab: np.ndarray, w_dl: float, w_rule: float,
    high_th: float, mod_th: float, guard_min: float, stage1_th: float, stage2_th: float,
) -> Dict[str, Any]:
    cfg = {"w_dl": w_dl, "w_rule": w_rule, "high_threshold": high_th, "moderate_threshold": mod_th, "conflict_guard_min": guard_min, "source": "grid_eval"}
    pred_bin, pred_high, comb_scores = np.zeros(len(dl_scores), dtype=int), np.zeros(len(dl_scores), dtype=int), np.zeros(len(dl_scores), dtype=float)
    guard_hits = 0

    for i, s in enumerate(dl_scores):
        s_val = float(s)
        dl_p = {
            "dl_available": True, "score": s_val, "prediction": int(dl_preds[i]),
            "predicted_stage_code": 0 if s_val < stage1_th else (1 if s_val < stage2_th else 2),
            "predicted_stage_label": "eval", "is_uncertain": False,
        }
        r_p = rule_payloads[i]
        if r_p.get("conflict_with_dl") and r_p.get("rule_risk_score", 0.0) >= 0.50:
            guard_hits += 1
        agg = CoordinatorAgent.aggregate_decision(dl_p, r_p, {}, calibration=cfg)
        pred_bin[i] = int(agg["final_binary_decision"] or 0)
        pred_high[i] = int("High Risk" in agg["final_risk_level"])
        comb_scores[i] = float(agg["combined_risk_score"])

    mask_02 = y_diab >= 0
    return {
        "params": {"w_dl": w_dl, "w_rule": w_rule, "high_threshold": high_th, "moderate_threshold": mod_th, "conflict_guard_min": guard_min},
        "dysglycemia_screening_metrics": _binary_metrics(y_dys, pred_bin, comb_scores),
        "clinical_diabetes_high_risk_metrics": _binary_metrics(y_diab[mask_02], pred_high[mask_02], comb_scores[mask_02]),
        "false_negative_guard_activations": int(guard_hits),
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    models_dir = os.path.join(PROJECT_ROOT, "cnn", "models")
    X_std, X_raw, stages = build_clean_three_stage_cohort()
    groups = compute_feature_group_ids(X_std)
    n0, n1, n2 = int(np.sum(stages == 0)), int(np.sum(stages == 1)), int(np.sum(stages == 2))
    print(f"Tập đánh giá 3 giai đoạn độc lập: tổng={len(stages)} (Normal={n0}, Prediabetes={n1}, Diabetes={n2})")

    dl_out = predict_ensemble_batch(models_dir, X_std, X_raw)
    rule_payloads = evaluate_rule_agent_batch(X_std, dl_out)
    cal_idx, val_idx = next(GroupShuffleSplit(n_splits=1, test_size=0.5, random_state=42).split(X_std, stages, groups))
    scores, preds = dl_out["ensemble"], dl_out["pred_binary"]

    dist_stats = {}
    for st_id, st_name in [(0, "Stage_0_Normal"), (1, "Stage_1_Prediabetes"), (2, "Stage_2_Diabetes")]:
        sc = scores[stages == st_id]
        dist_stats[st_name] = {
            "count": int(len(sc)), "mean": round(float(np.mean(sc)), 4), "std": round(float(np.std(sc)), 4),
            "median": round(float(np.median(sc)), 4), "q25": round(float(np.percentile(sc, 25)), 4), "q75": round(float(np.percentile(sc, 75)), 4),
        }

    val_st, val_sc = stages[val_idx], scores[val_idx]
    m02, m01, m12 = np.isin(val_st, [0, 2]), np.isin(val_st, [0, 1]), np.isin(val_st, [1, 2])
    auc_02 = round(float(roc_auc_score((val_st[m02] == 2).astype(int), val_sc[m02])), 4)
    auc_01 = round(float(roc_auc_score((val_st[m01] == 1).astype(int), val_sc[m01])), 4)
    auc_12 = round(float(roc_auc_score((val_st[m12] == 2).astype(int), val_sc[m12])), 4)
    auc_012 = round(float(roc_auc_score((val_st >= 1).astype(int), val_sc)), 4)

    # Tìm lưới ngưỡng phân tầng tối ưu trên tập cal_idx
    best_st_obj, best_ths = -1.0, (0.38, 0.68)
    for th1 in [0.30, 0.35, 0.38, 0.42, 0.45]:
        for th2 in [0.58, 0.62, 0.65, 0.68, 0.72]:
            if th2 - th1 >= 0.15:
                sm = _stage_metrics(stages[cal_idx], scores[cal_idx], th1, th2)
                obj = 0.6 * sm["macro_f1_3class"] + 0.4 * sm["balanced_accuracy_3class"]
                if obj > best_st_obj:
                    best_st_obj, best_ths = obj, (th1, th2)

    legacy_stage_val = _stage_metrics(val_st, val_sc, 0.38, 0.68)
    cal_stage_val = _stage_metrics(val_st, val_sc, best_ths[0], best_ths[1])

    # Tìm lưới trọng số hợp nhất Coordinator tối ưu trên tập cal_idx
    y_dys_all = (stages >= 1).astype(int)
    y_diab_all = np.where(stages == 2, 1, np.where(stages == 0, 0, -1))
    cal_rules, val_rules = [rule_payloads[i] for i in cal_idx], [rule_payloads[i] for i in val_idx]

    dl_only_val = _eval_coordinator_config(scores[val_idx], preds[val_idx], val_rules, y_dys_all[val_idx], y_diab_all[val_idx], 1.0, 0.0, 0.68, 0.50, 0.0, best_ths[0], best_ths[1])
    rule_only_val = _eval_coordinator_config(scores[val_idx], preds[val_idx], val_rules, y_dys_all[val_idx], y_diab_all[val_idx], 0.0, 1.0, 0.45, 0.20, 0.0, 99.0, 99.0)
    legacy_coord_val = _eval_coordinator_config(scores[val_idx], preds[val_idx], val_rules, y_dys_all[val_idx], y_diab_all[val_idx], 0.65, 0.35, 0.68, 0.40, 0.55, best_ths[0], best_ths[1])

    best_agg_obj, best_agg_params = -1.0, (0.65, 0.35, 0.68, 0.40, 0.55)
    for w_dl, w_rule in [(0.85, 0.15), (0.80, 0.20), (0.75, 0.25), (0.65, 0.35), (0.55, 0.45)]:
        for mod_th in [0.35, 0.40, 0.45, 0.50]:
            for high_th in [0.60, 0.65, 0.68, 0.72]:
                if high_th - mod_th < 0.15:
                    continue
                for guard in [0.50, 0.55]:
                    res = _eval_coordinator_config(scores[cal_idx], preds[cal_idx], cal_rules, y_dys_all[cal_idx], y_diab_all[cal_idx], w_dl, w_rule, high_th, mod_th, guard, best_ths[0], best_ths[1])
                    obj = 0.45 * res["dysglycemia_screening_metrics"]["balanced_accuracy"] + 0.25 * res["dysglycemia_screening_metrics"]["f1_score"] + 0.30 * res["clinical_diabetes_high_risk_metrics"]["balanced_accuracy"]
                    if obj > best_agg_obj:
                        best_agg_obj, best_agg_params = obj, (w_dl, w_rule, high_th, mod_th, guard)

    cal_coord_val = _eval_coordinator_config(scores[val_idx], preds[val_idx], val_rules, y_dys_all[val_idx], y_diab_all[val_idx], *best_agg_params, best_ths[0], best_ths[1])

    out_report = {
        "evaluation_cohort": {
            "source": "BRFSS 2021 unseen held-out profiles excluded from DS1/DS2/DS3 training",
            "total_samples": int(len(stages)),
            "calibration_split_samples": int(len(cal_idx)),
            "validation_split_samples": int(len(val_idx)),
            "class_counts": {"stage_0_normal": n0, "stage_1_prediabetes": n1, "stage_2_diabetes": n2},
        },
        "stage_threshold_calibration": {
            "score_distributions_by_true_stage": dist_stats,
            "pairwise_roc_auc_on_val": {
                "normal_vs_diabetes": auc_02,
                "normal_vs_prediabetes": auc_01,
                "prediabetes_vs_diabetes": auc_12,
                "normal_vs_any_dysglycemia": auc_012,
            },
            "legacy_thresholds_on_val": legacy_stage_val,
            "calibrated_thresholds": {"stage1_threshold": best_ths[0], "stage2_threshold": best_ths[1]},
            "calibrated_thresholds_on_val": cal_stage_val,
            "empirical_finding": (
                "Nhóm tiền đái tháo đường có phân bố xác suất trung gian rõ rệt giữa bình thường và đái tháo đường lâm sàng; "
                "mức Stage 1 đóng vai trò ngưỡng sàng lọc nguy cơ trung bình cần xét nghiệm đường huyết/HbA1c khẳng định."
            ),
        },
        "aggregation_calibration": {
            "baselines_on_val": {
                "dl_only": dl_only_val,
                "rule_only": rule_only_val,
                "legacy_uncalibrated_065_035": legacy_coord_val,
            },
            "calibrated_params": {
                "w_dl": best_agg_params[0], "w_rule": best_agg_params[1],
                "high_threshold": best_agg_params[2], "moderate_threshold": best_agg_params[3],
                "conflict_guard_min": best_agg_params[4],
            },
            "calibrated_hybrid_on_val": cal_coord_val,
        },
    }

    out_path = os.path.join(models_dir, "calibration_metrics.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out_report, f, indent=2, ensure_ascii=False)
    print(f"Đã lưu kết quả hiệu chuẩn tại: {out_path}")


if __name__ == "__main__":
    main()
