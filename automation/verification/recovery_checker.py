
from datetime import datetime, timezone

from automation.approval.approval_manager import get_approval
from automation.remediation.registry import get_action
from automation.infrastructure.health import check_service_health
from automation.infrastructure.logs import add_log


def verify_recovery(approval_id: str):

    # 1. Retrieve approval record
    approval = get_approval(approval_id)

    if approval is None:
        raise ValueError("Approval record not found")

    # 2. Identify the approved action
    action = get_action(approval["action"])

    if action is None:
        raise ValueError("Approved action not found")

    service = action["service"]

    # 3. Independently check actual service health
    health = check_service_health(service)

    recovered = health["healthy"] is True

    # 4. Build verification result
    result = {
        "approval_id": approval_id,
        "service": service,
        "verification_status": (
            "recovered" if recovered
            else "escalation_required"
        ),
        "healthy": recovered,
        "health_evidence": health,
        "verified_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    # 5. Record outcome
    if recovered:

        add_log(
            "fixora",
            "INFO",
            f"Recovery verified successfully for {service}"
        )

    else:

        add_log(
            "fixora",
            "ERROR",
            f"Recovery failed for {service}. "
            "Incident requires human intervention."
        )

        result["escalation"] = {
            "required": True,
            "reason": "Service remains unhealthy after remediation",
            "status": "pending_human_intervention"
        }

    return result
