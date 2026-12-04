
from automation.investigation.health_checker import investigate_health
from automation.investigation.log_collector import collect_logs
from automation.investigation.database_checker import check_database_connections
from automation.investigation.cpu_monitor import check_cpu_usage


def investigate_incident(service: str):

    health = investigate_health(service)
    logs = collect_logs(service)
    database = check_database_connections()
    cpu = check_cpu_usage()

    findings = []

    if not health["evidence"]["healthy"]:
        findings.append("Service health check failed")

    if service == "database" and not database["connected"]:
        findings.append("Database connection failure detected")

    if service == "cpu-monitor" and cpu["status"] == "critical":
        findings.append("Critical CPU utilization detected")

    if logs["total_logs"] == 0:
        findings.append("No investigation logs available")

    return {
        "incident_service": service,
        "investigation_complete": True,
        "evidence": {
            "health": health,
            "logs": logs,
            "database": database,
            "cpu": cpu
        },
        "findings": findings,
        "diagnosis": "issue_detected" if findings else "no_issue_detected"
    }
