from typing import TypedDict, Any
import re
from langgraph.graph import StateGraph, END
from app.knowledge import KnowledgeBase

class IncidentState(TypedDict, total=False):
    incident_id: str
    title: str
    service: str
    severity: str
    description: str
    logs: str
    signals: list[str]
    evidence: list[dict[str, Any]]
    root_cause: str
    confidence: float
    actions: list[str]
    workflow: list[str]

def build_graph(kb: KnowledgeBase):
    def analyze_logs(state: IncidentState):
        text = (state.get("description", "") + " " + state.get("logs", "")).lower()
        patterns = {
            "database connection exhaustion": ["connection pool", "too many connections", "db timeout"],
            "memory pressure": ["oomkilled", "out of memory", "memory limit"],
            "upstream dependency failure": ["504", "upstream timeout", "connection refused"],
            "cache availability": ["redis", "cache unavailable"],
            "latency / resource saturation": ["high latency", "p95", "cpu throttling"]
        }
        signals = [name for name, needles in patterns.items() if any(n in text for n in needles)]
        if "500" in text or "http 500" in text:
            signals.append("HTTP 5xx errors")
        return {"signals": signals or ["No known signature detected; manual investigation required"],
                "workflow": state.get("workflow", []) + ["log_analysis"]}

    def retrieve(state: IncidentState):
        query = " ".join([state.get("title",""), state.get("service",""),
                          state.get("description",""), state.get("logs","")])
        return {"evidence": kb.search(query), "workflow": state.get("workflow", []) + ["historical_retrieval"]}

    def diagnose(state: IncidentState):
        evidence = state.get("evidence", [])
        signals = state.get("signals", [])
        if evidence:
            best = evidence[0]
            confidence = min(0.92, 0.45 + best["score"] * 0.5)
            cause = f"Possible match: {best['title']}. Validate against current telemetry before concluding."
        elif signals and signals[0] != "No known signature detected; manual investigation required":
            confidence, cause = 0.55, "A known failure signature was detected, but historical evidence is insufficient."
        else:
            confidence, cause = 0.2, "Insufficient evidence for an automated root-cause hypothesis."
        return {"root_cause": cause, "confidence": confidence,
                "workflow": state.get("workflow", []) + ["root_cause_analysis"]}

    def recommend(state: IncidentState):
        actions = [
            "Preserve relevant logs, traces, deployment metadata, and timestamps for investigation.",
            "Compare current service and dependency health against the last known healthy baseline.",
            "Validate the suspected cause with metrics and a peer-reviewed change before remediation."
        ]
        cause = state.get("root_cause", "").lower()
        if "database" in cause:
            actions.insert(0, "Inspect database connection counts and pool wait time; check for connection leaks.")
        elif "memory" in cause or "oom" in cause:
            actions.insert(0, "Inspect container memory usage and OOM events; profile before changing memory limits.")
        elif "upstream" in cause or "timeout" in cause:
            actions.insert(0, "Check upstream health, timeout budgets, retry amplification, and circuit-breaker state.")
        actions.append("Do not execute production changes automatically; require authorized human approval.")
        return {"actions": actions, "workflow": state.get("workflow", []) + ["recommendations"]}

    graph = StateGraph(IncidentState)
    graph.add_node("analyze_logs", analyze_logs)
    graph.add_node("retrieve", retrieve)
    graph.add_node("diagnose", diagnose)
    graph.add_node("recommend", recommend)
    graph.set_entry_point("analyze_logs")
    graph.add_edge("analyze_logs", "retrieve")
    graph.add_edge("retrieve", "diagnose")
    graph.add_edge("diagnose", "recommend")
    graph.add_edge("recommend", END)
    return graph.compile()
