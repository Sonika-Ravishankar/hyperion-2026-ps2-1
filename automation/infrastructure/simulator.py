
# FIXORA - IT Infrastructure Failure Simulator

from automation.infrastructure.services import SERVICES
from automation.infrastructure.logs import add_log


def simulate_failure(service, failure_type):

    if service not in SERVICES:
        raise ValueError("Unknown service")

    if service == "payment-api" and failure_type == "outage":
        SERVICES[service]["status"] = "down"
        add_log(service, "ERROR", "Payment API is unavailable")

    elif service == "database" and failure_type == "connection":
        SERVICES[service]["connections_available"] = False
        SERVICES[service]["status"] = "down"
        add_log(service, "ERROR", "Database connection failed")

    elif service == "cpu-monitor" and failure_type == "high_cpu":
        SERVICES[service]["cpu_usage"] = 96
        SERVICES[service]["status"] = "degraded"
        add_log(service, "WARNING", "CPU utilization reached 96%")

    else:
        raise ValueError("Invalid failure type for this service")

    return {
        "service": service,
        "failure": failure_type,
        "status": SERVICES[service]["status"]
    }


def recover_service(service):

    if service not in SERVICES:
        raise ValueError("Unknown service")

    if service == "payment-api":
        SERVICES[service]["status"] = "healthy"
        SERVICES[service]["response_time_ms"] = 120

    elif service == "database":
        SERVICES[service]["connections_available"] = True
        SERVICES[service]["status"] = "healthy"

    elif service == "cpu-monitor":
        SERVICES[service]["cpu_usage"] = 25
        SERVICES[service]["status"] = "healthy"

    add_log(service, "INFO", "Simulated service recovery initiated")

    return {
        "service": service,
        "status": SERVICES[service]["status"]
    }
