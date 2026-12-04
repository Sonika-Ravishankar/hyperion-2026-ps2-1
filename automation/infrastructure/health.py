
# FIXORA - Service Health Checks

from automation.infrastructure.services import SERVICES


def check_service_health(service):

    if service not in SERVICES:
        return {
            "service": service,
            "status": "unknown",
            "healthy": False
        }

    data = SERVICES[service]

    if service == "database":
        healthy = data["connections_available"]

    elif service == "cpu-monitor":
        healthy = data["cpu_usage"] < 80

    else:
        healthy = data["status"] == "healthy"

    return {
        "service": service,
        "status": data["status"],
        "healthy": healthy,
        "details": data
    }


def check_all_services():

    return {
        service: check_service_health(service)
        for service in SERVICES
    }
