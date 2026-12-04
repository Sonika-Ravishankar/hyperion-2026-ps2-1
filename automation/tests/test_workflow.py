import time
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient

from automation.main import app
from automation.infrastructure.services import SERVICES
from automation.infrastructure.logs import SYSTEM_LOGS
from automation.approval.approval_manager import APPROVALS
from automation.remediation.executor import EXECUTION_RECORDS


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_system():

    SERVICES["payment-api"].update({
        "status": "healthy",
        "response_time_ms": 120
    })

    SERVICES["database"].update({
        "status": "healthy",
        "connections_available": True
    })

    SERVICES["cpu-monitor"].update({
        "status": "healthy",
        "cpu_usage": 25
    })

    SYSTEM_LOGS.clear()
    APPROVALS.clear()
    EXECUTION_RECORDS.clear()


def test_home_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["project"] == "FIXORA"


def test_payment_api_outage():
    response = client.post("/simulate/payment-api/outage")

    assert response.status_code == 200
    assert response.json()["status"] == "down"


def test_investigation_detects_outage():
    client.post("/simulate/payment-api/outage")

    response = client.get("/investigate/payment-api")

    assert response.status_code == 200
    assert response.json()["diagnosis"] == "issue_detected"


def test_complete_remediation_workflow():

    # 1. Simulate an incident
    failure = client.post("/simulate/payment-api/outage")
    assert failure.status_code == 200

    # 2. Investigate
    investigation = client.get("/investigate/payment-api")
    assert investigation.status_code == 200
    assert investigation.json()["diagnosis"] == "issue_detected"

    # 3. Request human approval
    approval_response = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-001"
        }
    )

    assert approval_response.status_code == 200

    approval_id = approval_response.json()["approval_id"]

    # 4. Approve action
    decision = client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    assert decision.status_code == 200
    assert decision.json()["status"] == "approved"

    # 5. Execute remediation
    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {}
        }
    )

    assert execution.status_code == 200
    assert execution.json()["status"] == "completed"

    # 6. Independently verify recovery
    verification = client.post(
        f"/remediation/verify/{approval_id}"
    )

    assert verification.status_code == 200
    assert verification.json()["verification_status"] == "recovered"


def test_unapproved_action_cannot_execute():

    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-002"
        }
    )

    approval_id = approval.json()["approval_id"]

    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {}
        }
    )

    assert execution.status_code == 403


def test_invalid_action_is_rejected():

    response = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "delete_database",
            "incident_id": "INC-003"
        }
    )

    assert response.status_code == 400


def test_rejected_approval_cannot_execute():

    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-004"
        }
    )

    approval_id = approval.json()["approval_id"]

    client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": False,
            "approver": "test-admin"
        }
    )

    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {}
        }
    )

    assert execution.status_code == 403

def test_duplicate_execution_is_blocked():

    # Simulate payment API failure
    client.post("/simulate/payment-api/outage")

    # Request approval
    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-DUPLICATE"
        }
    )

    approval_id = approval.json()["approval_id"]

    # Approve
    client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    payload = {
        "approval_id": approval_id,
        "action_name": "restart_payment_api",
        "parameters": {}
    }

    # First execution should succeed
    first = client.post(
        "/remediation/execute",
        json=payload
    )

    assert first.status_code == 200

    # Second execution must be blocked
    second = client.post(
        "/remediation/execute",
        json=payload
    )

    assert second.status_code == 400
    assert "Duplicate execution" in second.json()["detail"]

def test_duplicate_execution_is_blocked():

    # Simulate payment API failure
    client.post("/simulate/payment-api/outage")

    # Request approval
    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-DUPLICATE"
        }
    )

    approval_id = approval.json()["approval_id"]

    # Approve
    client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    payload = {
        "approval_id": approval_id,
        "action_name": "restart_payment_api",
        "parameters": {}
    }

    # First execution should succeed
    first = client.post(
        "/remediation/execute",
        json=payload
    )

    assert first.status_code == 200

    # Second execution must be blocked
    second = client.post(
        "/remediation/execute",
        json=payload
    )

    assert second.status_code == 400
    assert "Duplicate execution" in second.json()["detail"]


import pytest
from fastapi.testclient import TestClient

from automation.main import app
from automation.infrastructure.services import SERVICES
from automation.infrastructure.logs import SYSTEM_LOGS
from automation.approval.approval_manager import APPROVALS
from automation.remediation.executor import EXECUTION_RECORDS


client = TestClient(app)


# Reset the simulated environment before every test
@pytest.fixture(autouse=True)
def reset_system():

    SERVICES["payment-api"].update({
        "status": "healthy",
        "response_time_ms": 120
    })

    SERVICES["database"].update({
        "status": "healthy",
        "connections_available": True
    })

    SERVICES["cpu-monitor"].update({
        "status": "healthy",
        "cpu_usage": 25
    })

    SYSTEM_LOGS.clear()
    APPROVALS.clear()
    EXECUTION_RECORDS.clear()


# ---------------------------------
# TEST 1: Home endpoint
# ---------------------------------

def test_home_endpoint():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "FIXORA"


# ---------------------------------
# TEST 2: Payment API failure
# ---------------------------------

def test_payment_api_outage():

    response = client.post(
        "/simulate/payment-api/outage"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "down"


# ---------------------------------
# TEST 3: Incident investigation
# ---------------------------------

def test_investigation_detects_outage():

    client.post(
        "/simulate/payment-api/outage"
    )

    response = client.get(
        "/investigate/payment-api"
    )

    assert response.status_code == 200
    assert response.json()["diagnosis"] == "issue_detected"


# ---------------------------------
# TEST 4: Complete remediation workflow
# ---------------------------------

def test_complete_remediation_workflow():

    # Step 1: Simulate an incident
    failure = client.post(
        "/simulate/payment-api/outage"
    )

    assert failure.status_code == 200

    # Step 2: Investigate incident
    investigation = client.get(
        "/investigate/payment-api"
    )

    assert investigation.status_code == 200
    assert investigation.json()["diagnosis"] == "issue_detected"

    # Step 3: Request human approval
    approval_response = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-001"
        }
    )

    assert approval_response.status_code == 200

    approval_id = approval_response.json()["approval_id"]

    # Step 4: Approve remediation
    decision = client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    assert decision.status_code == 200
    assert decision.json()["status"] == "approved"

    # Step 5: Execute remediation
    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {}
        }
    )

    assert execution.status_code == 200
    assert execution.json()["status"] == "completed"

    # Step 6: Independently verify recovery
    verification = client.post(
        f"/remediation/verify/{approval_id}"
    )

    assert verification.status_code == 200
    assert verification.json()["verification_status"] == "recovered"


# ---------------------------------
# TEST 5: Unapproved action blocked
# ---------------------------------

def test_unapproved_action_cannot_execute():

    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-002"
        }
    )

    approval_id = approval.json()["approval_id"]

    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {}
        }
    )

    assert execution.status_code == 403


# ---------------------------------
# TEST 6: Invalid action rejected
# ---------------------------------

def test_invalid_action_is_rejected():

    response = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "delete_database",
            "incident_id": "INC-003"
        }
    )

    assert response.status_code == 400


# ---------------------------------
# TEST 7: Rejected approval blocked
# ---------------------------------

def test_rejected_approval_cannot_execute():

    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-004"
        }
    )

    approval_id = approval.json()["approval_id"]

    # Reject the approval
    decision = client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": False,
            "approver": "test-admin"
        }
    )

    assert decision.status_code == 200
    assert decision.json()["status"] == "rejected"

    # Attempt execution
    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {}
        }
    )

    assert execution.status_code == 403


# ---------------------------------
# TEST 8: Duplicate execution blocked
# ---------------------------------

def test_duplicate_execution_is_blocked():

    # Step 1: Simulate payment API failure
    client.post(
        "/simulate/payment-api/outage"
    )

    # Step 2: Request approval
    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-DUPLICATE"
        }
    )

    assert approval.status_code == 200

    approval_id = approval.json()["approval_id"]

    # Step 3: Approve action
    decision = client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    assert decision.status_code == 200

    # Prepare execution request
    payload = {
        "approval_id": approval_id,
        "action_name": "restart_payment_api",
        "parameters": {}
    }

    # Step 4: First execution should succeed
    first = client.post(
        "/remediation/execute",
        json=payload
    )

    assert first.status_code == 200
    assert first.json()["status"] == "completed"

    # Step 5: Second execution must be blocked
    second = client.post(
        "/remediation/execute",
        json=payload
    )

    assert second.status_code == 400
    assert "Duplicate execution" in second.json()["detail"]

# ---------------------------------
# TEST 9: Failed recovery escalation
# ---------------------------------

def test_failed_recovery_triggers_escalation():

    # 1. Simulate payment API outage
    client.post(
        "/simulate/payment-api/outage"
    )

    # 2. Request approval
    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-FAILED-RECOVERY"
        }
    )

    approval_id = approval.json()["approval_id"]

    # 3. Approve remediation
    client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    # 4. Simulate an execution that reports success
    # but does not actually recover the service.
    with patch.dict(
        "automation.remediation.executor.ACTION_HANDLERS",
        {
            "restart_payment_api": lambda: {
                "status": "completed"
            }
        }
    ):

        execution = client.post(
            "/remediation/execute",
            json={
                "approval_id": approval_id,
                "action_name": "restart_payment_api",
                "parameters": {}
            }
        )

    assert execution.status_code == 200

    # 5. Independently verify actual service health
    verification = client.post(
        f"/remediation/verify/{approval_id}"
    )

    assert verification.status_code == 200

    result = verification.json()

    assert result["verification_status"] == "escalation_required"
    assert result["healthy"] is False
    assert result["escalation"]["required"] is True
    assert result["escalation"]["status"] == "pending_human_intervention"

# ---------------------------------
# TEST 10: Missing diagnostic evidence
# ---------------------------------

def test_missing_diagnostic_evidence():

    # Simulate a payment API outage
    client.post(
        "/simulate/payment-api/outage"
    )

    # Simulate unavailable logs
    with patch(
        "automation.investigation.diagnostic_engine.collect_logs",
        return_value={
            "tool": "log_collector",
            "service": "payment-api",
            "total_logs": 0,
            "logs": []
        }
    ):

        response = client.get(
            "/investigate/payment-api"
        )

    assert response.status_code == 200

    result = response.json()

    assert result["investigation_complete"] is False
    assert result["diagnosis"] == "insufficient_evidence"
    assert len(result["missing_evidence"]) > 0
    assert result["remediation_recommended"] is False

# ---------------------------------
# TEST 11: Unexpected parameters rejected
# ---------------------------------

def test_unexpected_remediation_parameters_rejected():

    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-INVALID-PARAM"
        }
    )

    approval_id = approval.json()["approval_id"]

    client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    execution = client.post(
        "/remediation/execute",
        json={
            "approval_id": approval_id,
            "action_name": "restart_payment_api",
            "parameters": {
                "unexpected_command": "delete_everything"
            }
        }
    )

    assert execution.status_code == 400
    assert "Unexpected parameters" in execution.json()["detail"]


# ---------------------------------
# TEST 12: Non-dictionary parameters rejected
# ---------------------------------

def test_non_dictionary_parameters_rejected():

    response = client.post(
        "/remediation/execute",
        json={
            "approval_id": "fake-approval",
            "action_name": "restart_payment_api",
            "parameters": ["invalid", "parameters"]
        }
    )

    # FastAPI/Pydantic rejects this request before execution.
    assert response.status_code == 422

# ---------------------------------
# TEST 13: Investigation tool unavailable
# ---------------------------------

def test_unavailable_health_tool_handled_safely():

    # Simulate payment API outage
    client.post(
        "/simulate/payment-api/outage"
    )

    # Simulate an unavailable health-check tool
    with patch(
        "automation.investigation.diagnostic_engine.investigate_health",
        side_effect=RuntimeError("Health tool unavailable")
    ):

        response = client.get(
            "/investigate/payment-api"
        )

    assert response.status_code == 200

    result = response.json()

    assert result["investigation_complete"] is False
    assert result["diagnosis"] == "insufficient_evidence"
    assert result["remediation_recommended"] is False
    assert "Service health investigation failed" in result["missing_evidence"]

# ---------------------------------
# TEST 14: Remediation execution timeout
# ---------------------------------

def test_remediation_execution_timeout():

    # 1. Request approval
    approval = client.post(
        "/remediation/request-approval",
        json={
            "action_name": "restart_payment_api",
            "incident_id": "INC-TIMEOUT"
        }
    )

    approval_id = approval.json()["approval_id"]

    # 2. Approve remediation
    client.post(
        f"/remediation/approval/{approval_id}",
        json={
            "approved": True,
            "approver": "test-admin"
        }
    )

    # 3. Replace handler with a slow operation
    with patch(
        "automation.remediation.executor.ACTION_HANDLERS",
        {
            "restart_payment_api": lambda: time.sleep(5)
        }
    ):

        response = client.post(
            "/remediation/execute",
            json={
                "approval_id": approval_id,
                "action_name": "restart_payment_api",
                "parameters": {}
            }
        )

    # 4. Verify timeout response
    assert response.status_code == 500

    # 5. Verify execution record
    record = EXECUTION_RECORDS[approval_id]

    assert record["status"] == "failed"
    assert record["failure_reason"] == "execution_timeout"
