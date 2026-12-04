from pydantic import BaseModel, Field


class RunbookDoc(BaseModel):
    runbook_id: str = Field(..., description="Unique runbook identifier.")
    title: str = Field(..., description="Short title of the runbook.")
    category: str = Field(..., description="Incident domain such as database, network, infrastructure, or application.")
    symptoms: list[str] = Field(default_factory=list, description="Symptoms this runbook helps investigate.")
    investigation_steps: list[str] = Field(default_factory=list, description="Safe read/check steps before remediation.")
    recommended_actions: list[str] = Field(default_factory=list, description="Actions requiring human approval.")


SAMPLE_RUNBOOKS: list[RunbookDoc] = [
    RunbookDoc(
        runbook_id="RB-DB-001",
        title="Database Connection Pool Exhaustion",
        category="database",
        symptoms=["502 bad gateway", "connection pool exhausted", "connection timeout", "too many connections"],
        investigation_steps=[
            "Check active database connection count and max_connections limit.",
            "Inspect slow queries or long-running transactions holding connections.",
        ],
        recommended_actions=[
            "Request human approval to increase connection pool size or restart stuck worker pool.",
        ],
    ),
    RunbookDoc(
        runbook_id="RB-NET-002",
        title="High Latency and Packet Drops",
        category="network",
        symptoms=["request timeout", "504 gateway timeout", "packet loss", "dns resolution failed"],
        investigation_steps=[
            "Verify load balancer target health checks and upstream service latency.",
            "Check recent firewall, routing, or DNS configuration changes.",
        ],
        recommended_actions=[
            "Request human approval to roll back recent network/routing change or fail over traffic.",
        ],
    ),
    RunbookDoc(
        runbook_id="RB-APP-003",
        title="Application Memory Spike or Crash Loop",
        category="application",
        symptoms=["oomkilled", "out of memory", "heap space", "crashloopbackoff", "unhandled exception"],
        investigation_steps=[
            "Check recent application deployment logs and error stack traces.",
            "Inspect container memory usage trend prior to restart.",
        ],
        recommended_actions=[
            "Request human approval to roll back the latest application release or raise memory limits.",
        ],
    ),
    RunbookDoc(
        runbook_id="RB-APP-004",
        title="Stale Cache and Expired Keys",
        category="application",
        symptoms=["cache miss spike", "stale response", "expired keys", "cache drift"],
        investigation_steps=[
            "Check cache hit ratio and eviction metrics.",
            "Inspect TTL settings on affected cache keys.",
        ],
        recommended_actions=[
            "Clear expired cache keys and warm frequently accessed entries.",
        ],
    ),
    RunbookDoc(
        runbook_id="RB-INFRA-005",
        title="Log Directory Disk Pressure",
        category="infrastructure",
        symptoms=["disk usage high", "log directory full", "no space left on device", "log buffer warning"],
        investigation_steps=[
            "Check disk usage percentage across mount points.",
            "Identify oversized log files in the log directory.",
        ],
        recommended_actions=[
            "Rotate old log files and compress archived logs.",
        ],
    ),
    RunbookDoc(
        runbook_id="RB-DB-006",
        title="Deadlock or Lock Contention Spike",
        category="database",
        symptoms=["deadlock detected", "lock wait timeout", "blocked queries", "transaction retry"],
        investigation_steps=[
            "Inspect active lock waits and blocking session IDs.",
            "Review recent query patterns causing contention.",
        ],
        recommended_actions=[
            "Request human approval to terminate blocking session or roll back offending query batch.",
        ],
    ),
    RunbookDoc(
        runbook_id="RB-INFRA-007",
        title="High CPU Throttling or Worker Saturation",
        category="infrastructure",
        symptoms=["cpu throttling", "high cpu usage", "thread pool saturated", "worker queue backlog"],
        investigation_steps=[
            "Check CPU utilization and throttling metrics across active nodes or pods.",
            "Inspect active worker threads and queued tasks.",
        ],
        recommended_actions=[
            "Request human approval to scale worker replicas or throttle non-critical background jobs.",
        ],
    ),
]