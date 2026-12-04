from uuid import uuid4

from app.core.exceptions import ConflictError, ForbiddenActionError, NotFoundError
from app.schemas import Incident, IncidentCreate, IncidentStatus, RunbookPlan, Severity


_INCIDENTS: dict[str, Incident] = {
    "INC-101": Incident(
        id="INC-101",
        title="Checkout API high CPU and latency spike",
        description="p99 latency jumped to 3.4s with CPU at 94% on checkout-service pods.",
        source="prometheus",
        severity=Severity.HIGH,
    ),
    "INC-102": Incident(
        id="INC-102",
        title="Primary Postgres connection pool exhausted",
        description="Too many clients error while acquiring database connections for billing worker.",
        source="datadog",
        severity=Severity.CRITICAL,
    ),
}


def list_incidents() -> list[Incident]:
    return list(_INCIDENTS.values())


def create_incident(payload: IncidentCreate) -> Incident:
    incident_id = f"INC-{uuid4().hex[:6].upper()}"
    incident = Incident(
        id=incident_id,
        title=payload.title,
        description=payload.description,
        source=payload.source,
        severity=payload.severity,
    )
    _INCIDENTS[incident_id] = incident
    return incident


def get_incident(incident_id: str) -> Incident:
    incident = _INCIDENTS.get(incident_id)
    if not incident:
        raise NotFoundError(f"Incident '{incident_id}' not found.")
    return incident


def triage_incident(incident_id: str, use_mock_ai: bool = True) -> Incident:
    incident = get_incident(incident_id)
    text = f"{incident.title} {incident.description}".lower()

    if "db" in text or "postgres" in text or "connection" in text:
        severity = Severity.CRITICAL
        summary = "Database connection saturation detected; active pool connections near limit."
        runbook = RunbookPlan(
            runbook_id="RB-DB-POOL",
            title="Drain Idle DB Connections & Scale Read Pool",
            steps=[
                "Inspect active queries and terminate idle-in-transaction sessions > 60s",
                "Increase application pool max_size within safe DB connection budget",
                "Verify error rate drops below 0.5% over 2 minutes",
            ],
            requires_approval=True,
        )
    elif "cpu" in text or "memory" in text or "latency" in text:
        severity = Severity.HIGH if incident.severity != Severity.CRITICAL else Severity.CRITICAL
        summary = "Compute saturation or hot loop causing elevated tail latency."
        runbook = RunbookPlan(
            runbook_id="RB-SCALE-PODS",
            title="Scale Service Replicas & Capture Thread/Heap Snapshot",
            steps=[
                "Scale deployment replicas up by +2 to absorb traffic burst",
                "Check recent deploy diffs and restart unhealthy pods rolling",
                "Confirm p99 latency returns within SLO threshold",
            ],
            requires_approval=False,
        )
    else:
        severity = incident.severity
        summary = "Standard service anomaly logged; initial diagnostics queued."
        runbook = RunbookPlan(
            runbook_id="RB-DIAG-BASE",
            title="Collect Service Logs, Metrics & Restart Worker",
            steps=[
                "Pull last 15 minutes of structured error logs",
                "Restart affected worker process gracefully",
                "Monitor health endpoint for stability",
            ],
            requires_approval=False,
        )

    mode_tag = "mock-ai" if use_mock_ai else "rule-engine"
    incident.severity = severity
    incident.status = IncidentStatus.TRIAGED
    incident.triage_summary = f"[{mode_tag}] {summary}"
    incident.recommended_runbook = runbook
    _INCIDENTS[incident_id] = incident
    return incident


def execute_runbook(incident_id: str, approved: bool = False) -> Incident:
    incident = get_incident(incident_id)
    if not incident.recommended_runbook:
        raise ConflictError(f"Incident '{incident_id}' must be triaged before executing a runbook.")

    if incident.recommended_runbook.requires_approval and not approved:
        raise ForbiddenActionError(
            f"Runbook '{incident.recommended_runbook.runbook_id}' requires operator approval (approved=true)."
        )

    incident.status = IncidentStatus.RESOLVED
    _INCIDENTS[incident_id] = incident
    return incident