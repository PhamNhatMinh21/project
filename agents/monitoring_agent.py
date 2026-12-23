"""Agent giám sát độ trễ, trạng thái thực thi và cảnh báo bất thường toàn luồng."""

from datetime import datetime
from typing import Any, Dict, List
from agents.schemas import AgentMessage, BaseAgent


class MonitoringAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="MonitoringAgent", model_version="audit_monitor_v1.0")

    def process(self, request_id: str, context: Dict[str, Any]) -> AgentMessage:
        messages: List[AgentMessage] = context.get("agent_messages", [])
        dl_out = context.get("dl_prediction", {})
        rule_out = context.get("rule_evaluation", {})
        kg_out = context.get("kg_rag_result", {})
        agg = context.get("coordinator_aggregation", {})
        critic_out = context.get("critic_verification", {})
        routing_mode = str(context.get("routing_mode", "full_clinical"))
        skipped = list(context.get("skipped_agents", []))

        trace_steps = [
            {
                "agent": m.agent,
                "status": m.status,
                "model_version": m.model_version,
                "latency_ms": m.latency_ms,
                "evidence_count": len(m.evidence),
            }
            for m in messages
        ]
        error_agents = [m.agent for m in messages if m.status == "error"]
        fallback_agents = [m.agent for m in messages if m.status == "fallback"]

        alerts: List[str] = []
        if error_agents:
            alerts.append(f"Agents reported error status: {', '.join(error_agents)}")
        if fallback_agents:
            alerts.append(f"Agents executed fallback mode: {', '.join(fallback_agents)}")
        if dl_out.get("is_uncertain"):
            alerts.append(f"Inter-model uncertainty across 3 CNNs (votes={dl_out.get('positive_votes')}, std={dl_out.get('model_std_dev')}).")
        if rule_out.get("conflict_with_dl"):
            alerts.append("Conflict detected between CNN prediction and clinical rules.")
        if int(kg_out.get("one_hop_count", 0)) == 0 and int(kg_out.get("passage_count", 0)) == 0:
            alerts.append("No KG/RAG evidence retrieved for the current query.")
        if critic_out and not critic_out.get("is_verified", True):
            alerts.append(f"CriticVerifierAgent flagged output ({critic_out.get('verdict')}): " + "; ".join(critic_out.get("issues", [])[:2]))

        default_level = "CONSULTATION_ONLY" if routing_mode == "consultation_only" else "UNKNOWN"
        return AgentMessage(
            request_id=request_id,
            agent=self.name,
            status="ok",
            payload={
                "request_id": request_id,
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "routing_mode": routing_mode,
                "skipped_agents": skipped,
                "invoked_agents_count": len(trace_steps),
                "system_health": "degraded" if (error_agents or fallback_agents) else "healthy",
                "total_latency_ms": round(sum(m.latency_ms for m in messages), 2),
                "final_risk_level": agg.get("final_risk_level", default_level),
                "combined_risk_score": agg.get("combined_risk_score", 0.0),
                "requires_human_review": agg.get("requires_human_review", False),
                "critic_verdict": critic_out.get("verdict", "N/A"),
                "alerts": alerts,
                "trace_steps": trace_steps,
                "audit_saved_to_disk": False,
            },
            model_version=self.model_version,
        )
