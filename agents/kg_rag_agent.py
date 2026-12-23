"""Agent truy xuất Đồ thị tri thức Neo4j kết hợp xếp hạng đoạn văn BM25 và tổng hợp câu trả lời."""

from collections import Counter
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional
import unicodedata

import requests

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.bilingual import TEN_QUAN_HE_EN, TEN_QUAN_HE_VI, display_entity, display_relation
from agents.schemas import AgentMessage, BaseAgent

EMBEDDING_MODEL = "BAAI/bge-m3"
NO_EVIDENCE = "No matching evidence found in the knowledge base to answer this query."

EN_VI_MEDICAL_MAP = [
    (r"\btype\s*2\s*diabetes\b|\bdiabetes\s*type\s*2\b", "dai thao duong tuyp 2"),
    (r"\btype\s*1\s*diabetes\b|\bdiabetes\s*type\s*1\b", "dai thao duong tuyp 1"),
    (r"\bgestational\s*diabetes\b", "dai thao duong thai ky"),
    (r"\bdiabetic\s*retinopathy\b|\bretinopathy\b", "benh vong mac dai thao duong"),
    (r"\bkidney\s*failure\b", "ton thuong than suy than"),
    (r"\bkidney\s*disease\b", "benh than dai thao duong ton thuong than"),
    (r"\bdiabetes\b|\bdiabetic\b", "dai thao duong"),
    (r"\bhigh\s*blood\s*pressure\b|\bhypertension\b|\blower\s*their\s*blood\s*pressure\b", "tang huyet ap kiem soat huyet ap"),
    (r"\bobesity\b|\bobese\b|\boverweight\b", "thua can beo phi"),
    (r"\bheart\s*attacks?\b|\bheart\s*disease\b|\bcardiovascular\b", "benh tim mach nhoi mau co tim"),
    (r"\bstroke\b", "dot quy"),
    (r"\bblindness\b|\bvision\s*loss\b", "mu loa"),
    (r"\blower\s*limb\s*amputation\b|\bamputation\b", "cat cut chi duoi"),
    (r"\bfoot\s*ulcers?\b", "loet ban chan"),
    (r"\bfoot\s*care\b", "cham soc ban chan"),
    (r"\bnerve\s*damage\b|\bnerves\b", "ton thuong than kinh"),
    (r"\bimpaired\s*glucose\s*tolerance\b", "roi loan dung nap glucose igt"),
    (r"\bimpaired\s*fasting\s*glycaemia\b|\bimpaired\s*fasting\s*glucose\b", "roi loan duong huyet luc doi ifg"),
    (r"\bhyperglycaemia\b|\braised\s*blood\s*glucose\b|\braised\s*blood\s*sugar\b", "tang duong huyet"),
    (r"\bprenatal\s*screening\b", "tam soat truoc sinh"),
    (r"\beye\s*exams?\b", "kham mat"),
    (r"\bblurred\s*vision\b", "nhin mo"),
    (r"\bfeeling\s*very\s*thirsty\b|\bthirsty\b", "khat nhieu"),
    (r"\burinate\b", "tieu nhieu"),
    (r"\bfeeling\s*tired\b", "met moi"),
    (r"\blosing\s*weight\b", "sut can"),
    (r"\btobacco\b|\bsmoke\b|\bsmoking\b", "hut thuoc la"),
    (r"\bgenetics\b", "tien su gia dinh"),
    (r"\bsglt[-\s]?2\s*inhibitors?\b|\bsglt[-\s]?2\b", "thuoc uc che sglt2 sglt 2"),
    (r"\bblood\s*glucose\b|\bblood\s*sugar\b", "duong huyet"),
    (r"\bdiagnostic\s*tests?\b|\bdiagnosis\b|\bdiagnose\b", "chan doan xet nghiem"),
    (r"\bscreening\b", "tam soat sang loc"),
    (r"\bcomplications?\b", "bien chung"),
    (r"\bsymptoms?\b", "trieu chung"),
    (r"\btreatments?\b|\btherapy\b|\btreated\b|\bmedications?\b|\bmedicines\b", "dieu tri thuoc"),
    (r"\bprevention\b|\bprevent\b|\bpreventable\b", "phong ngua"),
    (r"\bdiet\b|\bnutrition\b", "che do dinh duong"),
    (r"\bexercise\b|\bphysical\s*activity\b|\bphysically\s*active\b", "van dong the luc"),
    (r"\bwhat\s+is\b|\bdefine\b", "la gi"),
]

ENTITY_ALIASES = {
    "Đái tháo đường": ["tieu duong", "benh tieu duong", "dai thao duong"],
    "Đái tháo đường tuýp 2": ["tieu duong tuyp 2", "tieu duong type 2", "dai thao duong type 2"],
    "Đái tháo đường tuýp 1": ["tieu duong tuyp 1", "tieu duong type 1", "dai thao duong type 1"],
    "Đái tháo đường thai kỳ": ["tieu duong thai ky"],
    "Tăng huyết áp": ["cao huyet ap", "huyet ap cao", "tang huyet ap"],
    "Bệnh tim mạch": ["tim mach", "benh mach vanh", "nhoi mau co tim"],
    "Tổn thương thận": ["suy than", "bien chung than", "ton thuong than"],
    "Mù lòa": ["mu loa", "mat thi luc"],
    "Đột quỵ": ["dot quy", "tai bien mach mau nao"],
    "Loét bàn chân": ["loet ban chan", "vet loet chan", "bien chung ban chan"],
    "Cắt cụt chi dưới": ["cat cut chi", "doan chi"],
    "Rối loạn dung nạp glucose (IGT)": ["igt", "roi loan dung nap glucose"],
    "Rối loạn đường huyết lúc đói (IFG)": ["ifg", "roi loan duong huyet luc doi"],
    "Tiền sử đái tháo đường thai kỳ": ["tien su tieu duong thai ky", "tien su dai thao duong thai ky"],
    "HbA1c": ["hba1c", "a1c"],
    "Nghiệm pháp dung nạp glucose": ["ogtt", "dung nap glucose"],
    "Chụp OCT": ["oct"],
    "Khám đáy mắt": ["soi day mat"],
    "Độ lọc cầu thận": ["egfr"],
    "Albumin niệu": ["albumin", "acr"],
    "Tầm soát trước sinh": ["tam soat truoc sinh", "kham thai", "sang loc truoc sinh"],
    "Tầm soát bệnh thận": ["tam soat benh than", "sang loc than"],
    "Sụt cân": ["giam can", "gay sut", "sut can"],
    "Khát nhiều": ["khat nuoc", "uong nhieu nuoc", "khat nhieu"],
    "Tiểu nhiều": ["tieu nhieu", "di tieu nhieu"],
    "Nhìn mờ": ["nhin mo", "mo mat"],
    "Thừa cân, béo phì": ["thua can", "beo phi"],
    "Chế độ dinh dưỡng": ["dinh duong", "che do an", "an gi", "an uong"],
    "Vận động thể lực": ["tap the duc", "luyen tap", "van dong"],
    "Thuốc hạ đường huyết": ["thuoc ha duong huyet", "thuoc vien"],
    "Metformin": ["metformin"],
    "Sulfonylureas": ["sulfonylureas", "sulfonylurea"],
    "Thuốc ức chế SGLT-2": ["sglt2", "sglt 2", "uc che sglt2"],
    "Statins": ["statins", "statin"],
    "Chăm sóc bàn chân": ["cham soc ban chan"],
}

PREDICATE_PATTERNS = {
    "CO_TRIEU_CHUNG": r"trieu chung|dau hieu|bieu hien",
    "CO_YEU_TO_NGUY_CO": r"nguy co|nguyen nhan",
    "CO_BIEN_CHUNG": r"bien chung|hau qua|gay ra|dan den|dan toi",
    "DUOC_CHAN_DOAN_BANG": r"chan doan|xet nghiem|tieu chuan",
    "DUOC_THEO_DOI_BANG": r"theo doi|giam sat|chi so",
    "DUOC_TAM_SOAT_BANG": r"tam soat|sang loc",
    "DIEU_TRI_BANG": r"dieu tri|kiem soat|dung thuoc|che do an|tap luyen",
    "PHONG_NGUA_BANG": r"phong ngua|phong tranh|du phong",
    "LA_PHAN_LOAI_CUA": r"phan loai|the benh",
}

STOP_WORDS = {
    "la", "va", "cua", "cho", "cac", "nhung", "mot", "co", "gi", "nao",
    "ve", "duoc", "thi", "voi", "de", "o", "trong", "nhu", "khong",
    "what", "are", "the", "for", "with", "and", "how", "should", "be", "to",
}


# Đọc thực thể, quan hệ và đoạn văn nguồn từ file Cypher gộp vào bộ nhớ
def load_cypher_graph(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    nodes, edges, paragraphs = {}, [], []

    for data, commands in re.findall(r"^UNWIND (\[.*?^\]) AS row\n(.*?)^}", text, re.M | re.S):
        quoted = re.sub(
            r'"(?:\\.|[^"\\])*"|\b(\w+)\s*:',
            lambda m: (json.dumps(m.group(1)) + ":") if m.group(1) else m.group(),
            data,
        )
        rows = json.loads(quoted)
        node_label = re.search(r"MERGE \(n:(\w+)", commands)
        relation = re.search(r"MERGE \(a\)-\[r:(\w+)\]->\(b\)", commands)
        if node_label:
            lbl = node_label.group(1)
            for row in rows:
                if lbl == "SourceParagraph":
                    paragraphs.append(row)
                else:
                    if row["id"] in nodes:
                        raise ValueError("Duplicate entity ID: " + row["id"])
                    nodes[row["id"]] = {**row, "type": lbl}
        elif relation:
            pred = relation.group(1)
            edges.extend({**row, "predicate": pred} for row in rows)
        else:
            raise ValueError("Invalid Cypher block format")

    if not nodes or not edges or not paragraphs:
        raise ValueError("Knowledge Base is missing entities, edges, or source paragraphs")
    return nodes, edges, paragraphs


# Chuẩn hóa không dấu và ánh xạ thuật ngữ y khoa Anh-Việt
def chuan_hoa(text):
    text = unicodedata.normalize("NFD", str(text).casefold().replace("đ", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    for pattern, repl in EN_VI_MEDICAL_MAP:
        text = re.sub(pattern, repl, text)
    text = re.sub(r"tieu duong|\bdtd\b", "dai thao duong", text)
    text = re.sub(r"\b(type|typ|tip|tuyp|loai)\s*([12])\b", r"tuyp \2", text)
    text = re.sub(r"\ba1c\b", "hba1c", text)
    return re.sub(r"\s+", " ", text).strip()


def tach_tu(text):
    return [w for w in re.findall(r"\w+", chuan_hoa(text)) if w not in STOP_WORDS]


# Đọc cấu hình kết nối Neo4j từ biến môi trường hoặc file Neo4j-*.txt
def load_neo4j_config(base_dir=None):
    project_root = Path(__file__).resolve().parent.parent
    graph_dir = project_root / "graph"
    folder = Path(base_dir) if base_dir else graph_dir
    cfg = {k: os.getenv(k, "") for k in ("NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD", "NEO4J_DATABASE")}

    candidates = []
    for d in dict.fromkeys((folder, graph_dir, project_root)):
        candidates.extend(sorted(d.glob("Neo4j-*.txt")))
        candidates.append(d / ".env")

    for cand in candidates:
        if not cand.is_file():
            continue
        for line in cand.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = [p.strip().strip("'\"") for p in line.split("=", 1)]
                if k in cfg and not cfg[k]:
                    cfg[k] = v
    cfg["NEO4J_DATABASE"] = cfg["NEO4J_DATABASE"] or "neo4j"
    return cfg


# Bộ máy truy xuất lai GraphRAG (Neo4j 1-hop/2-hop + BM25 + Gemini tổng hợp có kiểm soát)
class VinmecGraphRAGEngine:
    def __init__(self, cypher_path=None, use_dense_embedding=True, connect_neo4j=True, use_llm: bool = True):
        default_cypher = Path(__file__).resolve().parent.parent / "graph" / "kb_diabetes.cypher"
        path = Path(cypher_path) if cypher_path else default_cypher
        self.cypher_path = path if path.is_file() else default_cypher

        self.nodes, self.edges, self.documents = load_cypher_graph(self.cypher_path)
        self.entity_names = sorted(n["name"] for n in self.nodes.values())
        self.use_dense_embedding = use_dense_embedding
        self.use_llm = bool(use_llm)
        self.model = None
        self.entity_vectors = None
        self._encoded_entity_names = None
        self.gemini_model = os.getenv("GEMINI_MODEL_NAME", "gemini-3.5-flash-lite")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self._recompute_bm25_stats()

        self.neo4j_cfg = load_neo4j_config(self.cypher_path.parent)
        self.neo4j_driver = None
        self.neo4j_connected = False
        self.neo4j_status = "offline_cypher_ram_mode"
        self.graph_retrieval_source = "cypher_ram_fallback"
        self.document_retrieval_source = "cypher_ram_fallback"
        self.neo4j_total_edges = len(self.edges)

        if connect_neo4j and self.neo4j_cfg.get("NEO4J_URI"):
            self._init_neo4j_connection()
            if self.neo4j_connected:
                self.refresh_from_neo4j()

    def _recompute_bm25_stats(self):
        self.document_words = [Counter(tach_tu(d.get("text", ""))) for d in self.documents]
        self.doc_text_norm = [chuan_hoa(d.get("text", "")) for d in self.documents]
        self.doc_sec_norm = [chuan_hoa(d.get("section", "")) for d in self.documents]
        self.doc_full_norm = [chuan_hoa(f"{d.get('text', '')} {d.get('title', '')} {d.get('section', '')}") for d in self.documents]
        self.doc_word_counts = [sum(w.values()) for w in self.document_words]
        self.average_length = sum(self.doc_word_counts) / max(1, len(self.documents))

    def _init_neo4j_connection(self):
        try:
            from neo4j import GraphDatabase
            uri = self.neo4j_cfg["NEO4J_URI"]
            self.neo4j_driver = GraphDatabase.driver(
                uri,
                auth=(self.neo4j_cfg["NEO4J_USERNAME"], self.neo4j_cfg["NEO4J_PASSWORD"]),
                connection_timeout=3.0,
            )
            self.neo4j_driver.verify_connectivity()
            self.neo4j_connected = True
            self.neo4j_status = f"connected ({uri})"
        except Exception as exc:
            self.neo4j_connected = False
            self.neo4j_status = f"cypher_direct_mode (Neo4j unreachable: {type(exc).__name__})"

    def _get_neo4j_db(self) -> str:
        return self.neo4j_cfg.get("NEO4J_DATABASE") or "neo4j"

    # Đồng bộ thực thể và đoạn văn trực tiếp từ Neo4j
    def refresh_entities_from_neo4j(self) -> bool:
        if not self.neo4j_connected or self.neo4j_driver is None:
            return False
        try:
            records, _, _ = self.neo4j_driver.execute_query(
                "MATCH (n:Entity) RETURN coalesce(n.id, elementId(n)) AS id, n.name AS name, labels(n) AS labels",
                database_=self._get_neo4j_db(),
            )
            live_nodes = {}
            for rec in records or []:
                name = str(rec["name"] or "").strip()
                if name:
                    labels = [lbl for lbl in (rec["labels"] or []) if lbl != "Entity"]
                    live_nodes[str(rec["id"])] = {"id": str(rec["id"]), "name": name, "type": labels[0] if labels else "Entity"}
            if live_nodes:
                self.nodes = live_nodes
                self.entity_names = sorted({n["name"] for n in self.nodes.values()})
                return True
        except Exception:
            pass
        return False

    def refresh_documents_from_neo4j(self) -> bool:
        if not self.neo4j_connected or self.neo4j_driver is None:
            return False
        try:
            records, _, _ = self.neo4j_driver.execute_query(
                "MATCH (p:SourceParagraph) RETURN coalesce(p.id, elementId(p)) AS id, "
                "coalesce(p.title, '') AS title, coalesce(p.section, '') AS section, "
                "coalesce(p.text, '') AS text, coalesce(p.source_url, '') AS source_url",
                database_=self._get_neo4j_db(),
            )
            live_docs = [
                {k: str(rec[k] or "") for k in ("id", "title", "section", "text", "source_url")}
                for rec in (records or []) if str(rec["text"] or "")
            ]
            if live_docs:
                self.documents = live_docs
                self._recompute_bm25_stats()
                self.document_retrieval_source = "neo4j_live"
                return True
        except Exception:
            pass
        return False

    def refresh_from_neo4j(self) -> Dict[str, Any]:
        ent_ok = self.refresh_entities_from_neo4j()
        doc_ok = self.refresh_documents_from_neo4j()
        if self.neo4j_connected and self.neo4j_driver is not None:
            try:
                recs, _, _ = self.neo4j_driver.execute_query(
                    "MATCH (:Entity)-[r]->(:Entity) RETURN count(r) AS cnt",
                    database_=self._get_neo4j_db(),
                )
                if recs:
                    self.neo4j_total_edges = int(recs[0]["cnt"])
            except Exception:
                pass
        if ent_ok:
            self.graph_retrieval_source = "neo4j_live"
        return {
            "entities_synced": ent_ok,
            "documents_synced": doc_ok,
            "entity_count": len(self.entity_names),
            "edge_count": self.neo4j_total_edges,
            "paragraph_count": len(self.documents),
        }

    def sync_merged_cypher_to_neo4j(self) -> Dict[str, Any]:
        if not self.neo4j_connected or self.neo4j_driver is None:
            return {"synced": False, "reason": self.neo4j_status}
        raw = self.cypher_path.read_text(encoding="utf-8-sig")
        cleaned = "\n".join(ln for ln in raw.splitlines() if not ln.strip().startswith("//"))
        stmts = [s.strip() for s in re.split(r";\s*(?=\n|$)", cleaned) if s.strip()]
        db_name = self._get_neo4j_db()
        with self.neo4j_driver.session(database=db_name) as session:
            for stmt in stmts:
                session.run(stmt)
        return {"synced": True, "statements_executed": len(stmts), "database": db_name}

    def close(self):
        if self.neo4j_driver is not None:
            try:
                self.neo4j_driver.close()
            except Exception:
                pass

    # Nhận diện thực thể và quan hệ y khoa từ câu hỏi bằng alias + embedding đa ngữ
    def detect_entities_and_relations(self, question):
        if self.neo4j_connected:
            self.refresh_entities_from_neo4j()

        scores = None
        if self.use_dense_embedding:
            try:
                if self.model is None:
                    from sentence_transformers import SentenceTransformer
                    self.model = SentenceTransformer(EMBEDDING_MODEL)
                if self.entity_vectors is None or self._encoded_entity_names != self.entity_names:
                    self.entity_vectors = self.model.encode(self.entity_names, normalize_embeddings=True)
                    self._encoded_entity_names = list(self.entity_names)
                vec = self.model.encode([question], normalize_embeddings=True)[0]
                scores = list(self.entity_vectors @ vec)
            except Exception:
                scores = None

        if scores is None:
            q_tokens = set(tach_tu(question))
            scale = 1.0 if self.use_dense_embedding else 0.55
            scores = [
                scale * (len(q_tokens & set(tach_tu(name))) / max(1, len(set(tach_tu(name)))))
                for name in self.entity_names
            ]

        text = chuan_hoa(question)
        exact_names = [
            name for name in self.entity_names
            if any(re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text) for t in [chuan_hoa(name)] + ENTITY_ALIASES.get(name, []))
        ]
        for i, name in enumerate(self.entity_names):
            if name in exact_names and not any(name != other and chuan_hoa(name) in chuan_hoa(other) for other in exact_names):
                scores[i] = 1.0

        ranked = sorted(zip(self.entity_names, scores), key=lambda x: -x[1])
        threshold = max(0.55, float(max(scores)) - 0.05) if scores else 0.55
        entities = [name for name, sc in ranked[:3] if sc >= threshold]
        predicates = [] if re.search(r"\bla gi\b|\bdinh nghia\b|\bban chat\b", text) else [
            p for p, pat in PREDICATE_PATTERNS.items() if re.search(pat, text)
        ]
        return entities, predicates

    @staticmethod
    def _build_fact_dict(subject: str, predicate: str, obj_name: str, props: Dict[str, Any], via=None, via_predicate=None):
        props = props or {}
        texts = list(props.get("evidence_texts") or ([str(props["evidence"])] if props.get("evidence") else []))
        urls = list(props.get("evidence_source_urls") or [])
        sections = list(props.get("evidence_sections") or [])
        pops = list(props.get("evidence_populations") or [])
        uncs = list(props.get("evidence_uncertain") or [])
        conds = list(props.get("evidence_conditional") or [])

        items = [
            {
                "evidence": str(txt),
                "source_url": str(urls[i]) if i < len(urls) else str(props.get("source_url") or ""),
                "section": str(sections[i]) if i < len(sections) else str(props.get("section") or ""),
                "population": str(pops[i]) if i < len(pops) else str(props.get("population") or ""),
                "uncertain": bool(uncs[i]) if i < len(uncs) else False,
                "conditional": bool(conds[i]) if i < len(conds) else False,
            }
            for i, txt in enumerate(texts)
        ] or [{
            "evidence": "",
            "source_url": str(props.get("source_url") or ""),
            "section": str(props.get("section") or ""),
            "population": str(props.get("population") or ""),
            "uncertain": False,
            "conditional": False,
        }]
        return {
            "subject": subject,
            "predicate": predicate,
            "object": obj_name,
            "via": via,
            "via_predicate": via_predicate,
            "evidence_items": items,
            "evidence_count": int(props.get("evidence_count") or len(items)),
            **items[0],
        }

    def tao_fact(self, edge, via=None, via_predicate=None):
        return self._build_fact_dict(
            self.nodes[edge["subject_id"]]["name"],
            edge["predicate"],
            self.nodes[edge["object_id"]]["name"],
            edge,
            via=via,
            via_predicate=via_predicate,
        )

    # Truy vấn đồ thị 1-hop và 2-hop trực tiếp trên Neo4j hoặc dự phòng RAM
    def _retrieve_graph_live_neo4j(self, entities, predicates):
        ents, preds = list(entities or []), list(predicates or [])
        if not ents:
            return {"1_hop": [], "2_hop": []}
        db_name = self._get_neo4j_db()

        r1_rows, _, _ = self.neo4j_driver.execute_query(
            "MATCH (a:Entity)-[r]->(b:Entity) "
            "WHERE (a.name IN $entities OR b.name IN $entities) "
            "AND (size($predicates) = 0 OR type(r) IN $predicates OR (a.name IN $entities AND b.name IN $entities)) "
            "RETURN a.name AS subject, type(r) AS predicate, b.name AS object, elementId(r) AS edge_id, properties(r) AS props",
            entities=ents, predicates=preds, database_=db_name,
        )
        one_hop = [self._build_fact_dict(r["subject"], r["predicate"], r["object"], r["props"]) for r in r1_rows]
        direct_ids = {r["edge_id"] for r in r1_rows}

        r2_rows, _, _ = self.neo4j_driver.execute_query(
            "MATCH (a:Entity)-[r1]->(m:Entity)-[r2]->(b:Entity) "
            "WHERE a.name IN $entities AND coalesce(a.id, elementId(a)) <> coalesce(b.id, elementId(b)) "
            "AND elementId(r2) <> elementId(r1) AND NOT (elementId(r2) IN $direct_ids) "
            "AND (size($predicates) = 0 OR type(r2) IN $predicates) "
            "RETURN a.name AS via, type(r1) AS via_predicate, m.name AS subject, type(r2) AS predicate, "
            "b.name AS object, elementId(r2) AS edge_id, properties(r2) AS props",
            entities=ents, predicates=preds, direct_ids=list(direct_ids), database_=db_name,
        )
        two_hop, seen = [], set(direct_ids)
        for r in r2_rows:
            if r["edge_id"] not in seen:
                seen.add(r["edge_id"])
                two_hop.append(self._build_fact_dict(
                    r["subject"], r["predicate"], r["object"], r["props"],
                    via=r["via"], via_predicate=r["via_predicate"],
                ))
        return {"1_hop": one_hop, "2_hop": two_hop}

    def retrieve_graph(self, entities, predicates, question):
        one_hop, two_hop, loaded_live = [], [], False
        if self.neo4j_connected and self.neo4j_driver is not None:
            try:
                live = self._retrieve_graph_live_neo4j(entities, predicates)
                one_hop, two_hop = live["1_hop"], live["2_hop"]
                self.graph_retrieval_source = "neo4j_live"
                loaded_live = True
            except Exception as exc:
                self.neo4j_status = f"cypher_ram_fallback (Neo4j query error: {type(exc).__name__})"

        if not loaded_live:
            self.graph_retrieval_source = "cypher_ram_fallback"
            direct_ids = set()
            for e in self.edges:
                if e["subject_id"] not in self.nodes or e["object_id"] not in self.nodes:
                    continue
                s_name, o_name = self.nodes[e["subject_id"]]["name"], self.nodes[e["object_id"]]["name"]
                if (s_name in entities or o_name in entities) and (not predicates or e["predicate"] in predicates or {s_name, o_name} <= set(entities)):
                    one_hop.append(self.tao_fact(e))
                    direct_ids.add(e["id"])

            seen = set(direct_ids)
            for first in self.edges:
                if first["subject_id"] not in self.nodes or self.nodes[first["subject_id"]]["name"] not in entities:
                    continue
                for second in self.edges:
                    if (
                        second["subject_id"] in self.nodes
                        and second["object_id"] in self.nodes
                        and first["object_id"] == second["subject_id"]
                        and first["subject_id"] != second["object_id"]
                        and second["id"] not in seen
                        and (not predicates or second["predicate"] in predicates)
                    ):
                        two_hop.append(self.tao_fact(second, self.nodes[first["subject_id"]]["name"], via_predicate=first["predicate"]))
                        seen.add(second["id"])

        terms = set(tach_tu(question))
        rank_fn = lambda f: (f["subject"] in entities, len(terms & set(tach_tu(f["object"] + " " + f["evidence"]))), f["evidence_count"])
        one_hop.sort(key=rank_fn, reverse=True)
        two_hop.sort(key=rank_fn, reverse=True)
        return {"1_hop": one_hop, "2_hop": two_hop}

    # Xếp hạng đoạn văn nguồn bằng BM25 kết hợp khớp tên thực thể
    def retrieve_documents(self, question, top_k):
        if self.neo4j_connected and self.neo4j_driver is not None:
            if not self.refresh_documents_from_neo4j():
                self.document_retrieval_source = "cypher_ram_fallback"
        else:
            self.document_retrieval_source = "cypher_ram_fallback"

        terms = set(tach_tu(question))
        text = chuan_hoa(question)
        is_def = bool(re.search(r"\bla gi\b|\bdinh nghia\b|\bban chat\b", text))
        names = [chuan_hoa(n) for n in self.entity_names if re.search(r"(?<!\w)" + re.escape(chuan_hoa(n)) + r"(?!\w)", text)]
        names = [n for n in names if not any(n != other and n in other for other in names)]

        doc_cnt = len(self.documents)
        freqs = {t: sum(t in words for words in self.document_words) for t in terms}
        name_pats = [re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)") for n in names]
        def_pats = [re.compile(r"(?<!\w)" + re.escape(n) + r"\s+(?:\([^)]*\)\s*)?la\b") for n in names] if is_def else []
        ranked = []
        for idx, (doc, words) in enumerate(zip(self.documents, self.document_words)):
            common = terms & words.keys()
            if not common:
                continue
            score = 0.0
            length = self.doc_word_counts[idx]
            for term in common:
                idf = math.log(1 + (doc_cnt - freqs[term] + 0.5) / (freqs[term] + 0.5))
                score += idf * words[term] * 2.5 / (words[term] + 1.5 * (0.25 + 0.75 * length / self.average_length))
            if score <= 0:
                continue
            def_hit = int(bool(def_pats) and any(pat.search(self.doc_text_norm[idx]) for pat in def_pats))
            if def_hit and re.search(r"ban chat|dinh nghia|la gi", self.doc_sec_norm[idx]):
                def_hit += 1
            has_name = any(pat.search(self.doc_full_norm[idx]) for pat in name_pats)
            ranked.append((def_hit, has_name, score, doc))

        ranked.sort(key=lambda item: item[:3], reverse=True)
        return [doc for _, _, _, doc in ranked[:top_k]]

    def build_context(self, facts, documents):
        lines = []
        if documents:
            lines.append("ĐOẠN VĂN GỐC (xếp theo độ liên quan):")
            for i, doc in enumerate(documents, 1):
                lines.append(f"[Đoạn {i}] Mục: {doc['section']}\n{doc['text']}\nNguồn: {doc['source_url']}")
        if facts:
            lines.append("QUAN HỆ BỔ SUNG:")
            for fact in facts:
                rel = TEN_QUAN_HE_VI.get(fact["predicate"], fact["predicate"])
                lines.append(f"{fact['subject']} → {rel} → {fact['object']}")
                for item in fact["evidence_items"][:2]:
                    lines.append(
                        f"Dẫn chứng: {item['evidence']} | Mục: {item['section']} | "
                        f"Đối tượng: {item['population']} | Nguồn: {item['source_url']}"
                    )
        return "\n".join(lines)

    @staticmethod
    def _format_history_block(chat_history: Optional[List[Dict[str, Any]]], max_messages: int = 6) -> str:
        if not chat_history:
            return ""
        lines = []
        for msg in chat_history[-max_messages:]:
            role = "User" if msg.get("role") == "user" else "Assistant"
            txt = str(msg.get("content", "")).strip()
            if txt:
                txt = (txt[:550].rstrip() + "...") if (role == "Assistant" and len(txt) > 550) else txt
                lines.append(f"- {role}: {txt}")
        return ("\nRECENT CONVERSATION HISTORY:\n" + "\n".join(lines) + "\n") if lines else ""

    # Kế thừa ngữ cảnh thực thể từ lượt hội thoại trước cho các câu hỏi nối tiếp ngắn
    def _resolve_contextual_query(self, question: str, chat_history: Optional[List[Dict[str, Any]]] = None, patient_query: str = ""):
        entities, predicates = self.detect_entities_and_relations(question)
        norm_q = chuan_hoa(question)
        has_cue = bool(
            re.search(r"\bnó\b", question.lower())
            or re.search(r"cai do|cai nay|chi so nay|chi so do|benh nay|benh do|tinh trang|ho so|ket qua|\bit\b|\bthis\b|\bthat\b|\bthey\b|my condition|my profile", norm_q)
        )

        recent: List[str] = []
        for msg in reversed((chat_history or [])[-6:]):
            ents = msg.get("entities") or (self.detect_entities_and_relations(str(msg["content"]))[0] if msg.get("content") else [])
            for e in ents:
                if e not in recent:
                    recent.append(e)

        inherited: List[str] = []
        if not entities and recent:
            inherited = recent[:3]
            entities = list(inherited)
        elif has_cue and recent:
            inherited = [e for e in recent if e not in entities][:2]
            entities.extend(inherited)

        if not entities and patient_query:
            inherited = self.detect_entities_and_relations(patient_query)[0][:3]
            entities = list(inherited)

        parts = [question]
        if inherited:
            parts.append(" ".join(inherited))
        if patient_query and any(k in norm_q for k in ("tinh trang", "ho so", "chi so cua toi", "my profile", "my condition")):
            parts.append(patient_query)
        return entities, predicates, " ".join(p for p in parts if p).strip(), inherited

    def build_extractive_answer(self, facts, documents, lang="vi"):
        lines = []
        if lang == "en":
            if documents:
                lines.append("Extractive evidence retrieved from medical sources:")
                lines.extend(f"- [Passage {i}] ({d.get('section', '')}): {d.get('text', '')}" for i, d in enumerate(documents[:3], 1))
            if facts:
                lines.append("Knowledge Graph relations:")
                lines.extend(
                    f"- {display_entity(f['subject'], 'en')} -> {display_relation(f['predicate'], 'en')} -> {display_entity(f['object'], 'en')}: {f.get('evidence', '')}"
                    for f in facts[:3]
                )
        else:
            if documents:
                lines.append("Tóm tắt trích xuất trực tiếp từ cơ sở tri thức:")
                lines.extend(f"- [Đoạn {i}] ({d.get('section', '')}): {d.get('text', '')}" for i, d in enumerate(documents[:3], 1))
            if facts:
                lines.append("Quan hệ Đồ thị tri thức:")
                lines.extend(
                    f"- {f['subject']} -> {TEN_QUAN_HE_VI.get(f['predicate'], f['predicate'])} -> {f['object']}: {f.get('evidence', '')}"
                    for f in facts[:3]
                )
        return "\n".join(lines).strip() or NO_EVIDENCE

    # Tổng hợp câu trả lời tư vấn bám sát dẫn chứng qua Gemini REST API (chỉ khi use_llm=True)
    def generate_answer(self, question, context, lang="en", patient_summary="", mode="consultation", chat_history=None):
        if not self.use_llm:
            raise RuntimeError("Gemini LLM generation is disabled because use_llm=False.")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not configured")

        p_block = f"\nPATIENT CLINICAL PROFILE:\n{patient_summary}\n" if patient_summary else ""
        h_block = self._format_history_block(chat_history) if mode != "diagnosis" else ""

        if mode == "diagnosis":
            prompt = (
                "You are a Clinical Diabetes Decision-Support Assistant.\n"
                "Based strictly on the PATIENT CLINICAL PROFILE and medical EVIDENCE below, write a concise summary "
                "(1 short paragraph + 3 bullet points: risk overview, recommended lab tests HbA1c/FPG/OGTT, lifestyle & follow-up) in "
                + ("English" if lang == "en" else "Vietnamese")
                + f". Do NOT prescribe medication dosages.\n{p_block}\nEVIDENCE:\n{context}"
            )
        elif lang == "en":
            prompt = (
                "You are a Clinical Diabetes Consultation Assistant grounded strictly in the provided Knowledge Graph and passages.\n"
                "Write a clear response in English with: (1) Direct Answer & Overview, (2) Detailed Clinical Breakdown with bold subheadings, "
                "and (3) Source Attribution citing [Passage 1], [Passage 2] and source URLs. Do NOT prescribe medication dosages.\n"
                f"{p_block}{h_block}\nEVIDENCE:\n{context}\n\nQUESTION: {question}"
            )
        else:
            prompt = (
                "Bạn là Chuyên gia Tư vấn Y khoa về Đái tháo đường, chỉ trả lời dựa trên DẪN CHỨNG bên dưới.\n"
                "Trình bày bằng tiếng Việt mạch lạc gồm: (1) Trả lời trọng tâm & Tổng quan, (2) Phân tích chi tiết theo gạch đầu dòng, "
                "(3) Trích dẫn nguồn rõ ràng ([Đoạn 1], [Đoạn 2]... kèm link Vinmec hoặc WHO Diabetes PDF). Không kê đơn liều thuốc.\n"
                f"{p_block}{h_block}\nDẪN CHỨNG:\n{context}\n\nCÂU HỎI: {question}"
            )

        last_err = None
        for model_name in [self.gemini_model, "gemini-3.1-flash-lite"]:
            try:
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent",
                    headers={"x-goog-api-key": self.gemini_api_key},
                    timeout=25,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.25, "maxOutputTokens": 2048},
                    },
                )
                resp.raise_for_status()
                parts = resp.json()["candidates"][0]["content"]["parts"]
                ans = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
                if ans:
                    return ans
            except Exception as exc:
                last_err = exc
        raise ValueError(f"Gemini API error ({last_err})")

    def query(self, question, top_k=6, lang="vi", chat_history=None, patient_summary="", patient_query="", use_llm: Optional[bool] = None):
        if not question.strip() or top_k < 1:
            raise ValueError("Question and top_k >= 1 are required")
        allow_llm = self.use_llm if use_llm is None else (self.use_llm and bool(use_llm))
        entities, predicates, retrieval_query, inherited = self._resolve_contextual_query(
            question.strip(), chat_history=chat_history, patient_query=patient_query,
        )
        graph = self.retrieve_graph(entities, predicates, retrieval_query)
        facts = (graph["1_hop"] + graph["2_hop"])[:top_k]
        documents = self.retrieve_documents(retrieval_query, top_k)
        context_str = self.build_context(facts, documents)

        if not context_str:
            answer, llm_used = NO_EVIDENCE, False
        elif allow_llm:
            answer = self.generate_answer(question.strip(), context_str, lang=lang, patient_summary=patient_summary, chat_history=chat_history)
            llm_used = True
        else:
            answer, llm_used = self.build_extractive_answer(facts, documents, lang=lang), False

        return {
            "question": question.strip(),
            "retrieval_query": retrieval_query,
            "entities": entities,
            "inherited_entities": inherited,
            "kg_1hop": graph["1_hop"],
            "kg_2hop": graph["2_hop"],
            "facts_used": facts,
            "documents": documents,
            "context": context_str,
            "answer": answer,
            "llm_used": llm_used,
            "graph_retrieval_source": self.graph_retrieval_source,
            "document_retrieval_source": self.document_retrieval_source,
        }


class KGRAGAgent(BaseAgent):
    def __init__(
        self,
        cypher_path: str = "graph/kb_diabetes.cypher",
        use_dense_embedding: bool = True,
        use_llm: bool = True,
        connect_neo4j: bool = True,
    ):
        super().__init__(name="KGRAGAgent", model_version="vinmec_cypher_neo4j_graphrag_v1.1")
        resolved = cypher_path if os.path.isabs(cypher_path) else os.path.join(PROJECT_ROOT, cypher_path)
        if not os.path.exists(resolved):
            resolved = os.path.join(PROJECT_ROOT, "graph", "kb_diabetes.cypher")
        self.cypher_path = resolved
        self.use_llm = bool(use_llm)
        self.engine = VinmecGraphRAGEngine(
            cypher_path=self.cypher_path,
            use_dense_embedding=use_dense_embedding,
            connect_neo4j=connect_neo4j,
            use_llm=self.use_llm,
        )

    def _query_live_neo4j_count(self, entities: List[str]) -> int:
        if not self.engine.neo4j_connected or self.engine.neo4j_driver is None or not entities:
            return 0
        try:
            recs, _, _ = self.engine.neo4j_driver.execute_query(
                "MATCH (a:Entity)-[r]->(b:Entity) WHERE a.name IN $names OR b.name IN $names RETURN count(r) AS cnt",
                names=entities, database_=self.engine._get_neo4j_db(),
            )
            return int(recs[0]["cnt"]) if recs else 0
        except Exception:
            return 0

    @staticmethod
    def _build_patient_profile_query(context: Dict[str, Any]) -> str:
        feats = context.get("validated_data", {}).get("cleaned_features", {})
        if not feats:
            return str(context.get("patient_query_override", "")).strip()
        stage = context.get("dl_prediction", {}).get("predicted_stage_code", 0)
        parts = [
            "Đái tháo đường tuýp 2 chẩn đoán HbA1c điều trị Chế độ dinh dưỡng biến chứng" if stage == 2
            else "Đái tháo đường tuýp 2 tầm soát Nghiệm pháp dung nạp glucose phòng ngừa Chế độ dinh dưỡng" if stage == 1
            else "Đái tháo đường phòng ngừa Vận động thể lực"
        ]
        if feats.get("BMI", 0) >= 25.0:
            parts.append("Thừa cân, béo phì")
        if feats.get("HighBP", 0) == 1.0:
            parts.append("Tăng huyết áp Kiểm soát huyết áp")
        if feats.get("HeartDiseaseorAttack", 0) == 1.0 or feats.get("Stroke", 0) == 1.0:
            parts.append("Bệnh tim mạch Đột quỵ")
        return " . ".join(parts)

    @staticmethod
    def _localize_fact_list(facts: List[Dict[str, Any]], lang: str) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for f in facts:
            item = dict(f)
            item["display_subject"] = display_entity(f.get("subject", ""), lang)
            item["display_relation"] = display_relation(f.get("predicate", ""), lang)
            item["display_object"] = display_entity(f.get("object", ""), lang)
            via = f.get("via") or ""
            vp = f.get("via_predicate") or ""
            item["display_via"] = display_entity(via, lang) if via else ""
            item["display_via_relation"] = display_relation(vp, lang) if vp else ""
            out.append(item)
        return out

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        user_q = str(context.get("user_question", "")).strip()
        lang_info = context.get("lang_analysis") or {}
        lang = str(context.get("lang") or lang_info.get("effective_lang") or "en").strip().lower()
        chat_history = context.get("chat_history")
        patient_query = self._build_patient_profile_query(context)

        validated = context.get("validated_data", {})
        feats = validated.get("cleaned_features", {})
        dl_out = context.get("dl_prediction", {})
        patient_summary = str(context.get("patient_summary_override", "")).strip()
        if feats:
            risks = validated.get("active_risk_factors", [])
            patient_summary = (
                f"- Age: ~{validated.get('approx_age_years', 'N/A')}, BMI: {feats.get('BMI', 0.0):.1f}, "
                f"1D-CNN Consensus Probability: {dl_out.get('score', 0.0):.1%} ({dl_out.get('predicted_stage_label', '')}).\n"
                f"- Active Risk Factors: {', '.join(risks) if risks else 'No major risk factors'}."
            )

        expanded_q = str(lang_info.get("expanded_query") or "").strip() if user_q else ""
        primary_q = user_q or patient_query
        search_q = expanded_q or primary_q

        if chat_history:
            entities, predicates, retrieval_q, inherited = self.engine._resolve_contextual_query(
                search_q, chat_history=chat_history, patient_query=patient_query,
            )
        else:
            entities, predicates = self.engine.detect_entities_and_relations(search_q)
            retrieval_q, inherited = search_q, []

        # Bổ sung thực thể liên kết từ LangAgent nếu chưa đủ từ khóa khớp trực tiếp
        for pe in (lang_info.get("prelinked_entities") or []):
            if pe in self.engine.entity_names and pe not in entities and len(entities) < 4:
                entities.append(pe)

        if not entities and patient_query:
            entities, predicates = self.engine.detect_entities_and_relations(patient_query)
        if not entities and feats:
            entities = ["Đái tháo đường", "Đái tháo đường tuýp 2", "HbA1c"]

        graph_res = self.engine.retrieve_graph(entities, predicates, retrieval_q)
        one_hop = self._localize_fact_list(graph_res.get("1_hop", [])[:8], lang)
        two_hop = self._localize_fact_list(graph_res.get("2_hop", [])[:4], lang)

        passages = self.engine.retrieve_documents(retrieval_q, top_k=5)
        if len(passages) < 3 and patient_query:
            seen_ids = {d.get("id") for d in passages}
            for ed in self.engine.retrieve_documents(patient_query, top_k=4):
                if ed.get("id") not in seen_ids and len(passages) < 5:
                    passages.append(ed)
                    seen_ids.add(ed.get("id"))

        facts_used = self._localize_fact_list((one_hop + two_hop)[:8], lang)
        rag_ctx = self.engine.build_context(facts_used, passages[:5])
        gemini_ans, extractive_ans, llm_used = "", "", False

        allow_llm = self.use_llm and self.engine.use_llm and bool(context.get("use_llm", True))
        if allow_llm and primary_q and rag_ctx and self.engine.gemini_api_key:
            try:
                gemini_ans = self.engine.generate_answer(
                    primary_q, rag_ctx, lang=lang, patient_summary=patient_summary,
                    mode="consultation" if user_q else "diagnosis", chat_history=chat_history,
                )
                llm_used = bool(gemini_ans)
            except Exception as exc:
                gemini_ans = f"(Gemini API notice: {exc})"
        elif primary_q:
            extractive_ans = self.engine.build_extractive_answer(facts_used, passages[:5], lang=lang)

        evidence = [
            {
                "evidence_id": f"KG_1HOP_{i:02d}",
                "source_type": "cypher_1hop_triple",
                "triple": f"({f['subject']}) -[{f['predicate']}]-> ({f['object']})",
                "subject": f["subject"], "predicate": f["predicate"], "object": f["object"],
                "text": f.get("evidence", ""), "section": f.get("section", ""), "source_url": f.get("source_url", ""),
            }
            for i, f in enumerate(one_hop, 1)
        ] + [
            {
                "evidence_id": f"KG_2HOP_{i:02d}",
                "source_type": "cypher_2hop_path",
                "triple": f"({f.get('via', '')}) -> ({f['subject']}) -[{f['predicate']}]-> ({f['object']})",
                "subject": f["subject"], "predicate": f["predicate"], "object": f["object"], "via": f.get("via", ""),
                "text": f.get("evidence", ""), "section": f.get("section", ""), "source_url": f.get("source_url", ""),
            }
            for i, f in enumerate(two_hop, 1)
        ] + [
            {
                "evidence_id": f"RAG_DOC_{i:02d}",
                "source_type": "bm25_passage",
                "title": d.get("title", ""), "section": d.get("section", ""),
                "text": d.get("text", ""), "score": d.get("score", 0.0), "source_url": d.get("source_url", ""),
            }
            for i, d in enumerate(passages, 1)
        ]

        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "query_used": primary_q,
                "retrieval_query": retrieval_q,
                "detected_entities": entities,
                "detected_entities_display": [display_entity(e, lang) for e in entities],
                "inherited_entities": inherited,
                "inherited_entities_display": [display_entity(e, lang) for e in inherited],
                "detected_predicates": predicates,
                "gemini_rag_answer": gemini_ans,
                "extractive_answer": extractive_ans,
                "llm_used": llm_used,
                "rag_context_str": rag_ctx,
                "patient_summary": patient_summary,
                "kb_stats": {
                    "neo4j_connection_status": self.engine.neo4j_status,
                    "neo4j_database": self.engine._get_neo4j_db(),
                    "neo4j_live_matched_edges": self._query_live_neo4j_count(entities),
                    "graph_retrieval_source": self.engine.graph_retrieval_source,
                    "document_retrieval_source": self.engine.document_retrieval_source,
                    "merged_cypher_file": os.path.basename(self.cypher_path),
                    "total_nodes": len(self.engine.nodes),
                    "total_edges": getattr(self.engine, "neo4j_total_edges", len(self.engine.edges)),
                    "total_paragraphs": len(self.engine.documents),
                },
                "one_hop_count": len(one_hop),
                "two_hop_count": len(two_hop),
                "passage_count": len(passages),
                "one_hop_triples": one_hop,
                "two_hop_triples": two_hop,
                "facts_used": facts_used,
                "passages": passages,
            },
            evidence=evidence,
            model_version=self.model_version,
        )
