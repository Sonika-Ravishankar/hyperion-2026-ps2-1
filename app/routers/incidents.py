from fastapi import APIRouter, Depends, Query

from app.core.config import Settings, get_settings
from app.schemas import Incident, IncidentCreate
from app.store import create_incident, execute_runbook, get_incident, list_incidents, triage_incident

router = APIRouter(prefix="/incidents", tags=["Incidents & Runbooks"])


@router.get("", response_model=list[Incident])
def get_all_incidents() -> list[Incident]:
    return list_incidents()


@router.post("", response_model=Incident, status_code=201)
def add_incident(payload: IncidentCreate) -> Incident:
    return create_incident(payload)


@router.get("/{incident_id}", response_model=Incident)
def read_incident(incident_id: str) -> Incident:
    return get_incident(incident_id)


@router.post("/{incident_id}/triage", response_model=Incident)
def run_triage(
    incident_id: str,
    settings: Settings = Depends(get_settings),
) -> Incident:
    use_mock = getattr(settings, "use_mock_ai", True)
    return triage_incident(incident_id, use_mock_ai=bool(use_mock))


@router.post("/{incident_id}/runbook/execute", response_model=Incident)
def run_suggested_runbook(
    incident_id: str,
    approved: bool = Query(default=False),
) -> Incident:
    return execute_runbook(incident_id, approved=approved)