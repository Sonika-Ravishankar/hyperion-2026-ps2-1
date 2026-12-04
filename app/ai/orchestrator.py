from app.ai.retriever import retrieve_runbooks
from app.ai.schemas import (
    Hypothesis,
    IncidentInput,
    IncidentStatus,
    RunbookReference,
    SeverityLevel,
    ToolRequest,
    TriageReport,
)

RISKY_ACTION_KEYWORDS = (
    "human approval",
    "restart",
    "roll back",
    "rollback",
    "fail over",
    "failover",
    "delete",
    "drop",
    "kill",
    "terminate",
    "resize",
    "scale",
)


def _is_risky_triage(
    severity: SeverityLevel,
    category: str,
    matched_docs_count: int,
    recommended_actions: list[str],
) -> bool:
    """Return True if severity, uncertainty, or recommended actions require human sign-off."""
    if severity in (SeverityLevel.CRITICAL, SeverityLevel.HIGH):
        return True
    if str(category).lower() == "unknown" or matched_docs_count == 0:
        return True

    actions_blob = " ".join(recommended_actions).lower()
    return any(keyword in actions_blob for keyword in RISKY_ACTION_KEYWORDS)


def triage_incident(incident: IncidentInput, top_k: int = 2) -> TriageReport:
    """Produce a schema-validated TriageReport using retrieved runbooks and risk-aware approval."""
    matched_docs = retrieve_runbooks(incident, top_k=top_k)

    cited_runbooks: list[RunbookReference] = []
    hypotheses: list[Hypothesis] = []
    tool_requests: list[ToolRequest] = []
    recommended_actions: list[str] = []

    raw_symptoms = getattr(incident, "symptoms", None) or []
    symptoms = [str(s).strip() for s in raw_symptoms if str(s).strip()]

    confirmed_evidence = [
        str(part)
        for part in [
            getattr(incident, "title", None),
            getattr(incident, "description", None),
        ]
        if part
    ]

    for doc in matched_docs:
        relevant_step = doc.investigation_steps[0] if doc.investigation_steps else doc.title
        cited_runbooks.append(
            RunbookReference(
                runbook_id=doc.runbook_id,
                title=doc.title,
                relevance_reason=f"Matched category '{doc.category}' and incident symptoms.",
                relevant_step=relevant_step,
            )
        )

        hypotheses.append(
            Hypothesis(
                cause=doc.title,
                confidence=0.65,
                supporting_evidence=confirmed_evidence or [f"Matched runbook {doc.runbook_id}"],
                missing_evidence=list(doc.investigation_steps),
            )
        )

        for idx, step in enumerate(doc.investigation_steps, start=1):
            tool_requests.append(
                ToolRequest(
                    tool_name="run_diagnostic_check",
                    arguments={"runbook_id": doc.runbook_id, "step_index": idx, "step": step},
                    reason=step,
                    read_only=True,
                )
            )

        for action in doc.recommended_actions:
            if action not in recommended_actions:
                recommended_actions.append(action)

    if not symptoms:
        for doc in matched_docs:
            for symptom in getattr(doc, "symptoms", None) or []:
                if symptom not in symptoms:
                    symptoms.append(symptom)

    resolved_category = getattr(incident, "category", None) or (
        matched_docs[0].category if matched_docs else "unknown"
    )
    resolved_severity = getattr(incident, "severity", None) or SeverityLevel.CRITICAL

    insufficient_evidence = len(confirmed_evidence) < 2
    requires_human_approval = _is_risky_triage(
        severity=resolved_severity,
        category=resolved_category,
        matched_docs_count=len(matched_docs),
        recommended_actions=recommended_actions,
    )

    if insufficient_evidence:
        status = IncidentStatus.NEEDS_MORE_DATA
    elif requires_human_approval:
        status = IncidentStatus.ESCALATE_TO_HUMAN
    else:
        status = IncidentStatus.READY_FOR_REMEDIATION

    return TriageReport(
        incident_id=incident.incident_id,
        category=resolved_category,
        severity=resolved_severity,
        status=status,
        symptoms=symptoms,
        confirmed_evidence=confirmed_evidence,
        hypotheses=hypotheses,
        insufficient_evidence=insufficient_evidence,
        tool_requests=tool_requests,
        cited_runbooks=cited_runbooks,
        recommended_actions=recommended_actions,
        requires_human_approval=requires_human_approval,
    )