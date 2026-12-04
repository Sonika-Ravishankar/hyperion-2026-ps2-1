
# FIXORA - Main Application
from automation.investigation.diagnostic_engine import investigate_incident
from fastapi import FastAPI, HTTPException

from automation.infrastructure.services import SERVICES
from automation.infrastructure.simulator import (
    simulate_failure,
    recover_service
)
from automation.infrastructure.health import (
    check_service_health,
    check_all_services
)
from automation.infrastructure.logs import get_logs


app = FastAPI(
    title="FIXORA Automation Engine",
    description="IT Incident Investigation and Remediation Platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "project": "FIXORA",
        "status": "operational",
        "module": "Automation and Integration Engine"
    }


@app.get("/health")
def health():
    return {
        "service": "FIXORA API",
        "status": "healthy"
    }


@app.get("/services")
def list_services():
    return SERVICES


@app.get("/services/health")
def all_service_health():
    return check_all_services()


@app.get("/services/{service}/health")
def service_health(service: str):

    result = check_service_health(service)

    if result["status"] == "unknown":
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )

    return result


@app.post("/simulate/{service}/{failure}")
def create_failure(service: str, failure: str):

    try:
        return simulate_failure(service, failure)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/recover/{service}")
def recover(service: str):

    try:
        return recover_service(service)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@app.get("/logs")
def application_logs(service: str = None):
    return get_logs(service)
@app.get("/investigate/{service}")
def investigate(service: str):

    allowed_services = [
        "payment-api",
        "database",
        "cpu-monitor"
    ]

    if service not in allowed_services:
        raise HTTPException(
            status_code=404,
            detail="Unknown service"
        )

    return investigate_incident(service)