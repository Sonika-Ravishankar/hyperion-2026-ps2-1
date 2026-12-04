import argparse
import json
from pathlib import Path

from app.ai.orchestrator import triage_incident
from app.ai.schemas import IncidentInput, SeverityLevel


def run_triage(incident: IncidentInput):
    """Application entry point for triaging an incoming incident."""
    return triage_incident(incident)


def _default_incident() -> IncidentInput:
    return IncidentInput(
        incident_id="INC-301",
        title="Elevated API latency and connection timeouts",
        description="Requests to the backend service are timing out under load.",
        category="database",
        severity=SeverityLevel.HIGH,
        symptoms=["connection timeout", "high latency"],
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Fixora incident triage.")
    parser.add_argument("--json", dest="raw_json", help="Incident payload as a JSON string.")
    parser.add_argument("--file", dest="json_file", help="Path to a JSON file containing incident input.")
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()

    if args.raw_json:
        payload = json.loads(args.raw_json)
        incident = IncidentInput.model_validate(payload)
    elif args.json_file:
        payload = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
        incident = IncidentInput.model_validate(payload)
    else:
        incident = _default_incident()

    report = run_triage(incident)
    print(report.model_dump_json(indent=2))