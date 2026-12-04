
from automation.investigation.health_checker import investigate_health
from automation.investigation.log_collector import collect_logs
from automation.investigation.database_checker import check_database_connections
from automation.investigation.cpu_monitor import check_cpu_usage


ALLOWED_SERVICES = [
    "payment-api",
    "database",
    "cpu-monitor"
]


def investigate_incident(service: str):

    # 1. Validate service
    if service not in ALLOWED_SERVICES:
        raise ValueError("Unknown service")

    evidence = {}
    findings = []
    missing_evidence = []
    health_data = {}

    # ---------------------------------
    # 2. Health investigation
    # ---------------------------------

    try:
        health = investigate_health(service)
        evidence["health"] = health

        health_data = health.get("evidence", {})

        if (
            not isinstance(health_data, dict)
            or not isinstance(health_data.get("healthy"), bool)
        ):
            missing_evidence.append(
                "Service health evidence"
            )

    except Exception as error:

        health_data = {}

        evidence["health"] = {
            "tool": "health_checker",
            "status": "unavailable",
            "error": str(error)
        }

        missing_evidence.append(
            "Service health investigation failed"
        )

    # ---------------------------------
    # 3. Log investigation
    # ---------------------------------

    try:
        logs = collect_logs(service)
        evidence["logs"] = logs

        if (
            not isinstance(logs, dict)
            or not isinstance(logs.get("logs"), list)
            or not isinstance(logs.get("total_logs"), int)
        ):
            missing_evidence.append(
                "Valid service logs"
            )

        elif logs["total_logs"] == 0:
            missing_evidence.append(
                "Service logs are unavailable"
            )

    except Exception as error:

        evidence["logs"] = {
            "tool": "log_collector",
            "status": "unavailable",
            "error": str(error)
        }

        missing_evidence.append(
            "Log collection failed"
        )

    # ---------------------------------
    # 4. Database investigation
    # ---------------------------------

    if service == "database":

        try:
            database = check_database_connections()

            evidence["database"] = database

            if (
                not isinstance(database, dict)
                or not isinstance(database.get("connected"), bool)
            ):
                missing_evidence.append(
                    "Database connection evidence"
                )

        except Exception as error:

            evidence["database"] = {
                "tool": "database_checker",
                "status": "unavailable",
                "error": str(error)
            }

            missing_evidence.append(
                "Database investigation failed"
            )

    # ---------------------------------
    # 5. CPU investigation
    # ---------------------------------

    if service == "cpu-monitor":

        try:
            cpu = check_cpu_usage()

            evidence["cpu"] = cpu

            if (
                not isinstance(cpu, dict)
                or not isinstance(cpu.get("cpu_usage"), (int, float))
                or isinstance(cpu.get("cpu_usage"), bool)
            ):
                missing_evidence.append(
                    "CPU utilization evidence"
                )

        except Exception as error:

            evidence["cpu"] = {
                "tool": "cpu_monitor",
                "status": "unavailable",
                "error": str(error)
            }

            missing_evidence.append(
                "CPU investigation failed"
            )

    # ---------------------------------
    # 6. Check evidence completeness
    # ---------------------------------

    if missing_evidence:

        return {
            "incident_service": service,
            "investigation_complete": False,
            "diagnosis": "insufficient_evidence",
            "findings": [],
            "missing_evidence": missing_evidence,
            "evidence": evidence,
            "remediation_recommended": False
        }

    # ---------------------------------
    # 7. Analyze evidence
    # ---------------------------------

    if not health_data["healthy"]:
        findings.append(
            "Service health check failed"
        )

    if service == "database":

        if not evidence["database"]["connected"]:
            findings.append(
                "Database connection failure detected"
            )

    if service == "cpu-monitor":

        cpu_usage = evidence["cpu"]["cpu_usage"]

        if cpu_usage >= 90:
            findings.append(
                "Critical CPU utilization detected"
            )

        elif cpu_usage >= 80:
            findings.append(
                "High CPU utilization detected"
            )

    if service == "payment-api":

        if health_data.get("status") == "down":
            findings.append(
                "Payment API is unavailable"
            )

    # ---------------------------------
    # 8. Final diagnosis
    # ---------------------------------

    diagnosis = (
        "issue_detected"
        if findings
        else "no_issue_detected"
    )

    return {
        "incident_service": service,
        "investigation_complete": True,
        "diagnosis": diagnosis,
        "findings": findings,
        "missing_evidence": [],
        "evidence": evidence,
        "remediation_recommended": bool(findings)
    }
