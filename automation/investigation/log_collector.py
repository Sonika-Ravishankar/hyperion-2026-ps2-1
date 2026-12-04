
from automation.infrastructure.logs import get_logs


def collect_logs(service: str):
    logs = get_logs(service)

    return {
        "tool": "log_collector",
        "service": service,
        "total_logs": len(logs),
        "logs": logs[-20:]
    }
