
from automation.infrastructure.health import check_service_health


def investigate_health(service: str):
    result = check_service_health(service)

    return {
        "tool": "health_checker",
        "evidence": result
    }
