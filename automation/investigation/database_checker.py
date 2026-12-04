
from automation.infrastructure.services import SERVICES


def check_database_connections():
    database = SERVICES["database"]

    return {
        "tool": "database_checker",
        "connected": database["connections_available"],
        "status": database["status"]
    }
