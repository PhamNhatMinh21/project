"""Huấn luyện cùng một kiến trúc 1D-CNN 3 tầng trên 3 tập dữ liệu khảo sát lớn (>200.000 mẫu)."""

import json
import os
import sys
import time
from typing import Dict, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.patient_data_agent import FEATURES_DS2_RAW_18, FEATURES_DS3_18
from cnn.cnn_models import TabularCNN1D_3Layer

MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")


def _resolve_project_path(path: str) -> str:
    if os.path.isabs(path):
        return path
    for base in (PROJECT_ROOT, os.path.join(PROJECT_ROOT, "tài liệu tham khảo"), DATA_DIR):
        cand = os.path.join(base, path)
        if os.path.exists(cand):
            return cand
    return os.path.join(PROJECT_ROOT, path)


# Ánh xạ mã khảo sát BRFSS 2021 về thang đo 18 đặc trưng thống nhất
def map_brfss2021_to_unified_18(df: pd.DataFrame) -> pd.DataFrame:
    part = pd.DataFrame(index=df.index)
    part["HighBP"] = (df["_RFHYPE6"] == 2).astype(np.float32)
    part["HighChol"] = (df["_RFCHOL3"] == 2).astype(np.float32)
    part["CholCheck"] = (df["_CHOLCH3"] == 1).astype(np.float32)
    bmi_s = (df["_BMI5"] / 100.0).clip(lower=12.0, upper=85.0)
    part["BMI"] = bmi_s.fillna(bmi_s.median()).astype(np.float32)
    part["Smoker"] = (df["SMOKE100"] == 1).astype(np.float32)
    part["Stroke"] = (df["CVDSTRK3"] == 1).astype(np.float32)
    part["HeartDiseaseorAttack"] = (df["_MICHD"] == 1).astype(np.float32)
    part["PhysActivity"] = (df["EXERANY2"] == 1).astype(np.float32)
    part["AnyHealthcare"] = (~df["PRIMINS1"].isin([88, 77, 99])).astype(np.float32)
    part["NoDocbcCost"] = (df["MEDCOST1"] == 1).astype(np.float32)
    part["GenHlth"] = df["GENHLTH"].where(df["GENHLTH"].isin([1, 2, 3, 4, 5]), 3.0).astype(np.float32)
    part["MentHlth"] = df["MENTHLTH"].replace({88: 0, 77: 0, 99: 0}).fillna(0).clip(0, 30).astype(np.float32)
    part["PhysHlth"] = df["PHYSHLTH"].replace({88: 0, 77: 0, 99: 0}).fillna(0).clip(0, 30).astype(np.float32)
    part["DiffWalk"] = (df["DIFFWALK"] == 1).astype(np.float32)
    part["Sex"] = (df["_SEX"] == 1).astype(np.float32)
    part["Age"] = df["_AGEG5YR"].where(df["_AGEG5YR"].between(1, 13), 7).astype(np.float32)
    part["Education"] = df["_EDUCAG"].where(df["_EDUCAG"].between(1, 4), 3).astype(np.float32)
    part["Income"] = df["_INCOMG1"].where(df["_INCOMG1"].between(1, 7), 4).astype(np.float32)
    return part[FEATURES_DS3_18]


def load_dataset_1(path: str = "data/diabetes_binary_health_indicators_BRFSS2015.csv") -> Tuple[np.ndarray, np.ndarray, int]:
    df = pd.read_csv(_resolve_project_path(path))
    raw_rows = len(df)
    df = df.dropna()
    return df[FEATURES_DS3_18].values.astype(np.float32), df["Diabetes_binary"].values.astype(np.int64), raw_rows


def load_dataset_2(path: str = "data/Diabetes Health Indicators.csv") -> Tuple[np.ndarray, np.ndarray, int]:
    df = pd.read_csv(_resolve_project_path(path))
    raw_rows = len(df)
    if "DIABTYPE" in df.columns:
        df = df.drop(columns=["DIABTYPE"])
    df = df[df["DIABETE4"].isin([1, 3])].copy()
    df["DIABETE4"] = df["DIABETE4"].map({3: 0, 1: 1})
    for col in FEATURES_DS2_RAW_18:
        df[col] = df[col].fillna(df[col].median())
    return df[FEATURES_DS2_RAW_18].values.astype(np.float32), df["DIABETE4"].values.astype(np.int64), raw_rows


# Gom nhóm các dòng trùng vector đặc trưng X để phân chia train/test 0% rò rỉ
def _as_row_bytes(X: np.ndarray) -> np.ndarray:
    arr = np.ascontiguousarray(X, dtype=np.float32).copy()
    arr[arr == 0.0] = 0.0
    return arr.view(f"|V{arr.shape[1] * 4}").ravel()


def compute_feature_group_ids(X: np.ndarray) -> np.ndarray:
    _, group_ids = np.unique(_as_row_bytes(X), return_inverse=True)
    return group_ids.astype(np.int64)


def count_feature_overlap(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, y_test: np.ndarray) -> Tuple[int, int]:
    tr_keys = _as_row_bytes(X_train).tolist()
    te_keys = _as_row_bytes(X_test).tolist()
    tr_set = set(tr_keys)
    feat_ov = sum(1 for k in te_keys if k in tr_set)
    tr_xy = set(zip(tr_keys, y_train.astype(np.int64).tolist()))
    xy_ov = sum(1 for pair in zip(te_keys, y_test.astype(np.int64).tolist()) if pair in tr_xy)
    return int(feat_ov), int(xy_ov)


def split_group_stratified(X: np.ndarray, y: np.ndarray, n_splits: int = 5, seed: int = 42) -> Tuple[np.ndarray, np.ndarray]:
    groups = compute_feature_group_ids(X)
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    return next(sgkf.split(X, y, groups))


# Tạo Dataset 3 cân bằng 300k mẫu: tách nhóm độc lập trước rồi mới cân bằng riêng trong tập train
def build_and_load_dataset_3(
    path_ds1: str = "data/diabetes_binary_health_indicators_BRFSS2015.csv",
    path_ds2: str = "data/Diabetes Health Indicators.csv",
    out_csv_path: str = "data/diabetes_dataset3_balanced_300k.csv",
    force_rebuild: bool = False,
) -> Tuple[np.ndarray, np.ndarray, int, np.ndarray]:
    out_csv_path = _resolve_project_path(out_csv_path)
    path_ds1 = _resolve_project_path(path_ds1)
    path_ds2 = _resolve_project_path(path_ds2)
    os.makedirs(os.path.dirname(out_csv_path), exist_ok=True)

    if os.path.exists(out_csv_path) and not force_rebuild:
        df_bal = pd.read_csv(out_csv_path)
        if "split" in df_bal.columns and set(df_bal["split"].unique()).issubset({"train", "test"}):
            X = df_bal[FEATURES_DS3_18].values.astype(np.float32)
            y = df_bal["Diabetes_binary"].values.astype(np.int64)
            is_train = df_bal["split"].values == "train"
            feat_ov, xy_ov = count_feature_overlap(X[is_train], y[is_train], X[~is_train], y[~is_train])
            if feat_ov == 0 and xy_ov == 0 and int(is_train.sum()) > 0 and int((~is_train).sum()) > 0:
                return X, y, len(df_bal), is_train

    df1 = pd.read_csv(path_ds1).dropna().copy()
    part1 = df1[FEATURES_DS3_18].copy()
    part1["Diabetes_binary"] = df1["Diabetes_binary"].values.astype(np.int64)

    df2 = pd.read_csv(path_ds2).copy()
    df2 = df2[df2["DIABETE4"].isin([1, 2, 3, 4])].copy()
    part2 = map_brfss2021_to_unified_18(df2)
    part2["Diabetes_binary"] = df2["DIABETE4"].map({3: 0, 1: 1, 2: 1, 4: 1}).values.astype(np.int64)

    merged = pd.concat([part1, part2], ignore_index=True)
    X_all = merged[FEATURES_DS3_18].values.astype(np.float32)
    y_all = merged["Diabetes_binary"].values.astype(np.int64)
    merged["feat_group"] = compute_feature_group_ids(X_all)

    tr_idx, te_idx = split_group_stratified(X_all, y_all, n_splits=3, seed=42)
    train_pool, test_pool = merged.iloc[tr_idx].copy(), merged.iloc[te_idx].copy()

    test_unique = test_pool.drop_duplicates(subset=["feat_group"], keep="first")
    te_pos_pool = test_unique[test_unique["Diabetes_binary"] == 1]
    te_neg_pool = test_unique[test_unique["Diabetes_binary"] == 0]
    n_te = min(30000, len(te_pos_pool), len(te_neg_pool))
    test_df = pd.concat([
        te_neg_pool.sample(n=n_te, replace=False, random_state=42),
        te_pos_pool.sample(n=n_te, replace=False, random_state=42),
    ], ignore_index=True).sample(frac=1.0, random_state=42)
    test_df["split"] = "test"

    tr_pos_pool = train_pool[train_pool["Diabetes_binary"] == 1]
    tr_neg_pool = train_pool[train_pool["Diabetes_binary"] == 0]
    train_df = pd.concat([
        tr_neg_pool.sample(n=120000, replace=len(tr_neg_pool) < 120000, random_state=42),
        tr_pos_pool.sample(n=120000, replace=len(tr_pos_pool) < 120000, random_state=42),
    ], ignore_index=True).sample(frac=1.0, random_state=42)
    train_df["split"] = "train"

    df_bal = pd.concat([train_df, test_df], ignore_index=True).drop(columns=["feat_group"])
    df_bal = df_bal.sample(frac=1.0, random_state=42).reset_index(drop=True)
    df_bal.to_csv(out_csv_path, index=False)

    X = df_bal[FEATURES_DS3_18].values.astype(np.float32)
    y = df_bal["Diabetes_binary"].values.astype(np.int64)
    is_train = df_bal["split"].values == "train"
    feat_ov, xy_ov = count_feature_overlap(X[is_train], y[is_train], X[~is_train], y[~is_train])
    if feat_ov != 0 or xy_ov != 0:
        raise RuntimeError(f"Dataset 3 overlap check failed: feat_ov={feat_ov}, xy_ov={xy_ov}")
    return X, y, len(df_bal), is_train


def compute_class_weights(y: np.ndarray) -> torch.Tensor:
    counts = np.maximum(np.bincount(y, minlength=2).astype(np.float32), 1.0)
    return torch.tensor(float(len(y)) / (2.0 * counts), dtype=torch.float32)


# Huấn luyện và đánh giá kiến trúc TabularCNN1D_3Layer trên tập train/test tách sạch
def train_and_evaluate_same_cnn(
    X: np.ndarray,
    y: np.ndarray,
    epochs: int = 5,
    batch_size: int = 512,
    lr: float = 1e-3,
    is_train_mask: Optional[np.ndarray] = None,
) -> Tuple[nn.Module, StandardScaler, Dict[str, float]]:
    if is_train_mask is not None:
        X_train, y_train = X[is_train_mask], y[is_train_mask]
        X_test, y_test = X[~is_train_mask], y[~is_train_mask]
        split_strategy = "precomputed_disjoint_group_split"
    else:
        tr_idx, te_idx = split_group_stratified(X, y, n_splits=5, seed=42)
        X_train, y_train = X[tr_idx], y[tr_idx]
        X_test, y_test = X[te_idx], y[te_idx]
        split_strategy = "stratified_group_by_feature_profile"

    feat_ov, xy_ov = count_feature_overlap(X_train, y_train, X_test, y_test)
    if feat_ov != 0 or xy_ov != 0:
        raise RuntimeError(f"Train/test overlap detected: feat_ov={feat_ov}, xy_ov={xy_ov}")

    scaler = StandardScaler()
    X_tr_sc = scaler.fit_transform(X_train)
    X_te_sc = scaler.transform(X_test)

    np.random.seed(42)
    torch.manual_seed(42)
    train_ds = TensorDataset(torch.tensor(X_tr_sc, dtype=torch.float32), torch.tensor(y_train, dtype=torch.long))
    test_ds = TensorDataset(torch.tensor(X_te_sc, dtype=torch.float32), torch.tensor(y_test, dtype=torch.long))
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False)

    model = TabularCNN1D_3Layer(input_dim=18, num_classes=2, dropout=0.3)
    criterion = nn.CrossEntropyLoss(weight=compute_class_weights(y_train))
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    model.train()
    for ep in range(epochs):
        total_loss = 0.0
        for bx, by in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * bx.size(0)
        print(f"    Epoch {ep + 1}/{epochs} - Loss: {total_loss / len(train_ds):.4f}")

    model.eval()
    probs_list = []
    with torch.no_grad():
        for bx, _ in test_loader:
            probs_list.append(torch.softmax(model(bx), dim=1).cpu().numpy())

    y_prob = np.concatenate(probs_list)
    y_pred = np.argmax(y_prob, axis=1)
    unique_test = int(len(np.unique(_as_row_bytes(X_test))))

    metrics = {
        "architecture": "TabularCNN1D_3Layer (Same Architecture)",
        "input_dim": 18,
        "num_parameters": int(sum(p.numel() for p in model.parameters())),
        "split_strategy": split_strategy,
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "test_unique_feature_profiles": unique_test,
        "test_feature_overlap_with_train": int(feat_ov),
        "test_xy_overlap_with_train": int(xy_ov),
        "positive_rate": round(float(np.mean(y)), 4),
        "train_positive_rate": round(float(np.mean(y_train)), 4),
        "test_positive_rate": round(float(np.mean(y_test)), 4),
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob[:, 1])), 4),
    }
    return model, scaler, metrics


def save_checkpoint(filepath: str, model: nn.Module, scaler: StandardScaler, feature_names: list, dataset_name: str, total_rows: int, metrics: Dict[str, float]) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    torch.save({
        "model_state_dict": model.state_dict(),
        "scaler_mean": scaler.mean_.tolist(),
        "scaler_scale": scaler.scale_.tolist(),
        "feature_names": feature_names,
        "dataset_name": dataset_name,
        "total_rows": total_rows,
        "metrics": metrics,
    }, filepath)


def main() -> None:
    os.makedirs(MODELS_DIR, exist_ok=True)
    summary_report = {}

    jobs = [
        ("dataset_1_brfss2015_253k", "cnn1d_same_ds1.pt", "Dataset_1_BRFSS_2015_253k", FEATURES_DS3_18, lambda: (*load_dataset_1(), None)),
        ("dataset_2_brfss2021_433k", "cnn1d_same_ds2.pt", "Dataset_2_BRFSS_2021_433k", FEATURES_DS2_RAW_18, lambda: (*load_dataset_2(), None)),
        ("dataset_3_balanced_300k", "cnn1d_same_ds3.pt", "Dataset_3_Balanced_Cohort_300k", FEATURES_DS3_18, build_and_load_dataset_3),
    ]

    for idx, (rep_key, fname, ds_name, feat_names, loader_fn) in enumerate(jobs, 1):
        t0 = time.time()
        print(f"\n[{idx}/3] Training {ds_name}...")
        X, y, rows, mask = loader_fn()
        model, scaler, met = train_and_evaluate_same_cnn(X, y, epochs=5, is_train_mask=mask)
        met["total_dataset_rows"] = rows
        if len(X) != rows:
            met["valid_rows"] = int(len(X))
        met["training_time_sec"] = round(time.time() - t0, 2)
        save_checkpoint(os.path.join(MODELS_DIR, fname), model, scaler, feat_names, ds_name, rows, met)
        summary_report[rep_key] = met
        print(f"  -> Acc={met['accuracy']}, Recall={met['recall']}, F1={met['f1_score']}, AUC={met['roc_auc']}")

    with open(os.path.join(MODELS_DIR, "training_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(summary_report, f, indent=2, ensure_ascii=False)
    print(f"\nSaved all 3 checkpoints to: {MODELS_DIR}")


if __name__ == "__main__":
    main()
