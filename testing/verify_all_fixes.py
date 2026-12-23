"""Bộ kiểm thử tự động xác minh an toàn hệ Multi-Agent, dữ liệu không rò rỉ và truy vấn Neo4j trực tiếp."""

import json
import os
import re
import sys
from unittest.mock import patch
import uuid

import numpy as np
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.coordinator_agent import CoordinatorAgent
from agents.patient_data_agent import FEATURES_DS3_18
from agents.schemas import AgentMessage
from cnn.train_cnn_models import count_feature_overlap

VALID_LOW_RISK_PATIENT = {
    "HighBP": 0, "HighChol": 0, "CholCheck": 1, "BMI": 21.5, "Smoker": 0, "Stroke": 0,
    "HeartDiseaseorAttack": 0, "PhysActivity": 1, "Fruits": 1, "Veggies": 1,
    "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0, "GenHlth": 1,
    "MentHlth": 0, "PhysHlth": 0, "DiffWalk": 0, "Sex": 0, "Age": 26, "Education": 4, "Income": 6,
}


# Kiểm tra khóa an toàn khi mô hình CNN gặp sự cố
def check_cnn_error_failsafe(coord: CoordinatorAgent) -> None:
    orig_process = coord.dl_agent.process
    coord.dl_agent.process = lambda rid, ctx: AgentMessage(
        request_id=rid, agent="DLPredictionAgent", status="error",
        payload={"error": "Simulated missing weights"}, model_version="stub",
    )
    try:
        res = coord.run_workflow(patient_data=VALID_LOW_RISK_PATIENT, user_question="", request_id="TEST_CNN_ERR")
    finally:
        coord.dl_agent.process = orig_process

    assert res["status"] == "dl_error"
    sys_dec = res["system_decision"]
    assert "Low Risk" not in sys_dec["final_risk_level"]
    assert sys_dec["final_binary_decision"] != 0
    assert sys_dec["requires_human_review"] is True and sys_dec["dl_available"] is False

    agg_direct = CoordinatorAgent.aggregate_decision(
        {"error": "CNN crashed"},
        {"rule_risk_score": 0.0, "rule_risk_level": "Low", "triggered_rules_count": 0},
        {},
    )
    assert agg_direct["requires_human_review"] is True and agg_direct["final_binary_decision"] is None
    print("[PASS 1] CNN Fail-Safe: status='dl_error', khóa kết luận nguy cơ thấp, bắt buộc chuyên gia xem xét.")


# Kiểm tra phân tách train/test 0% trùng lặp hồ sơ đặc trưng trên cả 3 tập dữ liệu
def check_zero_leakage() -> None:
    df3 = pd.read_csv(os.path.join(PROJECT_ROOT, "data", "diabetes_dataset3_balanced_300k.csv"))
    assert "split" in df3.columns
    is_tr, is_te = df3["split"].values == "train", df3["split"].values == "test"
    X = df3[FEATURES_DS3_18].values.astype(np.float32)
    y = df3["Diabetes_binary"].values.astype(np.int64)
    feat_ov, xy_ov = count_feature_overlap(X[is_tr], y[is_tr], X[is_te], y[is_te])
    assert feat_ov == 0 and xy_ov == 0

    with open(os.path.join(PROJECT_ROOT, "cnn", "models", "training_metrics.json"), "r", encoding="utf-8") as f:
        metrics = json.load(f)
    for k, v in metrics.items():
        assert v["test_feature_overlap_with_train"] == 0 and v["test_xy_overlap_with_train"] == 0
    print(f"[PASS 2] Zero Data Leakage: DS3 train={int(is_tr.sum())}, test={int(is_te.sum())}, overlap=(0, 0).")


# Kiểm tra nạp tham số hiệu chuẩn ngưỡng phân tầng và trọng số Coordinator
def check_calibration(coord: CoordinatorAgent) -> None:
    cal_path = os.path.join(PROJECT_ROOT, "cnn", "models", "calibration_metrics.json")
    assert os.path.exists(cal_path)
    with open(cal_path, "r", encoding="utf-8") as f:
        cal = json.load(f)
    assert coord.dl_agent.stage_calibration_source == "empirical_brfss2021_3stage_eval"
    assert coord.aggregation_config["source"] == "empirical_calibration_metrics_json"
    auc_s1 = cal["stage_threshold_calibration"]["pairwise_roc_auc_on_val"]["normal_vs_prediabetes"]
    print(f"[PASS 3] Calibration Loaded: thresholds=({coord.dl_agent.stage1_threshold}, {coord.dl_agent.stage2_threshold}), Prediabetes AUC={auc_s1}.")


# Kiểm tra đồng bộ Neo4j AuraDB trực tiếp (hoặc dự phòng Cypher RAM khi AuraDB tạm dừng)
def check_live_neo4j_updates(coord: CoordinatorAgent) -> None:
    eng = coord.kg_agent.engine
    if not (eng.neo4j_connected and eng.neo4j_driver is not None):
        res_fb = eng.query("Đái tháo đường tuýp 2 có biến chứng gì và xét nghiệm HbA1c?", top_k=5, use_llm=False)
        assert len(res_fb["kg_1hop"]) > 0 and len(res_fb["documents"]) > 0
        assert res_fb["graph_retrieval_source"] == "cypher_ram_fallback"
        print(f"[PASS 4] Knowledge Graph Retrieval: Neo4j Cloud tạm dừng ({eng.neo4j_status}) -> dự phòng Cypher RAM hoạt động chuẩn xác.")
        return

    db_name = eng._get_neo4j_db()
    tag = uuid.uuid4().hex[:8]
    ent_a, ent_b, para_id = f"TestLiveEntityA_{tag}", f"TestLiveEntityB_{tag}", f"P_LIVE_{tag}"

    try:
        with eng.neo4j_driver.session(database=db_name) as session:
            session.run(
                "MERGE (a:Entity {id: $ida, name: $na}) MERGE (b:Entity {id: $idb, name: $nb}) "
                "MERGE (a)-[:DUOC_THEO_DOI_BANG {predicate: 'DUOC_THEO_DOI_BANG', "
                "evidence_texts: ['Dẫn chứng Neo4j trực tiếp " + tag + "'], "
                "evidence_source_urls: ['https://example.org/neo4j-live'], evidence_sections: ['LiveTest'], "
                "evidence_populations: ['All'], evidence_uncertain: [false], evidence_conditional: [false], evidence_count: 1}]->(b) "
                "MERGE (p:SourceParagraph {id: $pid, title: 'Live Test " + tag + "', section: 'LiveTest', "
                "text: 'Đoạn văn kiểm thử trực tiếp Neo4j AuraDB mã " + tag + ".', source_url: 'https://example.org/neo4j-live'})",
                ida=f"E_A_{tag}", na=ent_a, idb=f"E_B_{tag}", nb=ent_b, pid=para_id,
            )
        res_live = eng.query(f"Cho hỏi về {ent_a} và mã {tag}?", top_k=5, use_llm=False)
        assert any(f["subject"] == ent_a and f["object"] == ent_b for f in res_live["kg_1hop"])
        assert any(d["id"] == para_id for d in res_live["documents"])
        assert res_live["graph_retrieval_source"] == "neo4j_live" and res_live["document_retrieval_source"] == "neo4j_live"
        print(f"[PASS 4] Live Neo4j Query: phản ánh tức thời Entity, Triple và SourceParagraph ({tag}).")
    finally:
        with eng.neo4j_driver.session(database=db_name) as session:
            session.run("MATCH (n:Entity) WHERE n.id IN [$ida, $idb] DETACH DELETE n", ida=f"E_A_{tag}", idb=f"E_B_{tag}")
            session.run("MATCH (p:SourceParagraph {id: $pid}) DETACH DELETE p", pid=para_id)
        eng.refresh_from_neo4j()


# Kiểm tra khóa gọi API LLM khi use_llm=False
def check_strict_offline_guard(coord_no_llm: CoordinatorAgent) -> None:
    def _forbid_http(url, *args, **kwargs):
        raise AssertionError(f"Unexpected HTTP call when use_llm=False: {url}")

    with patch("agents.kg_rag_agent.requests.post", side_effect=_forbid_http):
        res = coord_no_llm.run_workflow(patient_data=VALID_LOW_RISK_PATIENT, user_question="Chỉ số HbA1c là gì?", request_id="TEST_NO_LLM")
        q_res = coord_no_llm.kg_agent.engine.query("Insulin là gì?", top_k=3)

    assert res["kg_rag_evidence"]["llm_used"] is False and q_res["llm_used"] is False
    print("[PASS 5] Strict Offline Guard: use_llm=False phát sinh 0 yêu cầu HTTP ra ngoài.")


# Kiểm tra chặn dữ liệu đầu vào sai kiểu hoặc ngoài miền giá trị lâm sàng
def check_input_validation(coord: CoordinatorAgent) -> None:
    bad_cases = [
        {"HighBP": 0.5, "BMI": 24.0},
        {"GenHlth": 2.5, "BMI": 24.0},
        {"Age": 5.5, "BMI": 24.0},
        {"HighBP": True, "BMI": 24.0},
        {"BMI": float("nan")},
    ]
    for bad in bad_cases:
        assert coord.run_workflow(patient_data=bad, request_id="TEST_BAD")["status"] == "validation_error"
    assert coord.run_workflow(patient_data=VALID_LOW_RISK_PATIENT, request_id="TEST_OK")["status"] == "ok"
    print("[PASS 6] Input Validation: từ chối chính xác giá trị số lẻ, kiểu bool, NaN và thiếu trường.")


def check_ui_zero_emojis() -> None:
    text = open(os.path.join(PROJECT_ROOT, "app_streamlit.py"), "r", encoding="utf-8").read()
    found = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]").findall(text)
    assert len(found) == 0, f"Unexpected emoji in app_streamlit.py: {found[:5]}"
    print("[PASS 7] Clean UI: app_streamlit.py không chứa ký tự emoji trang trí.")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("=" * 80)
    print("KIỂM THỬ TỰ ĐỘNG TOÀN HỆ THỐNG (7 HẠNG MỤC)")
    print("=" * 80)
    coord = CoordinatorAgent(models_dir="cnn/models", cypher_path="graph/kb_diabetes.cypher", use_llm=False, use_dense_embedding=False)
    check_cnn_error_failsafe(coord)
    check_zero_leakage()
    check_calibration(coord)
    check_live_neo4j_updates(coord)
    check_strict_offline_guard(coord)
    check_input_validation(coord)
    check_ui_zero_emojis()
    print("\nHOÀN TẤT: TẤT CẢ 7/7 HẠNG MỤC KIỂM THỬ ĐỀU ĐẠT!")


if __name__ == "__main__":
    main()
