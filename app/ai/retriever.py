from app.ai.runbooks import SAMPLE_RUNBOOKS, RunbookDoc
from app.ai.schemas import IncidentInput


def retrieve_runbooks(
    incident: IncidentInput,
    runbooks: list[RunbookDoc] | None = None,
    top_k: int = 2,
) -> list[RunbookDoc]:
    """Retrieve the top_k most relevant runbooks using category and symptom matching."""
    corpus = runbooks if runbooks is not None else SAMPLE_RUNBOOKS
    symptoms = getattr(incident, "symptoms", None) or []
    logs_or_metrics = getattr(incident, "logs_or_metrics", None) or {}
    evidence = getattr(incident, "evidence", None) or []

    searchable_text = " ".join(
        [
            str(getattr(incident, "title", "") or ""),
            str(getattr(incident, "description", "") or ""),
            " ".join(str(s) for s in symptoms),
            " ".join(str(e) for e in evidence),
            " ".join(f"{k} {v}" for k, v in logs_or_metrics.items()) if isinstance(logs_or_metrics, dict) else str(logs_or_metrics),
        ]
    ).lower()

    scored: list[tuple[int, RunbookDoc]] = []
    category_val = getattr(incident, "category", None)
    inc_category = category_val.value.lower() if hasattr(category_val, "value") else str(category_val or "").lower()

    for doc in corpus:
        score = 0
        if inc_category and doc.category.lower() == inc_category:
            score += 3

        for symptom in doc.symptoms:
            if symptom.lower() in searchable_text:
                score += 2

        scored.append((score, doc))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    matched = [doc for score, doc in scored if score > 0]
    return matched[:top_k] if matched else corpus[:top_k]