from pydantic import BaseModel, Field
from typing import Literal

class IncidentRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    service: str = Field(min_length=2, max_length=100)
    severity: Literal["low", "medium", "high", "critical"] = "medium"
    description: str = Field(min_length=10, max_length=5000)
    logs: str = Field(default="", max_length=20000)

class Evidence(BaseModel):
    incident_id: str
    title: str
    resolution: str
    similarity: float

class IncidentReport(BaseModel):
    incident_id: str
    summary: str
    detected_signals: list[str]
    similar_incidents: list[Evidence]
    probable_root_cause: str
    confidence: float = Field(ge=0, le=1)
    recommended_actions: list[str]
    requires_human_approval: bool = True
    workflow: list[str]
