
# FIXORA - Simulated System Logs

from datetime import datetime, timezone

SYSTEM_LOGS = []


def add_log(service, level, message):
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": service,
        "level": level,
        "message": message
    }

    SYSTEM_LOGS.append(log_entry)
    return log_entry


def get_logs(service=None):
    if service:
        return [
            log for log in SYSTEM_LOGS
            if log["service"] == service
        ]

    return SYSTEM_LOGS
