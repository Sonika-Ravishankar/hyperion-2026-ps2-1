
# FIXORA - Approved Remediation Registry

APPROVED_ACTIONS = {
    "restart_payment_api": {
        "service": "payment-api",
        "description": "Restart the simulated payment API",
        "required_parameters": []
    },
    "restore_database_connection": {
        "service": "database",
        "description": "Restore the simulated database connection",
        "required_parameters": []
    },
    "reduce_cpu_load": {
        "service": "cpu-monitor",
        "description": "Reduce simulated CPU utilization",
        "required_parameters": []
    }
}


def get_approved_actions():
    return APPROVED_ACTIONS


def get_action(action_name):
    return APPROVED_ACTIONS.get(action_name)
