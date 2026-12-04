from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200


def test_missing_incident_returns_404():
    response = client.get("/api/v1/incidents/INC-DOES-NOT-EXIST")
    assert response.status_code == 404


def test_execute_before_triage_returns_409():
    create_res = client.post(
        "/api/v1/incidents",
        json={
            "title": "API gateway 502 spike",
            "description": "Upstream timeouts on gateway pods",
            "source": "prometheus",
            "severity": "high",
        },
    )
    assert create_res.status_code == 201
    incident_id = create_res.json()["id"]

    res = client.post(f"/api/v1/incidents/{incident_id}/runbook/execute?approved=false")
    assert res.status_code == 409


def test_incident_triage_and_approval_flow():
    create_res = client.post(
        "/api/v1/incidents",
        json={
            "title": "Postgres connection pool warning",
            "description": "Connection pool nearing max limit on primary db",
            "source": "datadog",
            "severity": "critical",
        },
    )
    assert create_res.status_code == 201
    incident = create_res.json()
    incident_id = incident["id"]
    assert incident["status"] == "open"

    # Triage assigns DB runbook requiring approval
    triage_res = client.post(f"/api/v1/incidents/{incident_id}/triage")
    assert triage_res.status_code == 200
    triaged = triage_res.json()
    assert triaged["status"] == "triaged"
    assert triaged["recommended_runbook"]["runbook_id"] == "RB-DB-POOL"
    assert triaged["recommended_runbook"]["requires_approval"] is True

    # Blocked when approved=false
    blocked_res = client.post(f"/api/v1/incidents/{incident_id}/runbook/execute?approved=false")
    assert blocked_res.status_code == 403

    # Succeeds when approved=true
    approved_res = client.post(f"/api/v1/incidents/{incident_id}/runbook/execute?approved=true")
    assert approved_res.status_code == 200
    assert approved_res.json()["status"] == "resolved"