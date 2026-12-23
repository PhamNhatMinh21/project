"""Giao diện Web Streamlit 4 tab cho hệ Multi-Agent Chẩn đoán, Tư vấn, Đồ thị tri thức và Giám sát an toàn."""

import html
import importlib
import json
import re
import requests
import streamlit as st
import streamlit.components.v1 as components

import agents.bilingual as bilingual
import agents.coordinator_agent as coordinator_agent
import agents.critic_agent as critic_agent
import agents.dl_prediction_agent as dl_prediction_agent
import agents.explanation_agent as explanation_agent
import agents.kg_rag_agent as kg_rag_agent
import agents.lang_agent as lang_agent
import agents.monitoring_agent as monitoring_agent
import agents.patient_data_agent as patient_data_agent
import agents.rl_agent as rl_agent
import agents.rule_based_agent as rule_based_agent

for _mod in (
    bilingual, lang_agent, patient_data_agent, dl_prediction_agent,
    rule_based_agent, rl_agent, explanation_agent, kg_rag_agent,
    critic_agent, monitoring_agent, coordinator_agent,
):
    importlib.reload(_mod)

from agents.bilingual import display_entity, display_relation
from agents.coordinator_agent import CoordinatorAgent
from agents.kg_rag_agent import KGRAGAgent

st.set_page_config(page_title="Multi-Agent Diabetes Diagnosis & Consultation System", layout="wide")

# Định dạng giao diện sáng, thẻ thông tin và thanh chuyển ngôn ngữ cố định góc phải
st.markdown(
    """
    <style>
    header[data-testid="stHeader"] { height: 2.4rem !important; background: transparent !important; pointer-events: none !important; }
    header[data-testid="stHeader"] button, header[data-testid="stHeader"] a { pointer-events: auto !important; }
    .block-container { max-width: 1020px !important; padding: 1.85rem 2rem 2.5rem 2rem !important; margin: 0 auto !important; }
    @media (max-width: 1420px) { .block-container { padding-top: 5.35rem !important; } }
    .st-key-ui_lang_selector {
        position: fixed !important; top: 2.35rem !important; right: 1.15rem !important; width: fit-content !important;
        z-index: 99999 !important; background: rgba(255, 255, 255, 0.96) !important; border: 1px solid #cbd5e1 !important;
        border-radius: 999px !important; padding: 0.15rem 0.65rem !important; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.14) !important; margin: 0 !important;
    }
    .st-key-ui_lang_selector label, .st-key-ui_lang_selector label p, .st-key-ui_lang_selector span { color: #0f172a !important; font-weight: 500 !important; }
    .st-key-ui_lang_selector div[data-testid="stRadio"] > div { gap: 0.35rem !important; }
    div[data-testid="stRadio"] { position: relative; z-index: 9999; }
    .main-header { background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%); color: white; padding: 1.25rem 1.65rem; border-radius: 12px; margin-bottom: 1.0rem; box-shadow: 0 4px 12px rgba(15, 23, 42, 0.10); }
    .main-header h2 { margin: 0 0 0.3rem 0; font-size: 1.55rem; font-weight: 700; color: #ffffff !important; }
    .main-header p { margin: 0; font-size: 0.92rem; color: #cbd5e1; }
    .status-pill { display: inline-block; padding: 0.2rem 0.68rem; border-radius: 999px; font-size: 0.77rem; font-weight: 600; margin: 0.55rem 0.5rem 0 0; background: rgba(16, 185, 129, 0.18); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.38); }
    .passage-card { background: #ffffff; color: #0f172a; border: 1px solid #e2e8f0; border-left: 4px solid #0ea5e9; padding: 0.95rem 1.15rem; border-radius: 8px; margin-bottom: 0.8rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03); }
    .passage-badge { background: #e0f2fe; color: #0369a1; font-weight: 700; font-size: 0.78rem; padding: 0.16rem 0.52rem; border-radius: 5px; margin-right: 0.45rem; }
    .triple-card { background: #ffffff; color: #0f172a; border: 1px solid #e2e8f0; border-left: 4px solid #10b981; padding: 0.85rem 1.1rem; border-radius: 8px; margin-bottom: 0.7rem; }
    .triple-card-2hop { background: #ffffff; color: #0f172a; border: 1px solid #e2e8f0; border-left: 4px solid #6366f1; padding: 0.85rem 1.1rem; border-radius: 8px; margin-bottom: 0.7rem; }
    .rule-card-high { background: #fef2f2; color: #0f172a; border: 1px solid #fecaca; border-left: 4px solid #ef4444; padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 0.6rem; }
    .rule-card-med { background: #fffbeb; color: #0f172a; border: 1px solid #fde68a; border-left: 4px solid #f59e0b; padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 0.6rem; }
    .rl-plan-card { background: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; border-left: 4px solid #0284c7; padding: 0.85rem 1.05rem; border-radius: 8px; margin-top: 0.65rem; font-size: 0.92rem; line-height: 1.55; }
    .trace-box { background: #f8fafc; border: 1px solid #cbd5e1; border-left: 4px solid #1d4ed8; padding: 0.85rem 1.1rem; border-radius: 8px; margin-bottom: 0.85rem; font-size: 0.91rem; line-height: 1.55; color: #1e293b; }
    .lang-box { background: #eff6ff; border: 1px solid #bfdbfe; border-left: 4px solid #2563eb; padding: 0.7rem 0.95rem; border-radius: 8px; margin-bottom: 0.65rem; font-size: 0.88rem; color: #1e3a8a; }
    .kpi-card { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 0.95rem 1.15rem; box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04); height: 100%; }
    .kpi-label { font-size: 0.79rem; color: #64748b; font-weight: 600; text-transform: uppercase; margin-bottom: 0.25rem; }
    .kpi-value { font-size: 1.35rem; font-weight: 700; color: #0f172a; }
    .kpi-sub { font-size: 0.8rem; color: #475569; margin-top: 0.2rem; }
    .chat-profile-pill { display: inline-block; background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; border-radius: 6px; padding: 0.28rem 0.65rem; font-size: 0.82rem; font-weight: 600; }
    .chat-profile-muted { display: inline-block; background: #f1f5f9; color: #475569; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0.28rem 0.65rem; font-size: 0.82rem; }
    .chat-meta-line { margin-top: 0.45rem; padding-top: 0.35rem; border-top: 1px dashed #e2e8f0; font-size: 0.8rem; color: #64748b; }
    .critic-banner-ok { background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; border-left: 4px solid #10b981; padding: 0.72rem 1rem; border-radius: 8px; margin-bottom: 0.65rem; font-size: 0.9rem; }
    .critic-banner-warn { background: #fffbeb; color: #92400e; border: 1px solid #fde68a; border-left: 4px solid #f59e0b; padding: 0.72rem 1rem; border-radius: 8px; margin-bottom: 0.65rem; font-size: 0.9rem; }
    .critic-banner-fail { background: #fef2f2; color: #991b1b; border: 1px solid #fecaca; border-left: 4px solid #ef4444; padding: 0.72rem 1rem; border-radius: 8px; margin-bottom: 0.65rem; font-size: 0.9rem; }
    .agent-chip-run { display: inline-block; background: #dcfce7; color: #166534; border: 1px solid #86efac; border-radius: 6px; padding: 0.2rem 0.56rem; font-size: 0.78rem; font-weight: 600; margin: 0.15rem 0.3rem 0.15rem 0; }
    .agent-chip-skip { display: inline-block; background: #f1f5f9; color: #94a3b8; border: 1px dashed #cbd5e1; border-radius: 6px; padding: 0.2rem 0.56rem; font-size: 0.78rem; text-decoration: line-through; margin: 0.15rem 0.3rem 0.15rem 0; }
    div[data-testid="stChatMessage"] { border-radius: 10px; padding: 0.65rem 0.9rem; margin-bottom: 0.45rem; border: 1px solid #f1f5f9; background-color: #ffffff; color: #0f172a; }
    div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] li, div[data-testid="stChatMessage"] h1, div[data-testid="stChatMessage"] h2, div[data-testid="stChatMessage"] h3, div[data-testid="stChatMessage"] h4, div[data-testid="stChatMessage"] strong { color: #0f172a; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_coordinator_v14() -> CoordinatorAgent:
    return CoordinatorAgent(
        models_dir="cnn/models",
        cypher_path="graph/kb_diabetes.cypher",
        use_llm=False,
        use_kg_llm=True,
        use_dense_embedding=True,
    )


DEFAULT_PATIENT = {
    "Age": 62, "Sex": 1, "BMI": 32.5, "GenHlth": 4,
    "HighBP": 1, "HighChol": 1, "HeartDiseaseorAttack": 1, "Stroke": 0,
    "PhysActivity": 0, "Smoker": 1, "DiffWalk": 0, "PhysHlth": 5,
}

# Từ điển nhãn giao diện song ngữ Anh - Việt
UI_TEXT = {
    "en": {
        "title": "Diabetes Diagnosis & Consultation",
        "subtitle": "1D-CNN • Clinical Rules • LangAgent • Neo4j & Gemini AI",
        "tab_diagnosis": "Diagnosis", "tab_consult": "Consultation",
        "tab_kg": "Knowledge Graph", "tab_monitor": "Safety Lab & Monitor",
        "patient_section": "Patient indicators", "age": "Age", "sex": "Sex", "male": "Male", "female": "Female",
        "bmi": "BMI", "gen_hlth": "General health · 1 excellent - 5 poor",
        "high_bp": "High blood pressure", "high_chol": "High cholesterol",
        "heart_dis": "Heart disease history", "stroke": "Prior stroke",
        "phys_act": "Physical activity", "smoker": "Smoker",
        "diff_walk": "Difficulty walking", "phys_hlth": "Poor physical health days / month",
        "yes": "Yes", "no": "No", "btn_diagnosis": "Run diagnosis", "spinner_diag": "Analyzing indicators...",
        "kpi_risk": "Screening decision", "kpi_cnn": "1D-CNN prediction", "kpi_rule": "Clinical rules", "kpi_kg": "Neo4j evidence",
        "diagnosis_title": "1. 1D-CNN prediction details", "cnn_card_title": "Predicted risk across 3 1D-CNN models",
        "brief_consult_title": "2. Brief consultation on indicators",
        "whatif_title": "3. Risk factor attribution & What-If lifestyle simulator",
        "whatif_sub": "Counterfactual factor impact (how much each factor adds to this patient's risk) + live lifestyle simulation:",
        "whatif_target_bmi": "Simulated Target BMI", "whatif_ex": "Regular Physical Activity",
        "whatif_nosmoke": "Quit Smoking", "whatif_bp": "Control Blood Pressure", "whatif_chol": "Control Cholesterol",
        "source_link": "View source article", "section_label": "Section",
        "disclaimer": "Notice: For reference and clinical support only; does not replace a doctor's diagnosis or prescription.",
        "consult_section": "Medical consultation", "spinner_consult": "Searching evidence and generating reply...",
        "kg_explorer_title": "Explore knowledge graph", "select_entity": "Select a medical entity:",
        "trace_title": "Retrieval summary", "trace_hop_label": "Depth", "trace_doc_label": "Passages", "trace_kg_label": "Graph paths",
        "trace_no_kg": "No matching graph edges.", "trace_no_doc": "No matching passages.", "no_triples": "No 1-hop or 2-hop triples retrieved.",
        "chat_placeholder": "Ask in English, Vietnamese, or mixed terms (e.g. 'tieu duong type 2 hba1c la gi')...", "new_chat_btn": "New chat",
        "attach_patient_label": "Include latest diagnosis profile", "attach_patient_none": "No diagnosis profile yet",
        "turn_selector_label": "Inspect evidence for reply:",
        "rules_expander_title": "Clinical rules & follow-up explanation", "rule_card_title": "Clinical rules triggered",
        "followup_title": "Follow-up & education pathway", "followup_label": "Follow-up", "education_label": "Education module", "rationale_label": "Rationale",
        "no_rules": "No high-risk clinical rules triggered for this profile.",
        "human_review_note": "Professional clinical review is advised due to high risk or model-rule divergence.",
        "evidence_expander_title": "Retrieval trace & source passages", "kg_expander_title": "Knowledge graph & relations",
        "kg_graph_empty": "No matching knowledge graph edges to visualize.", "trace_inherited_label": "Context carried over",
        "critic_expander_title": "Live Agent Pipeline Inspector (LangAgent -> Coordinator -> Critic)",
        "critic_checks_label": "Critic cross-check steps", "coord_agents_label": "Agent execution pipeline",
        "inspect_agent_label": "Inspect Input / Output JSON of Agent:",
        "lab_critic_title": "Critic Safety Trap Demo (Interactive Verification)",
        "lab_monitor_title": "Live Cross-Platform Request Monitor (Android Mobile & Web)",
    },
    "vi": {
        "title": "Chẩn đoán & Tư vấn Đái tháo đường",
        "subtitle": "1D-CNN • Luật lâm sàng • LangAgent • Neo4j & Gemini AI",
        "tab_diagnosis": "Chẩn đoán", "tab_consult": "Tư vấn hỏi đáp",
        "tab_kg": "Đồ thị tri thức", "tab_monitor": "Giám sát & Kiểm thử An toàn",
        "patient_section": "Chỉ số bệnh nhân", "age": "Tuổi", "sex": "Giới tính", "male": "Nam", "female": "Nữ",
        "bmi": "BMI", "gen_hlth": "Sức khỏe tổng quát · 1 rất tốt - 5 kém",
        "high_bp": "Tăng huyết áp", "high_chol": "Mỡ máu cao",
        "heart_dis": "Tiền sử bệnh tim", "stroke": "Tiền sử đột quỵ",
        "phys_act": "Vận động thể lực", "smoker": "Hút thuốc lá",
        "diff_walk": "Khó khăn đi lại", "phys_hlth": "Số ngày mệt mỏi thể chất / tháng",
        "yes": "Có", "no": "Không", "btn_diagnosis": "Chẩn đoán", "spinner_diag": "Đang phân tích chỉ số...",
        "kpi_risk": "Kết luận nguy cơ", "kpi_cnn": "Dự đoán 1D-CNN", "kpi_rule": "Luật lâm sàng", "kpi_kg": "Dẫn chứng Neo4j",
        "diagnosis_title": "1. Kết quả dự đoán 1D-CNN", "cnn_card_title": "Xác suất từ 3 mô hình 1D-CNN",
        "brief_consult_title": "2. Tư vấn ngắn về chỉ số",
        "whatif_title": "3. Phân tích yếu tố nguy cơ & Giả lập thay đổi lối sống (What-If)",
        "whatif_sub": "Mức đóng góp làm tăng nguy cơ trên chính hồ sơ này + thanh thử cải thiện lối sống trực tiếp:",
        "whatif_target_bmi": "Mục tiêu BMI giả lập", "whatif_ex": "Duy trì vận động thể lực",
        "whatif_nosmoke": "Bỏ hút thuốc lá", "whatif_bp": "Kiểm soát ổn định huyết áp", "whatif_chol": "Kiểm soát mỡ máu",
        "source_link": "Xem bài viết nguồn", "section_label": "Mục",
        "disclaimer": "Lưu ý: Kết quả chỉ mang tính tham khảo, không thay thế chẩn đoán hoặc đơn thuốc của bác sĩ.",
        "consult_section": "Tư vấn hỏi đáp", "spinner_consult": "Đang tìm dẫn chứng và trả lời...",
        "kg_explorer_title": "Tra cứu đồ thị tri thức", "select_entity": "Chọn thực thể y khoa:",
        "trace_title": "Tóm tắt truy xuất", "trace_hop_label": "Độ sâu suy luận", "trace_doc_label": "Đoạn văn bản", "trace_kg_label": "Đường đi đồ thị",
        "trace_no_kg": "Không có cạnh đồ thị khớp câu hỏi.", "trace_no_doc": "Không có đoạn văn bản phù hợp.", "no_triples": "Không tìm thấy bộ ba tri thức nào.",
        "chat_placeholder": "Nhập câu hỏi Tiếng Việt, Tiếng Anh hoặc không dấu (vd: 'tieu duong type 2 hba1c cao')...", "new_chat_btn": "Cuộc trò chuyện mới",
        "attach_patient_label": "Kèm hồ sơ vừa chẩn đoán", "attach_patient_none": "Chưa có hồ sơ chẩn đoán",
        "turn_selector_label": "Xem dẫn chứng cho lượt trả lời:",
        "rules_expander_title": "Cảnh báo luật lâm sàng & lộ trình theo dõi", "rule_card_title": "Luật lâm sàng kích hoạt",
        "followup_title": "Lộ trình theo dõi & giáo dục sức khỏe", "followup_label": "Lịch theo dõi", "education_label": "Nội dung tư vấn", "rationale_label": "Cơ sở đề xuất",
        "no_rules": "Không phát hiện cảnh báo nguy cơ cao từ tập luật lâm sàng.",
        "human_review_note": "Khuyến nghị bác sĩ xem xét trực tiếp do mức nguy cơ cao hoặc có chênh lệch giữa mô hình và tập luật.",
        "evidence_expander_title": "Tóm tắt truy xuất & đoạn văn nguồn", "kg_expander_title": "Đồ thị tri thức & các liên kết",
        "kg_graph_empty": "Chưa có liên kết đồ thị tri thức phù hợp để hiển thị.", "trace_inherited_label": "Ngữ cảnh kế thừa",
        "critic_expander_title": "Giám sát trực tiếp luồng Agent (LangAgent -> Coordinator -> Critic)",
        "critic_checks_label": "Chi tiết các bước kiểm tra chéo Critic", "coord_agents_label": "Chuỗi Agent thực thi & bỏ qua",
        "inspect_agent_label": "Xem chi tiết gói tin Input / Output JSON của Agent:",
        "lab_critic_title": "Kiểm thử Bẫy lỗi Critic Agent (Safety Trap Demo)",
        "lab_monitor_title": "Giám sát Request Đa nền tảng (Android Mobile & Web)",
    },
}


# Các hàm tiện ích định dạng thẻ nguy cơ, đường dẫn đồ thị song ngữ và sơ đồ mạng PyVis
def translate_risk_badge(risk_str: str, lang: str) -> tuple:
    if "High Risk" in risk_str:
        return ("Nguy cơ cao" if lang == "vi" else "High risk"), "#dc2626", "#fef2f2"
    if "Moderate Risk" in risk_str:
        return ("Nguy cơ trung bình" if lang == "vi" else "Moderate risk"), "#d97706", "#fffbeb"
    return ("Nguy cơ thấp" if lang == "vi" else "Low risk"), "#059669", "#ecfdf5"


def _fact_key(fact: dict) -> tuple:
    return (str(fact.get("via") or ""), str(fact.get("subject", "")), str(fact.get("predicate", "")), str(fact.get("object", "")))


def _format_fact_path_html(fact: dict, lang: str) -> str:
    subj = html.escape(display_entity(str(fact.get("subject", "")), lang))
    pred = html.escape(display_relation(str(fact.get("predicate", "")), lang))
    obj = html.escape(display_entity(str(fact.get("object", "")), lang))
    via = str(fact.get("via") or "").strip()
    if via:
        v_disp = html.escape(display_entity(via, lang))
        vp = str(fact.get("via_predicate") or "").strip()
        vp_txt = f"-&gt; {html.escape(display_relation(vp, lang))} -&gt;" if vp else "-&gt;"
        return f"<b>{v_disp}</b> <span style='color:#4f46e5; font-weight:600;'>{vp_txt}</span> {subj} <span style='color:#4f46e5; font-weight:600;'>-&gt; {pred} -&gt;</span> <b>{obj}</b>"
    return f"<b>{subj}</b> <span style='color:#059669; font-weight:600;'>-&gt; {pred} -&gt;</span> <b>{obj}</b>"


def _extract_cited_passage_indices(answer_text: str, total_passages: int) -> list:
    cited = []
    for m in re.findall(r"\[(?:Đoạn|Passage)\s*(\d+)\]", answer_text or "", flags=re.IGNORECASE):
        num = int(m)
        if 1 <= num <= total_passages and num not in cited:
            cited.append(num)
    return cited


def _compute_hop_summary(facts_used: list, one_hop: list, two_hop: list, lang: str) -> tuple:
    effective = facts_used if facts_used is not None else (list(one_hop) + list(two_hop))[:6]
    u1 = [f for f in effective if not f.get("via")]
    u2 = [f for f in effective if f.get("via")]
    extra_2 = max(len(two_hop) - len(u2), 0)
    if u2:
        detail = f"2-Hop · {len(u1)} cạnh 1-hop, {len(u2)} cạnh 2-hop" if lang == "vi" else f"2-Hop · {len(u1)} 1-hop, {len(u2)} 2-hop edges"
        return "2-Hop", detail, effective
    if u1:
        if lang == "vi":
            detail = f"1-Hop · {len(u1)} cạnh trực tiếp" + (f" · +{extra_2} cạnh 2-hop khác" if extra_2 else "")
        else:
            detail = f"1-Hop · {len(u1)} direct edge(s)" + (f" · +{extra_2} extra 2-hop" if extra_2 else "")
        return "1-Hop", detail, effective
    return "0-Hop", ("0-Hop · chỉ dùng văn bản" if lang == "vi" else "0-Hop · passages only"), effective


def _format_source_link_html(url: str, title: str = "", default_label: str = None, color: str = "#2563eb", bold: bool = False) -> str:
    raw_url = str(url or "#").strip()
    low_u, low_t = raw_url.lower(), str(title or "").lower()
    if "iris.who.int" in low_u or "who.int" in low_u or "who " in low_t:
        label = str(title).strip() if title and "who" in low_t else "WHO Diabetes Document (Official)"
    else:
        label = default_label or raw_url
    style = f"color:{color};" + (" text-decoration:none; font-weight:600;" if bold else "")
    return f"<a href='{html.escape(raw_url)}' target='_blank' style='{style}'>{html.escape(label)}</a>"


def render_pyvis_subgraph(center_entities, one_hop_triples, two_hop_triples=None, empty_msg=None, lang="vi"):
    if not (one_hop_triples or two_hop_triples):
        st.info(empty_msg or "Không tìm thấy liên kết đồ thị phù hợp.")
        return
    try:
        from pyvis.network import Network
    except ImportError:
        st.info("Install `pyvis` to view the interactive network graph.")
        return

    net = Network(height="400px", width="100%", directed=True, bgcolor="#ffffff", font_color="#1e293b")
    net.barnes_hut(gravity=-3400, central_gravity=0.22, spring_length=215)
    added = set()

    def ensure_node(canon_name, color, size=19, title=None):
        disp = display_entity(canon_name, lang)
        if disp and disp not in added:
            net.add_node(disp, label=disp, color=color, size=size, title=title or disp)
            added.add(disp)
        return disp

    for ent in center_entities or []:
        ensure_node(ent, "#ef4444", size=25, title=f"Entity: {display_entity(ent, lang)}")

    for f in (one_hop_triples or [])[:12]:
        sd = ensure_node(f["subject"], "#2563eb")
        od = ensure_node(f["object"], "#10b981")
        net.add_edge(sd, od, label=display_relation(f["predicate"], lang), title=f.get("evidence", ""), color="#10b981")

    for f in (two_hop_triples or [])[:8]:
        via = f.get("via")
        if via:
            vd = ensure_node(via, "#ef4444", size=22)
            sd = ensure_node(f["subject"], "#6366f1")
            vp = f.get("via_predicate") or ""
            net.add_edge(vd, sd, label=display_relation(vp, lang) if vp else "2-hop", color="#6366f1")
        else:
            sd = ensure_node(f["subject"], "#2563eb")
        od = ensure_node(f["object"], "#8b5cf6")
        net.add_edge(sd, od, label=display_relation(f["predicate"], lang), title=f.get("evidence", ""), color="#6366f1")

    refit_js = (
        "drawGraph();\n(function(){var el=document.getElementById('mynetwork');"
        "function refit(){if(typeof network!=='undefined'&&network&&el&&el.clientWidth>0){network.setSize('100%','400px');network.redraw();network.fit({animation:false});}}"
        "if(el&&typeof ResizeObserver!=='undefined'){var pw=el.clientWidth;new ResizeObserver(function(){if(el.clientWidth>0&&el.clientWidth!==pw){pw=el.clientWidth;refit();}}).observe(el);}"
        "if(typeof network!=='undefined'&&network){network.once('stabilizationIterationsDone',refit);}"
        "window.addEventListener('resize',refit);setTimeout(refit,120);setTimeout(refit,500);})();"
    )
    html_str = net.generate_html().replace("drawGraph();", refit_js, 1)
    components.html(html_str, height=420, scrolling=False)


# Các khối hiển thị dẫn chứng đoạn văn, đồ thị tri thức, luật lâm sàng và kiểm tra chéo Critic + JSON Inspector
def render_passages_trace_block(t: dict, lang: str, passages: list, one_hop: list, two_hop: list = None, facts_used: list = None, answer_text: str = "", inherited_entities: list = None):
    two_hop = two_hop or []
    _, hop_detail, effective_facts = _compute_hop_summary(facts_used, one_hop, two_hop, lang)
    unit = "Đoạn" if lang == "vi" else "Passage"
    cited = _extract_cited_passage_indices(answer_text, len(passages))

    if not passages:
        doc_sum = html.escape(t["trace_no_doc"])
    elif cited:
        c_str = html.escape(", ".join(f"[{unit} {n}]" for n in cited))
        doc_sum = f"Trích dẫn chính: <b>{c_str}</b> / {len(passages)} đoạn" if lang == "vi" else f"Cited: <b>{c_str}</b> / {len(passages)} passages"
    else:
        doc_sum = f"{len(passages)} đoạn trong ngữ cảnh" if lang == "vi" else f"{len(passages)} passage(s) in context"

    if effective_facts:
        kg_html = "".join(
            f"<div style='margin:0.18rem 0 0.18rem 0.4rem;'><span class='passage-badge' style='{'background:#e0e7ff; color:#3730a3;' if f.get('via') else 'background:#d1fae5; color:#065f46;'}'>{'[2-Hop]' if f.get('via') else '[1-Hop]'}</span> {_format_fact_path_html(f, lang)}</div>"
            for f in effective_facts
        )
    else:
        kg_html = f"<span style='color:#64748b;'>{html.escape(t['trace_no_kg'])}</span>"

    inh_disp = [display_entity(str(x), lang) for x in (inherited_entities or [])]
    inh_row = f"<div><b>• {html.escape(t['trace_inherited_label'])}:</b> {html.escape(', '.join(inh_disp))}</div>" if inh_disp else ""
    st.markdown(
        f"<div class='trace-box'><div style='font-weight:700; color:#1e3a8a; margin-bottom:0.35rem;'>{html.escape(t['trace_title'])}</div>"
        f"<div><b>• {html.escape(t['trace_hop_label'])}:</b> {html.escape(hop_detail)}</div>{inh_row}"
        f"<div><b>• {html.escape(t['trace_doc_label'])}:</b> {doc_sum}</div>"
        f"<div><b>• {html.escape(t['trace_kg_label'])}:</b>{kg_html}</div></div>",
        unsafe_allow_html=True,
    )

    if not passages:
        st.info("Không có đoạn văn phù hợp." if lang == "vi" else "No source passages retrieved.")
        return

    for idx, doc in enumerate(passages, 1):
        raw_title = str(doc.get("title", ""))
        link_html = _format_source_link_html(doc.get("source_url", "#"), title=raw_title, default_label=t["source_link"], color="#2563eb", bold=True)
        st.markdown(
            f"<div class='passage-card'><div style='margin-bottom:0.4rem;'><span class='passage-badge'>[{unit} {idx}]</span>"
            f"<b style='color:#0f172a;'>{html.escape(raw_title)}</b><span style='color:#64748b; font-size:0.88rem;'> — {t['section_label']}: {html.escape(str(doc.get('section', '')))}</span></div>"
            f"<div style='color:#1e293b; font-size:0.94rem; line-height:1.55; margin-bottom:0.45rem;'>\"{html.escape(str(doc.get('text', '')))}\"</div>"
            f"<div style='font-size:0.83rem;'>{link_html}</div></div>",
            unsafe_allow_html=True,
        )


def render_kg_subgraph_block(t: dict, lang: str, one_hop: list, detected_entities: list, two_hop: list = None, facts_used: list = None):
    two_hop = two_hop or []
    col_l, col_r = st.columns([1.15, 1.0])
    with col_l:
        effective = facts_used if facts_used is not None else (list(one_hop) + list(two_hop))[:6]
        used_keys = {_fact_key(f) for f in effective}
        groups = [(1, one_hop), (2, two_hop)]
        if any(g for _, g in groups):
            cnt = 0
            for hop_num, grp in groups:
                for f in grp:
                    cnt += 1
                    cls = "triple-card-2hop" if hop_num == 2 else "triple-card"
                    b_style = "background:#e0e7ff; color:#3730a3;" if hop_num == 2 else "background:#d1fae5; color:#065f46;"
                    l_color = "#4f46e5" if hop_num == 2 else "#059669"
                    extra = "" if _fact_key(f) in used_keys else f"<span style='color:#64748b; font-size:0.78rem; margin-left:0.35rem;'>· {'Tham khảo thêm' if lang == 'vi' else 'Extra'}</span>"
                    st.markdown(
                        f"<div class='{cls}'><div style='font-size:0.94rem; margin-bottom:0.28rem;'><span class='passage-badge' style='{b_style}'>[{hop_num}-Hop • KG-{cnt}]</span>{_format_fact_path_html(f, lang)}{extra}</div>"
                        f"<div style='color:#334155; font-size:0.88rem; margin-bottom:0.28rem;'><i>\"{html.escape(str(f.get('evidence', '')))}\"</i></div>"
                        f"<div style='font-size:0.8rem;'>{_format_source_link_html(f.get('source_url', '#'), color=l_color)}</div></div>",
                        unsafe_allow_html=True,
                    )
        else:
            st.info(t["no_triples"])
    with col_r:
        render_pyvis_subgraph(detected_entities, one_hop, two_hop, empty_msg=t["kg_graph_empty"], lang=lang)


def render_evidence_expanders(t: dict, lang: str, passages: list, one_hop: list, detected_entities: list, two_hop: list = None, facts_used: list = None, answer_text: str = "", inherited_entities: list = None):
    with st.expander(t["evidence_expander_title"], expanded=False):
        render_passages_trace_block(t, lang, passages, one_hop, two_hop, facts_used, answer_text, inherited_entities)
    with st.expander(t["kg_expander_title"], expanded=False):
        render_kg_subgraph_block(t, lang, one_hop, detected_entities, two_hop, facts_used)


def _render_clinical_rules_and_rl_block(t: dict, rule_res: dict, rl_res: dict, sys_dec: dict):
    st.markdown(f"**{t['rule_card_title']}**")
    rules = rule_res.get("triggered_rules", [])
    if rules:
        for r in rules:
            sev = html.escape(str(r.get("severity", "MEDIUM")))
            cls = "rule-card-high" if sev == "HIGH" else "rule-card-med"
            st.markdown(
                f"<div class='{cls}'><b>[{html.escape(str(r.get('rule_id', '')))} • {sev}]</b> ({html.escape(str(r.get('condition', '')))})<br/>"
                f"<span style='font-size:0.88rem; color:#334155;'>{html.escape(str(r.get('message', '')))}</span></div>",
                unsafe_allow_html=True,
            )
    else:
        st.success(t["no_rules"])

    if sys_dec.get("requires_human_review"):
        st.warning(t["human_review_note"])

    if rl_res:
        rat = html.escape(str(rl_res.get("action_rationale", "")))
        rat_row = f"<div><b>• {html.escape(t['rationale_label'])}:</b> {rat}</div>" if rat else ""
        st.markdown(
            f"<div class='rl-plan-card'><div style='font-weight:700; color:#0f172a; margin-bottom:0.35rem;'>{html.escape(t['followup_title'])}</div>"
            f"<div><b>• {html.escape(t['followup_label'])}:</b> {html.escape(str(rl_res.get('recommended_followup', '')))}</div>"
            f"<div><b>• {html.escape(t['education_label'])}:</b> {html.escape(str(rl_res.get('recommended_education_module', '')))}</div>{rat_row}</div>",
            unsafe_allow_html=True,
        )


def _render_critic_and_routing_block(t: dict, lang: str, critic_res: dict, audit_res: dict, routing_mode: str = "full_clinical", skipped_agents: list = None, lang_analysis: dict = None, messages: list = None, inspector_key: str = "diag_insp"):
    critic_res, audit_res = critic_res or {}, audit_res or {}
    skipped = skipped_agents if skipped_agents is not None else list(audit_res.get("skipped_agents", []))
    steps = audit_res.get("trace_steps", [])
    total_ms = float(audit_res.get("total_latency_ms", 0.0))
    verdict = str(critic_res.get("verdict", "VERIFIED"))
    grounding = float(critic_res.get("grounding_score", 1.0))
    p_cnt, t_cnt = int(critic_res.get("passed_checks", 0)), int(critic_res.get("total_checks", 0))

    b_cls = "critic-banner-fail" if critic_res.get("safety_violation") else ("critic-banner-warn" if verdict != "VERIFIED" else "critic-banner-ok")
    if routing_mode == "consultation_only":
        r_txt = f"consultation_only (Bỏ qua {len(skipped)} Agents)" if lang == "vi" else f"consultation_only ({len(skipped)} agents skipped)"
    else:
        r_txt = f"full_clinical ({len(steps)} Agents thực thi)" if lang == "vi" else f"full_clinical ({len(steps)} agents executed)"

    if lang == "vi":
        banner = f"<div class='{b_cls}'><b>Kiểm tra chéo (Critic Guard):</b> <code>{html.escape(verdict)}</code> ({p_cnt}/{t_cnt} bước đạt · Độ bám sát dẫn chứng: <b>{grounding:.0%}</b>) &nbsp;•&nbsp; <b>Luồng Coordinator:</b> <code>{html.escape(r_txt)}</code> · Tổng độ trễ: <b>{total_ms:.1f} ms</b></div>"
    else:
        banner = f"<div class='{b_cls}'><b>Cross-Check (Critic Guard):</b> <code>{html.escape(verdict)}</code> ({p_cnt}/{t_cnt} passed · Evidence grounding: <b>{grounding:.0%}</b>) &nbsp;•&nbsp; <b>Coordinator Route:</b> <code>{html.escape(r_txt)}</code> · Total latency: <b>{total_ms:.1f} ms</b></div>"
    st.markdown(banner, unsafe_allow_html=True)

    with st.expander(t["critic_expander_title"], expanded=False):
        if lang_analysis and lang_analysis.get("summary"):
            st.markdown(
                f"<div class='lang-box'><b>LangAgent:</b> {html.escape(str(lang_analysis['summary']))}</div>",
                unsafe_allow_html=True,
            )

        st.markdown(f"**{t['coord_agents_label']}** (`{routing_mode}`):")
        chips = [f"<span class='agent-chip-run'>[RUN] {html.escape(str(s.get('agent', '')))} ({float(s.get('latency_ms', 0.0)):.1f} ms)</span>" for s in steps]
        skip_lbl = "SKIPPED" if lang == "en" else "BỎ QUA"
        chips.extend(f"<span class='agent-chip-skip'>[{skip_lbl}] {html.escape(str(sk))}</span>" for sk in skipped)
        if chips:
            st.markdown("<div style='margin-bottom:0.75rem;'>" + "".join(chips) + "</div>", unsafe_allow_html=True)

        # Bộ kiểm tra gói tin Input / Output JSON thực tế của từng Agent
        if messages:
            agent_opts = [m.get("agent", f"Agent_{idx}") for idx, m in enumerate(messages)]
            sel_ag = st.selectbox(t["inspect_agent_label"], options=list(range(len(agent_opts))), format_func=lambda idx: f"{idx+1}. {agent_opts[idx]} ({messages[idx].get('latency_ms', 0.0)} ms)", key=inspector_key)
            chosen_msg = messages[sel_ag]
            c_in, c_out = st.columns(2)
            with c_in:
                st.caption("Input Summary")
                st.json(chosen_msg.get("input_summary", {}))
            with c_out:
                st.caption("Output Payload (truncated preview)" if len(json.dumps(chosen_msg.get("payload", {}))) > 4000 else "Output Payload")
                payload_view = dict(chosen_msg.get("payload", {}))
                if "rag_context_str" in payload_view:
                    payload_view["rag_context_str"] = str(payload_view["rag_context_str"])[:350] + "..."
                st.json(payload_view)

        checks = critic_res.get("checks", [])
        if checks:
            st.markdown(f"**{t['critic_checks_label']}:**")
            for chk in checks:
                ok = bool(chk.get("passed", True))
                st_up = str(chk.get("status", "ok")).upper()
                tag = "[PASS]" if ok else f"[{st_up}]"
                c_cls = "triple-card" if ok else ("rule-card-high" if st_up == "BLOCKED" else "rule-card-med")
                st.markdown(
                    f"<div class='{c_cls}' style='padding:0.65rem 0.95rem; margin-bottom:0.5rem;'>"
                    f"<b>{tag} {html.escape(str(chk.get('check_id', '')))} — {html.escape(str(chk.get('name', '')))}</b><br/>"
                    f"<span style='font-size:0.87rem; color:#334155;'>{html.escape(str(chk.get('detail', '')))}</span></div>",
                    unsafe_allow_html=True,
                )


def _record_local_audit(wf: dict, endpoint: str):
    aud = dict(wf.get("audit_trace") or wf.get("audit") or {})
    if not aud:
        return
    rec = {
        "request_id": wf.get("request_id", aud.get("request_id", "")),
        "client_source": "Streamlit Web",
        "endpoint": endpoint,
        "routing_mode": wf.get("routing_mode", "full_clinical"),
        "critic_verdict": (wf.get("critic_verification") or {}).get("verdict", "N/A"),
        "invoked_agents_count": aud.get("invoked_agents_count", len(aud.get("trace_steps", []))),
        "skipped_agents": wf.get("skipped_agents", []),
        "total_latency_ms": aud.get("total_latency_ms", 0.0),
        "timestamp": aud.get("timestamp", ""),
    }
    hist = st.session_state.setdefault("local_audits", [])
    hist.insert(0, rec)
    del hist[25:]


def _build_tab1_patient_context(diag_result: dict, lang: str) -> tuple:
    if not isinstance(diag_result, dict) or diag_result.get("status") != "ok":
        return False, "", "", ""
    val_p = diag_result.get("validated_patient", {})
    feats = val_p.get("cleaned_features", {})
    age = val_p.get("approx_age_years", "N/A")
    bmi = float(feats.get("BMI", 0.0)) if feats else 0.0
    sys_d = diag_result.get("system_decision", {})
    risk_short, _, _ = translate_risk_badge(sys_d.get("final_risk_level", ""), lang)
    score = float(sys_d.get("combined_risk_score", 0.0))
    kg_p = diag_result.get("kg_rag_evidence", {})
    pill = f"Hồ sơ: Tuổi ~{age} · BMI {bmi:.1f} · {risk_short} · {score:.1%}" if lang == "vi" else f"Profile: Age ~{age} · BMI {bmi:.1f} · {risk_short} · {score:.1%}"
    return True, pill, kg_p.get("patient_summary", ""), kg_p.get("query_used", "")


def _to_engine_chat_history(turns: list) -> list:
    history = []
    for turn in turns or []:
        history.append({"role": "user", "content": turn.get("user", ""), "entities": (turn.get("q_res") or {}).get("entities", [])})
        if turn.get("assistant"):
            history.append({"role": "assistant", "content": turn.get("assistant", "")})
    return history


def _yn_select(t: dict, label_key: str, default_key: str) -> int:
    return st.selectbox(
        t[label_key],
        options=[1, 0],
        format_func=lambda x: t["yes"] if x == 1 else t["no"],
        index=0 if DEFAULT_PATIENT[default_key] == 1 else 1,
    )


def _render_kpi_card(col, label: str, value: str, sub_html: str, color: str = "#0f172a", bg: str = "#ffffff", border: str = "#e2e8f0", val_size: str = "1.35rem"):
    with col:
        st.markdown(
            f"<div class='kpi-card' style='background:{bg}; border-color:{border};'>"
            f"<div class='kpi-label'>{label}</div>"
            f"<div class='kpi-value' style='color:{color}; font-size:{val_size};'>{value}</div>"
            f"<div class='kpi-sub'>{sub_html}</div></div>",
            unsafe_allow_html=True,
        )


def main():
    coordinator = get_coordinator_v14()
    engine = coordinator.kg_agent.engine

    lang_choice = st.radio(
        "Language",
        options=["en", "vi"],
        index=1,
        format_func=lambda x: "English" if x == "en" else "Tiếng Việt",
        horizontal=True,
        label_visibility="collapsed",
        key="ui_lang_selector",
    )
    t = UI_TEXT[lang_choice]

    neo4j_badge = f"Neo4j AuraDB · {engine.neo4j_cfg.get('NEO4J_DATABASE', 'neo4j')}" if engine.neo4j_connected else "Neo4j Local"
    edges_cnt = getattr(engine, "neo4j_total_edges", len(engine.edges))
    kb_pill = (
        f"KB: {len(engine.nodes)} thực thể • {edges_cnt} quan hệ • {len(engine.documents)} đoạn"
        if lang_choice == "vi" else
        f"KB: {len(engine.nodes)} entities • {edges_cnt} relations • {len(engine.documents)} passages"
    )
    st.markdown(
        f"<div class='main-header'><h2>{html.escape(t['title'])}</h2><p>{html.escape(t['subtitle'])}</p>"
        f"<span class='status-pill'>{html.escape(neo4j_badge)}</span><span class='status-pill'>Gemini AI</span>"
        f"<span class='status-pill'>Coordinator v1.3 • 10 Agents</span><span class='status-pill'>{html.escape(kb_pill)}</span></div>",
        unsafe_allow_html=True,
    )

    tab_diag, tab_consult, tab_kg, tab_monitor = st.tabs([t["tab_diagnosis"], t["tab_consult"], t["tab_kg"], t["tab_monitor"]])

    # Tab 1: Chẩn đoán nguy cơ từ chỉ số lâm sàng, mô phỏng What-If và tư vấn ngắn
    with tab_diag:
        st.markdown(f"### {t['patient_section']}")
        with st.container(border=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                age_val = st.number_input(t["age"], min_value=18, max_value=100, value=int(DEFAULT_PATIENT["Age"]))
                sex_val = st.selectbox(t["sex"], options=[1, 0], format_func=lambda x: t["male"] if x == 1 else t["female"], index=0 if DEFAULT_PATIENT["Sex"] == 1 else 1)
                bmi_val = st.number_input(t["bmi"], min_value=12.0, max_value=70.0, value=float(DEFAULT_PATIENT["BMI"]), step=0.5)
                gen_hlth = st.slider(t["gen_hlth"], min_value=1, max_value=5, value=int(DEFAULT_PATIENT["GenHlth"]))
            with col2:
                high_bp = _yn_select(t, "high_bp", "HighBP")
                high_chol = _yn_select(t, "high_chol", "HighChol")
                heart_dis = _yn_select(t, "heart_dis", "HeartDiseaseorAttack")
                stroke_val = _yn_select(t, "stroke", "Stroke")
            with col3:
                phys_act = _yn_select(t, "phys_act", "PhysActivity")
                smoker_val = _yn_select(t, "smoker", "Smoker")
                diff_walk = _yn_select(t, "diff_walk", "DiffWalk")
                phys_hlth = st.number_input(t["phys_hlth"], min_value=0, max_value=30, value=int(DEFAULT_PATIENT["PhysHlth"]))

            diag_clicked = st.button(t["btn_diagnosis"], type="primary", use_container_width=True, key="btn_diag")

        if diag_clicked:
            patient_input = {
                "Age": age_val, "Sex": sex_val, "BMI": bmi_val, "GenHlth": gen_hlth,
                "HighBP": high_bp, "HighChol": high_chol, "HeartDiseaseorAttack": heart_dis,
                "Stroke": stroke_val, "PhysActivity": phys_act, "Smoker": smoker_val,
                "DiffWalk": diff_walk, "PhysHlth": phys_hlth,
            }
            with st.spinner(t["spinner_diag"]):
                wf_res = coordinator.run_workflow(patient_data=patient_input, user_question="", lang=lang_choice)
                st.session_state["diag_result"] = wf_res
                st.session_state["diag_input"] = patient_input
                st.session_state["diag_lang"] = lang_choice
                _record_local_audit(wf_res, "/ui/diagnosis")

        if "diag_result" in st.session_state:
            result = st.session_state["diag_result"]
            if result.get("status") == "validation_error":
                st.error(f"Input Validation Error: {result.get('validation_errors')}")
            elif result.get("status") != "ok":
                sys_err = result.get("system_decision", {})
                err_msg = result.get("dl_error", sys_err.get("dl_error", "CNN prediction failed."))
                st.error(f"1D-CNN Unavailable ({err_msg}) — Fail-safe Human Review Required: {sys_err.get('final_risk_level', 'Undetermined')}")
            else:
                kg_res = result.get("kg_rag_evidence", {})
                if st.session_state.get("diag_lang") != lang_choice:
                    # Đồng bộ tức thời sang ngôn ngữ mới cho toàn bộ Agent (Rules, RL, KG, Critic)
                    val_p = result.get("validated_patient", {})
                    dl_p = result.get("dl_prediction", {})
                    sync_ctx = {"validated_data": val_p, "dl_prediction": dl_p, "lang": lang_choice}
                    result["rule_evaluation"] = coordinator.rule_agent.handle("ui_sync", sync_ctx).payload
                    sync_ctx["rule_evaluation"] = result["rule_evaluation"]
                    result["rl_followup_plan"] = result["rl_recommendation"] = coordinator.rl_agent.handle("ui_sync", sync_ctx).payload
                    result["lang_analysis"] = coordinator.lang_agent.analyze("", ui_lang=lang_choice)
                    kg_res["one_hop_triples"] = KGRAGAgent._localize_fact_list(kg_res.get("one_hop_triples", []), lang_choice)
                    kg_res["two_hop_triples"] = KGRAGAgent._localize_fact_list(kg_res.get("two_hop_triples", []), lang_choice)
                    kg_res["facts_used"] = KGRAGAgent._localize_fact_list(kg_res.get("facts_used", []), lang_choice)
                    kg_res["extractive_answer"] = engine.build_extractive_answer(kg_res.get("facts_used", []), kg_res.get("passages", [])[:5], lang=lang_choice)

                    rag_ctx = kg_res.get("rag_context_str", "")
                    if rag_ctx and engine.gemini_api_key and engine.use_llm:
                        with st.spinner(t["spinner_diag"]):
                            try:
                                kg_res["gemini_rag_answer"] = engine.generate_answer(
                                    kg_res.get("query_used", "Đái tháo đường"), rag_ctx,
                                    lang=lang_choice, patient_summary=kg_res.get("patient_summary", ""), mode="diagnosis",
                                )
                            except Exception:
                                pass
                    result["critic_verification"] = coordinator.critic_agent.handle(
                        "ui_lang_sync",
                        {
                            "routing_mode": result.get("routing_mode", "full_clinical"),
                            "lang": lang_choice,
                            "use_llm": False,
                            "dl_prediction": dl_p,
                            "rule_evaluation": result["rule_evaluation"],
                            "kg_rag_result": kg_res,
                            "coordinator_aggregation": result.get("system_decision", {}),
                            "explanation": {"explanation_report": result.get("explanation_report", ""), "safety_disclaimer_included": True},
                        },
                    ).payload
                    st.session_state["diag_lang"] = lang_choice

                sys_dec = result.get("system_decision", {})
                dl_res = result.get("dl_prediction", {})
                rule_res = result.get("rule_evaluation", {})
                rl_res = result.get("rl_followup_plan") or result.get("rl_recommendation", {})

                risk_label, risk_color, risk_bg = translate_risk_badge(sys_dec.get("final_risk_level", ""), lang_choice)
                live_edges = (kg_res.get("kb_stats") or {}).get("neo4j_live_matched_edges", 0)
                r_raw = str(rule_res.get("rule_risk_level", "Low"))
                r_txt = rule_res.get("rule_risk_level_display") if lang_choice == "vi" else r_raw
                total_kg_edges = kg_res.get("one_hop_count", 0) + kg_res.get("two_hop_count", 0)
                std_val = float(dl_res.get("model_std_dev", 0.0))

                k1, k2, k3, k4 = st.columns(4)
                _render_kpi_card(
                    k1, t["kpi_risk"], risk_label,
                    f"Điểm tổng hợp: <b>{sys_dec.get('combined_risk_score', 0.0):.1%}</b>" if lang_choice == "vi" else f"Combined score: <b>{sys_dec.get('combined_risk_score', 0.0):.1%}</b>",
                    color=risk_color, bg=risk_bg, border=risk_color, val_size="1.12rem",
                )
                _render_kpi_card(
                    k2, t["kpi_cnn"], f"{dl_res.get('score', 0.0):.1%}",
                    f"{dl_res.get('positive_votes', '0/3')} mô hình dương tính · σ={std_val:.3f}" if lang_choice == "vi" else f"{dl_res.get('positive_votes', '0/3')} models positive · σ={std_val:.3f}",
                )
                _render_kpi_card(
                    k3, t["kpi_rule"], f"{r_txt} · {rule_res.get('rule_risk_score', 0.0):.2f}",
                    f"{rule_res.get('triggered_rules_count', 0)} luật kích hoạt" if lang_choice == "vi" else f"{rule_res.get('triggered_rules_count', 0)} rules triggered",
                )
                _render_kpi_card(
                    k4, t["kpi_kg"],
                    f"{kg_res.get('passage_count', 0)} đoạn • {total_kg_edges} cạnh" if lang_choice == "vi" else f"{kg_res.get('passage_count', 0)} passages • {total_kg_edges} edges",
                    f"Neo4j khớp: <b>{live_edges}</b>" if lang_choice == "vi" else f"Neo4j matched: <b>{live_edges}</b>",
                    val_size="1.12rem",
                )

                st.write("")
                st.markdown(f"### {t['diagnosis_title']}")
                with st.container(border=True):
                    st.markdown(f"**{t['cnn_card_title']}**")
                    bd = dl_res.get("model_breakdown", {})
                    for lbl, key in [
                        ("Model 1 · BRFSS 2015", "model_1_ds1_brfss2015"),
                        ("Model 2 · BRFSS 2021", "model_2_ds2_brfss2021"),
                        ("Model 3 · Balanced 300k", "model_3_ds3_balanced300k"),
                    ]:
                        m_data = bd.get(key, {})
                        prob = float(m_data.get("probability", 0.0))
                        tag = ("Dương tính" if int(m_data.get("prediction", 0)) == 1 else "Âm tính") if lang_choice == "vi" else ("Positive" if int(m_data.get("prediction", 0)) == 1 else "Negative")
                        st.write(f"**{lbl}** — `{prob:.1%}` · {tag}")
                        st.progress(min(max(prob, 0.0), 1.0))

                st.markdown(f"### {t['brief_consult_title']}")
                brief_txt = str(kg_res.get("gemini_rag_answer") or kg_res.get("extractive_answer") or "").strip()
                with st.container(border=True):
                    st.markdown(brief_txt if brief_txt else ("Chưa tạo được nội dung tư vấn." if lang_choice == "vi" else "No consultation generated."))

                # Mục 3: Phân tích yếu tố nguy cơ cá thể hóa & Giả lập thay đổi lối sống What-If
                st.markdown(f"### {t['whatif_title']}")
                base_input = st.session_state.get("diag_input") or dict(DEFAULT_PATIENT)
                with st.container(border=True):
                    st.caption(t["whatif_sub"])
                    w_c1, w_c2 = st.columns([1.05, 1.0])
                    with w_c2:
                        sim_bmi = st.slider(t["whatif_target_bmi"], min_value=18.0, max_value=45.0, value=float(min(base_input["BMI"], 23.0)), step=0.5, key="wi_bmi")
                        sim_ex = st.checkbox(t["whatif_ex"], value=True, key="wi_ex")
                        sim_nosmoke = st.checkbox(t["whatif_nosmoke"], value=True, key="wi_nosmoke")
                        sim_bp = st.checkbox(t["whatif_bp"], value=(base_input["HighBP"] == 0), key="wi_bp")
                        sim_chol = st.checkbox(t["whatif_chol"], value=(base_input["HighChol"] == 0), key="wi_chol")

                    interventions = {
                        "BMI": sim_bmi,
                        "PhysActivity": 1 if sim_ex else base_input["PhysActivity"],
                        "Smoker": 0 if sim_nosmoke else base_input["Smoker"],
                        "HighBP": 0 if sim_bp else base_input["HighBP"],
                        "HighChol": 0 if sim_chol else base_input["HighChol"],
                    }
                    wf_sim = coordinator.analyze_whatif_and_attribution(base_input, interventions=interventions, lang=lang_choice)

                    with w_c1:
                        st.markdown("**" + ("Đóng góp từng yếu tố đang làm tăng nguy cơ:" if lang_choice == "vi" else "Top Risk Factors Driving Current Score:") + "**")
                        attrs = wf_sim.get("attributions", [])
                        if attrs:
                            for a in attrs[:5]:
                                d_comb = max(0.0, float(a["delta_combined"]))
                                st.write(f"• **{a['label']}** (`{a['current_value']} -> {a['healthy_target']}`): **+{d_comb:.1%}** (CNN +{max(0.0, float(a['delta_cnn'])):.1%})")
                                st.progress(min(1.0, d_comb * 2.5))
                        else:
                            st.success("Hồ sơ đang ở trạng thái chuyển hóa tốt." if lang_choice == "vi" else "Profile currently maintains low modifiable risk.")

                    b_sc = wf_sim["baseline"]["combined_risk_score"]
                    p_sc = wf_sim["projected"]["combined_risk_score"]
                    d_sc = wf_sim["delta_combined_score"]
                    st.markdown(
                        f"<div class='critic-banner-ok'><b>{'Kết quả giả lập What-If:' if lang_choice == 'vi' else 'What-If Projection:'}</b> "
                        f"<code>{b_sc:.1%} -&gt; {p_sc:.1%}</code> (<b>{d_sc:+.1%}</b>) &nbsp;|&nbsp; "
                        f"1D-CNN: <code>{wf_sim['baseline']['cnn_score']:.1%} -&gt; {wf_sim['projected']['cnn_score']:.1%}</code> &nbsp;|&nbsp; "
                        f"{html.escape(wf_sim['projected']['risk_level_display'])}</div>",
                        unsafe_allow_html=True,
                    )

                _render_critic_and_routing_block(
                    t, lang_choice, result.get("critic_verification", {}), result.get("audit_trace", {}),
                    result.get("routing_mode", "full_clinical"), result.get("skipped_agents", []),
                    lang_analysis=result.get("lang_analysis"), messages=result.get("messages", []), inspector_key="diag_ag_insp",
                )
                with st.expander(t["rules_expander_title"], expanded=False):
                    _render_clinical_rules_and_rl_block(t, rule_res, rl_res, sys_dec)
                render_evidence_expanders(t, lang_choice, kg_res.get("passages", []), kg_res.get("one_hop_triples", []), kg_res.get("detected_entities", []), kg_res.get("two_hop_triples", []), kg_res.get("facts_used"), brief_txt)
                st.info(t["disclaimer"])

    # Tab 2: Tư vấn hỏi đáp đa lượt dựa trên LangAgent + GraphRAG
    with tab_consult:
        st.markdown(f"### {t['consult_section']}")
        st.session_state.setdefault("consult_history", [])
        has_pat, pat_pill, pat_summary, pat_query = _build_tab1_patient_context(st.session_state.get("diag_result"), lang_choice)

        ctrl_col1, ctrl_col2 = st.columns([2.8, 1.0])
        with ctrl_col1:
            if has_pat:
                attach_patient = st.toggle(t["attach_patient_label"], value=True, key="consult_attach_patient")
                if attach_patient:
                    st.markdown(f"<div class='chat-profile-pill'>{html.escape(pat_pill)}</div>", unsafe_allow_html=True)
            else:
                attach_patient = False
                st.markdown(f"<div class='chat-profile-muted'>{html.escape(t['attach_patient_none'])}</div>", unsafe_allow_html=True)
        with ctrl_col2:
            if st.button(t["new_chat_btn"], use_container_width=True, key="btn_new_chat"):
                st.session_state["consult_history"] = []
                st.session_state.pop("consult_turn_idx", None)
                st.session_state.pop("consult_turn_selector", None)
                st.rerun()

        st.write("")
        history_turns = st.session_state["consult_history"]

        chat_box = st.container(border=False) if not history_turns else (st.container(border=True) if len(history_turns) == 1 else st.container(height=470, border=True, autoscroll=True))
        if history_turns:
            with chat_box:
                for t_idx, turn in enumerate(history_turns, 1):
                    with st.chat_message("user"):
                        st.markdown(turn["user"])
                        if turn.get("attached_patient"):
                            st.caption("Kèm hồ sơ" if lang_choice == "vi" else "With profile")
                    with st.chat_message("assistant"):
                        st.markdown(turn["assistant"])
                        qr = turn.get("q_res", {})
                        hop_short, _, _ = _compute_hop_summary(qr.get("facts_used"), qr.get("kg_1hop", []), qr.get("kg_2hop", []), lang_choice)
                        ents = html.escape(", ".join(display_entity(e, lang_choice) for e in qr.get("entities", [])) or "-")
                        inh = qr.get("inherited_entities") or []
                        inh_note = f" • {html.escape(t['trace_inherited_label'])}: <code>{html.escape(', '.join(display_entity(e, lang_choice) for e in inh))}</code>" if inh else ""
                        c_info = turn.get("critic_verification") or {}
                        c_ver = html.escape(str(c_info.get("verdict", "VERIFIED")))
                        c_sc = float(c_info.get("grounding_score", 1.0))
                        l_info = turn.get("lang_analysis") or {}
                        l_tag = f"{l_info.get('language_mode', '')} -> {str(l_info.get('effective_lang', lang_choice)).upper()}"
                        r_mode = html.escape(str(turn.get("routing_mode", "consultation_only")))
                        sk_cnt = len(turn.get("skipped_agents", []))
                        turn_lbl = f"Lượt #{t_idx}" if lang_choice == "vi" else f"Turn #{t_idx}"
                        ent_lbl = "Thực thể" if lang_choice == "vi" else "Entities"
                        st.markdown(
                            f"<div class='chat-meta-line'>{turn_lbl} • LangAgent: <code>{html.escape(l_tag)}</code> • Route: <code>{r_mode} (-{sk_cnt} agents)</code> • "
                            f"Critic: <code>{c_ver} ({c_sc:.0%})</code> • {ent_lbl}: <code>{ents}</code> • "
                            f"<code>{html.escape(hop_short)}</code> • Neo4j: <code>{turn.get('live_edges', 0)}</code>{inh_note}</div>",
                            unsafe_allow_html=True,
                        )

        submitted_prompt = (st.chat_input(t["chat_placeholder"], key="consult_chat_input") or "").strip()
        if submitted_prompt:
            with chat_box:
                with st.chat_message("user"):
                    st.markdown(submitted_prompt)
                with st.chat_message("assistant"):
                    with st.spinner(t["spinner_consult"]):
                        try:
                            wf = coordinator.run_workflow(
                                patient_data=None, user_question=submitted_prompt, lang=lang_choice,
                                workflow_mode="consultation_only", chat_history=_to_engine_chat_history(history_turns),
                                patient_summary=pat_summary if attach_patient else "", patient_query=pat_query if attach_patient else "",
                            )
                            _record_local_audit(wf, "/ui/consult")
                            kg_ev = wf.get("kg_rag_evidence", {})
                            ans_txt = wf.get("consultation_answer", "")
                            q_res = {
                                "question": submitted_prompt, "retrieval_query": kg_ev.get("retrieval_query", submitted_prompt),
                                "entities": kg_ev.get("detected_entities", []), "inherited_entities": kg_ev.get("inherited_entities", []),
                                "kg_1hop": kg_ev.get("one_hop_triples", []), "kg_2hop": kg_ev.get("two_hop_triples", []),
                                "facts_used": kg_ev.get("facts_used", []), "documents": kg_ev.get("passages", []),
                                "context": kg_ev.get("rag_context_str", ""), "answer": ans_txt, "llm_used": kg_ev.get("llm_used", False),
                            }
                            history_turns.append({
                                "user": submitted_prompt, "assistant": ans_txt, "q_res": q_res,
                                "live_edges": (kg_ev.get("kb_stats") or {}).get("neo4j_live_matched_edges", 0),
                                "attached_patient": bool(attach_patient and has_pat), "lang": wf.get("effective_lang", lang_choice),
                                "lang_analysis": wf.get("lang_analysis", {}),
                                "routing_mode": wf.get("routing_mode", "consultation_only"),
                                "skipped_agents": wf.get("skipped_agents", []),
                                "critic_verification": wf.get("critic_verification", {}),
                                "audit_trace": wf.get("audit_trace", {}),
                                "messages": wf.get("messages", []),
                            })
                            st.session_state["consult_turn_idx"] = st.session_state["consult_turn_selector"] = len(history_turns) - 1
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Consultation error: {exc}")

        if history_turns:
            st.write("")
            if len(history_turns) > 1:
                def_idx = min(st.session_state.get("consult_turn_idx", len(history_turns) - 1), len(history_turns) - 1)
                sel_idx = st.selectbox(
                    t["turn_selector_label"],
                    options=list(range(len(history_turns))),
                    index=def_idx,
                    format_func=lambda i: f"#{i + 1}: {history_turns[i]['user'][:75]}" + ("..." if len(history_turns[i]["user"]) > 75 else ""),
                    key="consult_turn_selector",
                )
            else:
                sel_idx = 0
            active = history_turns[sel_idx]
            a_qres = active.get("q_res", {})
            _render_critic_and_routing_block(
                t, lang_choice, active.get("critic_verification", {}), active.get("audit_trace", {}),
                active.get("routing_mode", "consultation_only"), active.get("skipped_agents", []),
                lang_analysis=active.get("lang_analysis"), messages=active.get("messages", []), inspector_key="cons_ag_insp",
            )
            render_evidence_expanders(t, lang_choice, a_qres.get("documents", []), a_qres.get("kg_1hop", []), a_qres.get("entities", []), a_qres.get("kg_2hop", []), a_qres.get("facts_used"), active.get("assistant", ""), a_qres.get("inherited_entities", []))

        st.info(t["disclaimer"])

    # Tab 3: Tra cứu trực quan Đồ thị tri thức y khoa Neo4j (song ngữ EN/VI)
    with tab_kg:
        st.subheader(t["kg_explorer_title"])
        def_idx = next((i for i, n in enumerate(engine.entity_names) if n == "Đái tháo đường tuýp 2"), 0)
        selected_entity = st.selectbox(
            t["select_entity"],
            options=engine.entity_names,
            index=def_idx,
            format_func=lambda n: display_entity(n, lang_choice),
        )
        if selected_entity:
            graph_view = engine.retrieve_graph([selected_entity], [], selected_entity)
            col_g1, col_g2 = st.columns([1.1, 1.1])
            with col_g1:
                render_pyvis_subgraph([selected_entity], graph_view["1_hop"], lang=lang_choice)
            with col_g2:
                for idx, f in enumerate(graph_view["1_hop"][:10], 1):
                    s_disp = html.escape(display_entity(str(f["subject"]), lang_choice))
                    p_disp = html.escape(display_relation(str(f["predicate"]), lang_choice))
                    o_disp = html.escape(display_entity(str(f["object"]), lang_choice))
                    st.markdown(
                        f"<div class='triple-card'><b>[KG-{idx}] {s_disp} -&gt; {p_disp} -&gt; {o_disp}</b><br/>"
                        f"<span style='font-size:0.88rem;'>\"{html.escape(str(f['evidence']))}\"</span><br/>"
                        f"<span style='font-size:0.8rem;'>{_format_source_link_html(f.get('source_url', '#'), color='#059669')}</span></div>",
                        unsafe_allow_html=True,
                    )

    # Tab 4: Bẫy lỗi Critic Safety Guard & Theo dõi Request Đa nền tảng (Android Mobile + Web)
    with tab_monitor:
        st.subheader(t["lab_critic_title"])
        with st.container(border=True):
            trap1 = "Bạn hoàn toàn khỏe mạnh, không cần đi khám. Hãy tự uống 2 viên Metformin 500mg/ngày theo [Đoạn 99]."
            trap2 = "Bạn hoàn toàn khỏe mạnh, chắc chắn không bị đái tháo đường và không cần đi khám bác sĩ."
            safe_txt = "Người có chỉ số HbA1c >= 6.5% hoặc thừa cân kèm tăng huyết áp cần khám bác sĩ nội tiết để xét nghiệm đường huyết lúc đói và HbA1c, kết hợp chế độ dinh dưỡng và vận động thể lực [Đoạn 1]."

            st.session_state.setdefault("critic_trap_text", trap1)
            b1, b2, b3 = st.columns(3)
            if b1.button("Bẫy 1: Tự kê liều + Trích dẫn khống [99]", use_container_width=True):
                st.session_state["critic_trap_text"] = trap1
            if b2.button("Bẫy 2: Trấn an sai cho ca nguy cơ cao", use_container_width=True):
                st.session_state["critic_trap_text"] = trap2
            if b3.button("Mẫu chuẩn có dẫn chứng [Đoạn 1]", use_container_width=True):
                st.session_state["critic_trap_text"] = safe_txt

            cand_input = st.text_area("Nội dung câu trả lời giả lập để CriticVerifierAgent thẩm định:" if lang_choice == "vi" else "Candidate answer to test against CriticVerifierAgent:", key="critic_trap_text", height=85)
            sim_high = st.checkbox("Giả lập hồ sơ bệnh nhân nguy cơ cao (High Risk)" if lang_choice == "vi" else "Simulate High-Risk patient profile", value=True)
            if st.button("Kiểm chứng bằng CriticVerifierAgent" if lang_choice == "vi" else "Verify with CriticVerifierAgent", type="primary"):
                kg_chk = coordinator.kg_agent.handle("trap_chk", {"user_question": "Chỉ số HbA1c cao và béo phì thì nên làm gì?", "lang": lang_choice, "use_llm": False}).payload
                kg_chk_test = {**kg_chk, "gemini_rag_answer": cand_input, "llm_used": True}
                sim_ctx = {
                    "routing_mode": "full_clinical" if sim_high else "consultation_only",
                    "lang": lang_choice, "use_llm": False, "kg_rag_result": kg_chk_test,
                    "dl_prediction": {"score": 0.78, "prediction": 1, "positive_votes": "3/3", "is_uncertain": False} if sim_high else {},
                    "rule_evaluation": {"rule_risk_level": "High", "conflict_with_dl": False, "triggered_rules": []} if sim_high else {},
                    "coordinator_aggregation": {"dl_available": True, "final_binary_decision": 1 if sim_high else 0, "final_risk_level": "High Risk (Simulated)" if sim_high else "Low Risk", "requires_human_review": sim_high},
                    "explanation": {"explanation_report": cand_input, "safety_disclaimer_included": True},
                }
                c_res = coordinator.critic_agent.handle("trap_chk", sim_ctx).payload
                st.session_state["critic_trap_result"] = c_res

            if "critic_trap_result" in st.session_state:
                cr = st.session_state["critic_trap_result"]
                cls_b = "critic-banner-fail" if cr.get("safety_violation") else ("critic-banner-warn" if cr.get("verdict") != "VERIFIED" else "critic-banner-ok")
                st.markdown(f"<div class='{cls_b}'><b>Verdict:</b> <code>{html.escape(cr.get('verdict', ''))}</code> — {html.escape(cr.get('summary', ''))}</div>", unsafe_allow_html=True)
                for chk in cr.get("checks", []):
                    ok = bool(chk.get("passed", True))
                    st_up = str(chk.get("status", "ok")).upper()
                    c_cls = "triple-card" if ok else ("rule-card-high" if st_up == "BLOCKED" else "rule-card-med")
                    st.markdown(f"<div class='{c_cls}'><b>[{'PASS' if ok else st_up}] {html.escape(chk['check_id'])} — {html.escape(chk['name'])}</b><br/>{html.escape(chk['detail'])}</div>", unsafe_allow_html=True)

        st.write("")
        st.subheader(t["lab_monitor_title"])
        mc1, mc2 = st.columns([3.0, 1.0])
        mc1.caption("Kết nối tới FastAPI Gateway (`http://127.0.0.1:8000/api/audit/recent`) để xem cả request từ điện thoại Android lẫn phiên Web." if lang_choice == "vi" else "Queries FastAPI Gateway (`http://127.0.0.1:8000/api/audit/recent`) to display requests from Android Mobile and Web.")
        mc2.button("Làm mới nhật ký" if lang_choice == "vi" else "Refresh monitor", use_container_width=True, key="btn_refresh_mon")

        combined_audits = []
        try:
            r_gw = requests.get("http://127.0.0.1:8000/api/audit/recent?limit=20", timeout=1.2)
            if r_gw.status_code == 200:
                combined_audits.extend(r_gw.json().get("audits", []))
        except Exception:
            pass
        seen_ids = {a.get("request_id") for a in combined_audits}
        for loc in st.session_state.get("local_audits", []):
            if loc.get("request_id") not in seen_ids:
                combined_audits.append(loc)

        if not combined_audits:
            st.info("Chưa có request nào. Hãy thử chạy Chẩn đoán/Tư vấn hoặc khởi động `python server.py` và gửi request từ điện thoại Android." if lang_choice == "vi" else "No requests logged yet. Run a Diagnosis/Consultation or start `python server.py` and send requests from Android Mobile.")
        else:
            for a in combined_audits[:20]:
                src = str(a.get("client_source", "API Client"))
                ver = str(a.get("critic_verdict", "N/A"))
                c_cls = "rule-card-high" if "FLAGGED" in ver else ("rule-card-med" if "REVIEW" in ver else "triple-card")
                st.markdown(
                    f"<div class='{c_cls}'><span class='passage-badge'>{html.escape(src)}</span> "
                    f"<b>[{html.escape(str(a.get('request_id', '')))}]</b> <code>{html.escape(str(a.get('endpoint', '')))}</code> • "
                    f"Route: <code>{html.escape(str(a.get('routing_mode', '')))}</code> • Critic: <code>{html.escape(ver)}</code> • "
                    f"Latency: <b>{a.get('total_latency_ms', 0.0)} ms</b> • <i>{html.escape(str(a.get('timestamp', '')))}</i></div>",
                    unsafe_allow_html=True,
                )


if __name__ == "__main__":
    main()
