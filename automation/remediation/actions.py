
# FIXORA - Safe Simulated Remediation Actions

from automation.infrastructure.simulator import recover_service


def restart_payment_api():
    return recover_service("payment-api")


def restore_database_connection():
    return recover_service("database")


def reduce_cpu_load():
    return recover_service("cpu-monitor")


ACTION_HANDLERS = {
    "restart_payment_api": restart_payment_api,
    "restore_database_connection": restore_database_connection,
    "reduce_cpu_load": reduce_cpu_load
}
