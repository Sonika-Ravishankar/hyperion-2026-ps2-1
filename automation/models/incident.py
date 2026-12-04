
from datetime import datetime, timezone
from uuid import uuid4


INCIDENTS = {}


def create_incident(service, investigation):

    incident_id = str(uuid4())

    diagnosis = investigation["diagnosis"]

    if diagnosis == "issue_detected":
        status = "awaiting_approval"

    elif diagnosis == "insufficient_evidence":
        status = "insufficient_evidence"

    else:
        status = "no_issue_detected"

    incident = {
        "incident_id": incident_id,
        "service": service,
        "status": status,
        "diagnosis": diagnosis,
        "investigation": investigation,
        "approval_id": None,
        "execution": None,
        "verification": None,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    INCIDENTS[incident_id] = incident

    return incident


def get_incident(incident_id):
    return INCIDENTS.get(incident_id)


def update_incident(incident_id, updates):

    incident = get_incident(incident_id)

    if incident is None:
        raise ValueError("Incident not found")

    incident.update(updates)

    incident["updated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    return incident


def list_incidents():
    return list(INCIDENTS.values())
