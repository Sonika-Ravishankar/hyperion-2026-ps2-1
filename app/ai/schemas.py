from enum import Enum
from pydantic import BaseModel, Field, field_validator, model_validator


class IncidentCategory(str, Enum):
    INFRASTRUCTURE = "infrastructure"
    DATABASE = "database"
    NETWORK = "network"
    APPLICATION = "application"
    UNKNOWN = "unknown"


class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, Enum):
    NEEDS_MORE_DATA = "needs_more_data"
    READY_FOR_REMEDIATION = "ready_for_remediation"
    ESCALATE_TO_HUMAN = "escalate_to_human"


class IncidentInput(BaseModel):
    incident_id: str = Field(..., description="Unique identifier for the incoming incident.")
    title: str = Field(..., description="Short summary of the incident alert.")
    description: str = Field(..., description="Untrusted incident description text.")
    symptoms: list[str] = Field(default_factory=list, description="Observable symptoms reported for the incident.")
    logs: list[str] = Field(default_factory=list, description="Untrusted raw log lines or error snippets.")
    service_name: str | None = Field(default=None, description="Affected service or component name if known.")
    environment: str = Field(default="production", description="Target environment such as staging or production.")

    @field_validator("symptoms", "logs", mode="after")
    @classmethod
    def _clean_string_items(cls, items: list[str]) -> list[str]:
        return [item.strip() for item in items if item and item.strip()]


class Hypothesis(BaseModel):
    cause: str = Field(..., description="Candidate root cause; must not be treated as confirmed fact.")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Estimated plausibility score between 0.0 and 1.0.")
    supporting_evidence: list[str] = Field(default_factory=list, description="Observed facts supporting this hypothesis.")
    missing_evidence: list[str] = Field(default_factory=list, description="Data needed to confirm or rule out this hypothesis.")


class ToolRequest(BaseModel):
    tool_name: str = Field(..., description="Name of an approved read/investigation tool.")
    arguments: dict[str, object] = Field(default_factory=dict, description="Structured tool parameters; never raw shell commands.")
    reason: str = Field(..., description="Why this tool call is needed to gather evidence.")


class RunbookReference(BaseModel):
    runbook_id: str = Field(..., description="Identifier of the retrieved runbook.")
    title: str = Field(..., description="Title of the retrieved troubleshooting runbook.")
    relevant_step: str = Field(..., description="Specific step or section relevant to the incident.")


class TriageReport(BaseModel):
    incident_id: str = Field(..., description="Unique identifier for the incident.")
    category: IncidentCategory = Field(..., description="Primary incident domain classification.")
    severity: SeverityLevel = Field(..., description="Estimated severity level.")
    status: IncidentStatus = Field(..., description="Current workflow state; never mark resolved without verification.")
    symptoms: list[str] = Field(default_factory=list, description="Observable symptoms reported or seen in logs.")
    confirmed_evidence: list[str] = Field(default_factory=list, description="Verified facts directly observed in logs or telemetry.")
    hypotheses: list[Hypothesis] = Field(default_factory=list, description="Candidate causes supported by partial or indirect evidence.")
    insufficient_evidence: bool = Field(..., description="True when evidence is missing, ambiguous, or contradictory.")
    tool_requests: list[ToolRequest] = Field(default_factory=list, description="Approved investigation tools requested next.")
    cited_runbooks: list[RunbookReference] = Field(default_factory=list, description="Retrieved runbooks supporting guidance.")
    recommended_actions: list[str] = Field(default_factory=list, description="Evidence-grounded next steps or remediation options.")
    requires_human_approval: bool = Field(default=True, description="Whether actions require human or policy approval.")

    @model_validator(mode="after")
    def validate_evidence_and_status(self) -> "TriageReport":
        if self.insufficient_evidence and self.status == IncidentStatus.READY_FOR_REMEDIATION:
            raise ValueError("Cannot mark status as ready_for_remediation when insufficient_evidence is True.")
        if self.status == IncidentStatus.ESCALATE_TO_HUMAN and not self.requires_human_approval:
            raise ValueError("escalate_to_human requires requires_human_approval=True.")
        if self.status == IncidentStatus.READY_FOR_REMEDIATION and not self.hypotheses:
            raise ValueError("ready_for_remediation requires at least one hypothesis.")
        return self
    