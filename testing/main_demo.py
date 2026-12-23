"""Kịch bản trình diễn luồng Multi-Agent đầu cuối và thực nghiệm đối chứng Ablation Study (B0 - B3)."""

import os
import sys
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, recall_score

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.coordinator_agent import CoordinatorAgent
from agents.patient_data_agent import BINARY_FEATURES, DEFAULT_OPTIONAL_FEATURES, FEATURES_DS2_RAW_18, FEATURES_DS3_18
from cnn.train_cnn_models import load_dataset_2, map_brfss2021_to_unified_18, split_group_stratified

TEST_CASES: List[Dict[str, Any]] = [
    {
        "case_id": "CASE_01_HIGH_RISK",
        "title": "62-year-old Patient, Obesity (BMI=32.5), Hypertension, High Cholesterol & Heart Disease",
        "expected_positive": 1,
        "question": "What diagnostic tests are required for diabetes with high blood pressure and obesity, and what are the complications?",
        "patient_data": {
            "HighBP": 1, "HighChol": 1, "CholCheck": 1, "BMI": 32.5, "Smoker": 1, "Stroke": 0,
            "HeartDiseaseorAttack": 1, "PhysActivity": 0, "Fruits": 0, "Veggies": 1, "HvyAlcoholConsump": 0,
            "AnyHealthcare": 1, "NoDocbcCost": 0, "GenHlth": 4, "MentHlth": 5, "PhysHlth": 10,
            "DiffWalk": 1, "Sex": 1, "Age": 62, "Education": 4, "Income": 5,
        },
    },
    {
        "case_id": "CASE_02_PREDIABETES_BORDERLINE",
        "title": "48-year-old Patient, Overweight (BMI=28.4), Hypertension, Sedentary (Borderline Profile)",
        "expected_positive": 1,
        "question": "How should prediabetes be managed with diet and physical activity to prevent Type 2 diabetes?",
        "patient_data": {
            "HighBP": 1, "HighChol": 1, "CholCheck": 1, "BMI": 28.4, "Smoker": 0, "Stroke": 0,
            "HeartDiseaseorAttack": 0, "PhysActivity": 0, "GenHlth": 3, "DiffWalk": 0, "Sex": 0, "Age": 48,
        },
    },
    {
        "case_id": "CASE_03_LOW_RISK_HEALTHY",
        "title": "26-year-old Healthy Adult, BMI=21.2, Regular Exercise, No Comorbidities",
        "expected_positive": 0,
        "question": "How can healthy young adults prevent diabetes?",
        "patient_data": {
            "HighBP": 0, "HighChol": 0, "CholCheck": 1, "BMI": 21.2, "Smoker": 0, "Stroke": 0,
            "HeartDiseaseorAttack": 0, "PhysActivity": 1, "Fruits": 1, "Veggies": 1,
            "HvyAlcoholConsump": 0, "GenHlth": 1, "DiffWalk": 0, "Sex": 0, "Age": 26,
        },
    },
    {
        "case_id": "CASE_04_CONFLICT_FALSE_NEGATIVE_GUARD",
        "title": "30-year-old Patient with Severe Obesity (BMI=36.0) + Hypertension + Prior Stroke",
        "expected_positive": 1,
        "question": "Does severe obesity combined with hypertension and stroke history increase diabetes risk?",
        "patient_data": {
            "HighBP": 1, "HighChol": 1, "CholCheck": 1, "BMI": 36.0, "Smoker": 0, "Stroke": 1,
            "HeartDiseaseorAttack": 0, "PhysActivity": 1, "GenHlth": 2, "DiffWalk": 0, "Sex": 1, "Age": 30,
        },
    },
]


# Bốn cấu hình đối chứng từ mô hình đơn lẻ (B0, B1, B2) đến hệ Multi-Agent đầy đủ (B3)
def _predict_b0_single_dl(coord: CoordinatorAgent, pdata: Dict[str, Any], req_id: str) -> Dict[str, Any]:
    d_msg = coord.data_agent.process(req_id, {"patient_data": pdata})
    if d_msg.status != "ok":
        return {"pred": 0, "score": 0.0, "kg_items": 0, "has_guard": False, "has_rl": False, "has_audit": False}
    dl_msg = coord.dl_agent.process(req_id, {"validated_data": d_msg.payload})
    m1 = dl_msg.payload.get("model_breakdown", {}).get("model_1_ds1_brfss2015", {})
    return {"pred": int(m1.get("prediction", 0)), "score": float(m1.get("probability", 0.0)), "kg_items": 0, "has_guard": False, "has_rl": False, "has_audit": False}


def _predict_b1_rule_only(coord: CoordinatorAgent, pdata: Dict[str, Any], req_id: str) -> Dict[str, Any]:
    d_msg = coord.data_agent.process(req_id, {"patient_data": pdata})
    if d_msg.status != "ok":
        return {"pred": 0, "score": 0.0, "kg_items": 0, "has_guard": False, "has_rl": False, "has_audit": False}
    r_msg = coord.rule_agent.process(req_id, {"validated_data": d_msg.payload, "dl_prediction": {"score": 0.0, "prediction": 0, "is_uncertain": False}})
    r_score = float(r_msg.payload.get("rule_risk_score", 0.0))
    return {"pred": int(r_score >= 0.40), "score": r_score, "kg_items": 0, "has_guard": False, "has_rl": False, "has_audit": False}


def _predict_b2_raw_hybrid(coord: CoordinatorAgent, pdata: Dict[str, Any], req_id: str) -> Dict[str, Any]:
    d_msg = coord.data_agent.process(req_id, {"patient_data": pdata})
    if d_msg.status != "ok":
        return {"pred": 0, "score": 0.0, "kg_items": 0, "has_guard": False, "has_rl": False, "has_audit": False}
    ctx = {"validated_data": d_msg.payload}
    dl_msg = coord.dl_agent.process(req_id, ctx)
    ctx["dl_prediction"] = dl_msg.payload
    r_msg = coord.rule_agent.process(req_id, ctx)
    raw_linear = 0.65 * float(dl_msg.payload.get("score", 0.0)) + 0.35 * float(r_msg.payload.get("rule_risk_score", 0.0))
    return {"pred": int(raw_linear >= 0.50), "score": round(raw_linear, 4), "kg_items": 0, "has_guard": False, "has_rl": False, "has_audit": False}


def _predict_b3_full_mas(coord: CoordinatorAgent, pdata: Dict[str, Any], question: str, req_id: str) -> Dict[str, Any]:
    res = coord.run_workflow(patient_data=pdata, user_question=question, request_id=req_id)
    sys_dec = res.get("system_decision", {})
    kg_ev = res.get("kg_rag_evidence", {})
    ev_cnt = int(kg_ev.get("one_hop_count", 0)) + int(kg_ev.get("two_hop_count", 0)) + int(kg_ev.get("passage_count", 0))
    has_guard = bool(res.get("rule_evaluation", {}).get("conflict_with_dl", False)) or bool(sys_dec.get("requires_human_review", False))
    return {
        "pred": int(sys_dec.get("final_binary_decision") == 1),
        "score": float(sys_dec.get("combined_risk_score", 0.0)),
        "kg_items": ev_cnt,
        "has_guard": has_guard,
        "has_rl": bool((res.get("rl_followup_plan") or {}).get("recommended_followup")),
        "has_audit": len((res.get("audit_trace") or {}).get("trace_steps", [])) >= 6,
    }


def _build_heldout_brfss_sample(n_per_class: int = 100) -> List[Dict[str, Any]]:
    X2, y2, _ = load_dataset_2()
    _, test_idx = split_group_stratified(X2, y2, n_splits=5, seed=42)
    X_te, y_te = X2[test_idx], y2[test_idx]
    rng = np.random.RandomState(42)
    indices = np.concatenate([
        rng.choice(np.where(y_te == 1)[0], size=n_per_class, replace=False),
        rng.choice(np.where(y_te == 0)[0], size=n_per_class, replace=False),
    ])
    X_std = map_brfss2021_to_unified_18(pd.DataFrame(X_te[indices], columns=FEATURES_DS2_RAW_18)).values.astype(np.float32)
    y_sub = y_te[indices]

    samples = []
    for i in range(len(X_std)):
        p_dict = {**DEFAULT_OPTIONAL_FEATURES, **{name: float(X_std[i, j]) for j, name in enumerate(FEATURES_DS3_18)}}
        for col in BINARY_FEATURES | {"GenHlth", "MentHlth", "PhysHlth", "Age", "Education", "Income"}:
            p_dict[col] = int(round(p_dict[col]))
        samples.append({"case_id": f"BRFSS21_HELDOUT_{i:03d}", "expected_positive": int(y_sub[i]), "patient_data": p_dict})
    return samples


def evaluate_baselines_b0_to_b3(coordinator_live: CoordinatorAgent) -> None:
    print("\n" + "=" * 96)
    print("ABLATION STUDY: B0 (Single DL) vs B1 (Rule Only) vs B2 (Raw Hybrid) vs B3 (Full MAS)")
    print("=" * 96)

    configs = {k: [] for k in ("B0: Single DL Model Only", "B1: Rule-Based Agent Only", "B2: Raw DL+Rule (No KG/Guard/RL)", "B3: Full Multi-Agent System")}
    for c in TEST_CASES:
        pd_in, cid, exp_y = c["patient_data"], c["case_id"], c["expected_positive"]
        configs["B0: Single DL Model Only"].append((_predict_b0_single_dl(coordinator_live, pd_in, cid), exp_y))
        configs["B1: Rule-Based Agent Only"].append((_predict_b1_rule_only(coordinator_live, pd_in, cid), exp_y))
        configs["B2: Raw DL+Rule (No KG/Guard/RL)"].append((_predict_b2_raw_hybrid(coordinator_live, pd_in, cid), exp_y))
        configs["B3: Full Multi-Agent System"].append((_predict_b3_full_mas(coordinator_live, pd_in, c["question"], cid), exp_y))

    print("\n[A] Kết quả trên 4 Ca Lâm sàng Đại diện:")
    print(f"{'Configuration':<35} | {'Case Acc':<12} | {'KG/RAG Items':<13} | {'Guard/Review':<12} | {'RL & Audit':<12}")
    print("-" * 96)
    for cname, rows in configs.items():
        n = len(rows)
        acc = sum(int(r["pred"] == y) for r, y in rows)
        kg_s = sum(r["kg_items"] for r, _ in rows)
        gd_s = sum(int(r["has_guard"]) for r, _ in rows)
        ra_s = sum(int(r["has_rl"] and r["has_audit"]) for r, _ in rows)
        print(f"{cname:<35} | {acc}/{n} ({acc/n:>4.0%})   | {kg_s:<13} | {gd_s}/{n} ({gd_s/n:>4.0%})   | {ra_s}/{n} ({ra_s/n:>4.0%})")

    heldout = _build_heldout_brfss_sample(100)
    batch_coord = CoordinatorAgent(models_dir="cnn/models", cypher_path="graph/kb_diabetes.cypher", use_llm=False, use_dense_embedding=False, connect_neo4j=False)
    y_true = [s["expected_positive"] for s in heldout]
    b0_p, b1_p, b2_p, b3_p = [], [], [], []
    kg_hits = gd_hits = au_hits = 0

    for s in heldout:
        b0_p.append(_predict_b0_single_dl(batch_coord, s["patient_data"], s["case_id"])["pred"])
        b1_p.append(_predict_b1_rule_only(batch_coord, s["patient_data"], s["case_id"])["pred"])
        b2_p.append(_predict_b2_raw_hybrid(batch_coord, s["patient_data"], s["case_id"])["pred"])
        r3 = _predict_b3_full_mas(batch_coord, s["patient_data"], "", s["case_id"])
        b3_p.append(r3["pred"])
        kg_hits += int(r3["kg_items"] > 0)
        gd_hits += int(r3["has_guard"])
        au_hits += int(r3["has_audit"])

    print(f"\n[B] Đối chứng trên {len(heldout)} hồ sơ BRFSS 2021 Held-Out (100 Pos / 100 Neg):")
    print(f"{'Configuration':<35} | {'Accuracy':<9} | {'Bal.Acc':<9} | {'Recall':<8} | {'F1':<8} | {'MAS Coverage':<26}")
    print("-" * 96)
    for cname, preds_list, mas_str in [
        ("B0: Single DL Model Only", b0_p, "0% / 0% / 0%"),
        ("B1: Rule-Based Agent Only", b1_p, "0% / 0% / 0%"),
        ("B2: Raw DL+Rule (No KG/Guard/RL)", b2_p, "0% / 0% / 0%"),
        ("B3: Full Multi-Agent System", b3_p, f"KG={kg_hits/len(heldout):.0%}, Rev={gd_hits/len(heldout):.0%}, Audit={au_hits/len(heldout):.0%}"),
    ]:
        print(
            f"{cname:<35} | {accuracy_score(y_true, preds_list):<9.4f} | "
            f"{balanced_accuracy_score(y_true, preds_list):<9.4f} | "
            f"{recall_score(y_true, preds_list, zero_division=0):<8.4f} | "
            f"{f1_score(y_true, preds_list, zero_division=0):<8.4f} | {mas_str:<26}"
        )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    coordinator = CoordinatorAgent(models_dir="cnn/models", cypher_path="graph/kb_diabetes.cypher", use_llm=False)
    case1 = TEST_CASES[0]
    res1 = coordinator.run_workflow(patient_data=case1["patient_data"], user_question=case1["question"], request_id=case1["case_id"])

    print("\n[AGENT EXECUTION TRACE]:")
    for step in res1["audit_trace"]["trace_steps"]:
        print(f"  - {step['agent']:<22} | status={step['status']:<8} | latency={step['latency_ms']:>6.2f} ms")
    print("\n" + res1["explanation_report"])

    evaluate_baselines_b0_to_b3(coordinator)


if __name__ == "__main__":
    main()
