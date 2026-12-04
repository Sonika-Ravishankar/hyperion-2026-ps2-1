
from automation.infrastructure.services import SERVICES


def check_cpu_usage():
    usage = SERVICES["cpu-monitor"]["cpu_usage"]

    return {
        "tool": "cpu_monitor",
        "cpu_usage": usage,
        "status": "critical" if usage >= 90
                  else "warning" if usage >= 80
                  else "normal"
    }
