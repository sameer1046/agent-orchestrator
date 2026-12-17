from uuid import uuid4
from fastapi import FastAPI, HTTPException
from app.config import settings
from app.schemas import IncidentRequest, IncidentReport, Evidence
from app.knowledge import KnowledgeBase
from app.agents import build_graph

app = FastAPI(title=settings.app_name, version="1.0.0",
              description="Human-supervised Agentic AI incident analysis demo")
kb = KnowledgeBase(settings.data_dir)
workflow = build_graph(kb)

@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.environment}

@app.post("/incidents/analyze", response_model=IncidentReport)
def analyze_incident(request: IncidentRequest):
    incident_id = f"INC-{uuid4().hex[:8].upper()}"
    initial = {"incident_id": incident_id, **request.model_dump(), "workflow": []}
    try:
        result = workflow.invoke(initial)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Incident analysis failed") from exc
    evidence = [Evidence(incident_id=e["id"], title=e["title"],
                         resolution=e["resolution"], similarity=e["score"])
                for e in result.get("evidence", [])]
    return IncidentReport(
        incident_id=incident_id,
        summary=f"Analysis for {request.service}: {request.title}",
        detected_signals=result.get("signals", []),
        similar_incidents=evidence,
        probable_root_cause=result.get("root_cause", "No conclusion"),
        confidence=result.get("confidence", 0.0),
        recommended_actions=result.get("actions", []),
        requires_human_approval=True,
        workflow=result.get("workflow", [])
    )

@app.get("/knowledge/incidents")
def list_incidents():
    return kb.all()
