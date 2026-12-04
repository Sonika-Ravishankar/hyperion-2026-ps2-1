
# FIXORA - Human Approval Manager

from datetime import datetime, timezone
from uuid import uuid4

APPROVALS = {}


def create_approval(action_name, incident_id):
    approval_id = str(uuid4())

    approval = {
        "approval_id": approval_id,
        "incident_id": incident_id,
        "action": action_name,
        "status": "pending",
        "requested_at": datetime.now(timezone.utc).isoformat(),
        "approved_by": None,
        "approved_at": None
    }

    APPROVALS[approval_id] = approval
    return approval


def decide_approval(approval_id, approved, approver):
    record = APPROVALS.get(approval_id)

    if record is None:
        raise ValueError("Approval request not found")

    if record["status"] != "pending":
        raise ValueError("Approval already decided")

    if not isinstance(approved, bool):
        raise ValueError("Approval decision must be boolean")

    if not isinstance(approver, str) or not approver.strip():
        raise ValueError("Approver identity is required")

    record["status"] = "approved" if approved else "rejected"
    record["approved_by"] = approver.strip()
    record["approved_at"] = datetime.now(timezone.utc).isoformat()

    return record


def get_approval(approval_id):
    return APPROVALS.get(approval_id)
