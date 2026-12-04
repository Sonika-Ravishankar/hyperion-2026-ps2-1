
from datetime import datetime, timezone
from threading import Lock
from concurrent.futures import ThreadPoolExecutor, TimeoutError

from automation.remediation.validator import validate_action
from automation.remediation.actions import ACTION_HANDLERS
from automation.approval.approval_manager import get_approval
from automation.infrastructure.logs import add_log


EXECUTION_RECORDS = {}
EXECUTION_LOCK = Lock()

# Maximum time allowed for one remediation action
ACTION_TIMEOUT_SECONDS = 3


def execute_action(approval_id, action_name, parameters):

    # 1. Verify approval
    approval = get_approval(approval_id)

    if approval is None:
        raise ValueError("Approval record not found")

    if approval["status"] != "approved":
        raise PermissionError("Human approval is required")

    if approval["action"] != action_name:
        raise PermissionError(
            "Approved action does not match request"
        )

    # 2. Validate parameters
    valid, message = validate_action(
        action_name,
        parameters
    )

    if not valid:
        raise ValueError(message)

    # 3. Find registered handler
    handler = ACTION_HANDLERS.get(action_name)

    if handler is None:
        raise ValueError("No registered execution handler")

    # 4. Reserve execution ID atomically
    with EXECUTION_LOCK:

        if approval_id in EXECUTION_RECORDS:
            raise ValueError(
                "Duplicate execution request blocked"
            )

        record = {
            "approval_id": approval_id,
            "action": action_name,
            "status": "executing",
            "started_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        EXECUTION_RECORDS[approval_id] = record

    # 5. Execute with a timeout
    executor = ThreadPoolExecutor(max_workers=1)

    future = executor.submit(handler)

    try:

        result = future.result(
            timeout=ACTION_TIMEOUT_SECONDS
        )

        record["status"] = "completed"
        record["result"] = result

        add_log(
            "fixora",
            "INFO",
            f"Remediation executed: {action_name}"
        )

        return record

    except TimeoutError:

        # Request cancellation if the task has not started.
        # A running Python thread cannot be forcibly stopped.
        future.cancel()

        record["status"] = "failed"
        record["error"] = (
            f"Execution exceeded {ACTION_TIMEOUT_SECONDS} seconds"
        )
        record["failure_reason"] = "execution_timeout"

        add_log(
            "fixora",
            "ERROR",
            f"Remediation timed out: {action_name}"
        )

        raise TimeoutError(
            "Remediation execution timed out"
        )

    except Exception as error:

        record["status"] = "failed"
        record["error"] = str(error)
        record["failure_reason"] = "execution_error"

        add_log(
            "fixora",
            "ERROR",
            f"Remediation failed: {action_name}"
        )

        raise

    finally:

        record["finished_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        # Do not wait for a timed-out running task.
        executor.shutdown(
            wait=False,
            cancel_futures=True
        )
