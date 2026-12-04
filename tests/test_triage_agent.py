from types import SimpleNamespace
from unittest.mock import patch

from app.ai.orchestrator import triage_incident
from app.ai.schemas import (
    IncidentCategory,
    IncidentInput,
    IncidentStatus,
    SeverityLevel,
)


def test_default_incident_escalates_with_human_approval():
    inc = IncidentInput(
        incident_id="INC-201",
        title="High CPU usage",
        description="Worker nodes hitting 95% CPU for 10 minutes",
    )
    report = triage_incident(inc)

    assert report.incident_id == "INC-201"
    assert report.status == IncidentStatus.ESCALATE_TO_HUMAN
    assert report.requires_human_approval is True


def test_safe_low_severity_incident_is_ready_without_approval():
    safe_doc = SimpleNamespace(
        runbook_id="RB-APP-004",
        title="Stale Cache and Expired Keys",
        category=IncidentCategory.APPLICATION,
        investigation_steps=["Check cache hit ratio and eviction metrics."],
        recommended_actions=["Clear expired cache keys and warm frequently accessed entries."],
    )
    safe_inc = SimpleNamespace(
        incident_id="INC-202",
        title="Cache drift",
        description="Expired keys lingering in cache",
        category=IncidentCategory.APPLICATION,
        severity=SeverityLevel.LOW,
        symptoms=[],
    )

    with patch("app.ai.orchestrator.retrieve_runbooks", return_value=[safe_doc]):
        report = triage_incident(safe_inc)

    assert report.status == IncidentStatus.READY_FOR_REMEDIATION
    assert report.requires_human_approval is False
    assert len(report.hypotheses) >= 1


def test_risky_action_escalates_even_on_low_severity():
    risky_doc = SimpleNamespace(
        runbook_id="RB-APP-003",
        title="Application Memory Spike",
        category=IncidentCategory.APPLICATION,
        investigation_steps=["Check container memory usage trend."],
        recommended_actions=["Request human approval to restart stuck worker pool."],
    )
    inc = SimpleNamespace(
        incident_id="INC-203",
        title="Worker memory leak",
        description="Memory slowly climbing on one worker",
        category=IncidentCategory.APPLICATION,
        severity=SeverityLevel.LOW,
        symptoms=[],
    )

    with patch("app.ai.orchestrator.retrieve_runbooks", return_value=[risky_doc]):
        report = triage_incident(inc)

    assert report.status == IncidentStatus.ESCALATE_TO_HUMAN
    assert report.requires_human_approval is True


def test_top_k_zero_returns_empty_runbooks_and_escalates():
    inc = IncidentInput(
        incident_id="INC-204",
        title="Unknown timeout",
        description="Requests timing out intermittently",
    )
    report = triage_incident(inc, top_k=0)

    assert report.cited_runbooks == []
    assert report.status == IncidentStatus.ESCALATE_TO_HUMAN
    assert report.requires_human_approval is True


def test_infra_cpu_runbook_and_symptom_autofill():
    incident = IncidentInput(
        incident_id="INC-401",
        title="High CPU usage and worker queue backlog",
        description="Worker pods are hitting CPU throttling during peak traffic.",
        symptoms=[],
    )
    report = triage_incident(incident)

    assert any(rb.runbook_id == "RB-INFRA-007" for rb in report.cited_runbooks)
    assert len(report.symptoms) > 0


def test_explicit_symptoms_are_preserved():
    incident = IncidentInput(
        incident_id="INC-402",
        title="High CPU usage and worker queue backlog",
        description="Worker pods are hitting CPU throttling during peak traffic.",
        symptoms=["custom symptom"],
    )
    report = triage_incident(incident)

    assert report.symptoms == ["custom symptom"]


def test_insufficient_evidence_sets_needs_more_data():
    incident = IncidentInput(
        incident_id="INC-403",
        title="Single line alert only",
        description="",
    )
    report = triage_incident(incident)

    assert report.insufficient_evidence is True
    assert report.status == IncidentStatus.NEEDS_MORE_DATA


def test_symptom_extracted_from_logs_when_empty():
    incident = IncidentInput(
        incident_id="INC-404",
        title="Worker pod alert",
        description="Pods slowing down",
        symptoms=[],
        logs=["2026-12-04 ERROR container cpu throttling detected on worker-2"],
    )
    report = triage_incident(incident)

    assert len(report.symptoms) > 0