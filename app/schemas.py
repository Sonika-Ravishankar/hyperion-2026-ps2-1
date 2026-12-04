from enum import Enum
from pydantic import BaseModel, Field


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, Enum):
    OPEN = "open"
    TRIAGED = "triaged"
    RESOLVED = "resolved"


class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    description: str = Field(..., min_length=5, max_length=1000)
    source: str = Field(default="monitoring", max_length=60)
    severity: Severity = Severity.MEDIUM


class RunbookPlan(BaseModel):
    runbook_id: str
    title: str
    steps: list[str]
    requires_approval: bool = False


class Incident(BaseModel):
    id: str
    title: str
    description: str
    source: str
    severity: Severity
    status: IncidentStatus = IncidentStatus.OPEN
    triage_summary: str | None = None
    recommended_runbook: RunbookPlan | None = None