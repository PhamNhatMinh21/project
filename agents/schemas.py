"""Chuẩn giao tiếp AgentMessage và lớp cơ sở BaseAgent cho hệ Multi-Agent."""

from dataclasses import asdict, dataclass, field
from datetime import datetime
import time
from typing import Any, Dict, List, Optional


# Cấu trúc gói tin trao đổi thống nhất giữa các Agent
@dataclass
class AgentMessage:
    request_id: str
    agent: str
    status: str = "ok"
    payload: Dict[str, Any] = field(default_factory=dict)
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    model_version: str = "v1.0"
    latency_ms: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# Lớp cơ sở đo thời gian thực thi tự động cho mọi Agent
class BaseAgent:
    def __init__(self, name: str, model_version: str = "v1.0"):
        self.name = name
        self.model_version = model_version

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        raise NotImplementedError(f"Agent '{self.name}' must implement process().")

    def handle(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        t0 = time.perf_counter()
        response = self.process(request_id=request_id, context=context)
        response.latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return response


# Bọc lời gọi Agent an toàn, cô lập ngoại lệ sang trạng thái fallback
def safe_call(
    agent: BaseAgent,
    request_id: str,
    context: Dict[str, Any],
    fallback_payload: Optional[Dict[str, Any]] = None,
) -> AgentMessage:
    t0 = time.perf_counter()
    try:
        return agent.handle(request_id=request_id, context=context)
    except Exception as exc:
        safe_payload = dict(fallback_payload or {})
        safe_payload["error_detail"] = str(exc)
        return AgentMessage(
            request_id=request_id,
            agent=agent.name,
            status="fallback",
            payload=safe_payload,
            model_version=agent.model_version,
            latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
        )
