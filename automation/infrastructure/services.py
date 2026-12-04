
# FIXORA - Simulated Service Registry

SERVICES = {
    "payment-api": {
        "name": "Payment API",
        "status": "healthy",
        "response_time_ms": 120
    },
    "database": {
        "name": "Database",
        "status": "healthy",
        "connections_available": True
    },
    "cpu-monitor": {
        "name": "CPU Monitor",
        "status": "healthy",
        "cpu_usage": 25
    }
}
