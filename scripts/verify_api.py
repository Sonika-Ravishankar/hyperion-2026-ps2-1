import httpx

BASE_URL = "http://127.0.0.1:8000/api/v1"


def main() -> None:
    health = httpx.get(f"{BASE_URL}/health", timeout=5.0)
    health.raise_for_status()
    print(f"[OK] Health check: {health.status_code}")

    incidents = httpx.get(f"{BASE_URL}/incidents", timeout=5.0)
    incidents.raise_for_status()
    items = incidents.json()
    print(f"[OK] Existing incidents: {len(items)}")
    for item in items:
        print(f"     - {item['id']} [{item['status']}]: {item['title']}")

    missing = httpx.get(f"{BASE_URL}/incidents/INC-DOES-NOT-EXIST", timeout=5.0)
    assert missing.status_code == 404, f"Expected 404, got {missing.status_code}"
    print("[OK] Missing incident returns 404")

    created = httpx.post(
        f"{BASE_URL}/incidents",
        json={
            "title": "Smoke test DB latency",
            "description": "Connection pool nearing capacity",
            "source": "datadog",
            "severity": "critical",
        },
        timeout=5.0,
    )
    assert created.status_code == 201, f"Expected 201, got {created.status_code}"
    inc_id = created.json()["id"]

    pre_triage = httpx.post(f"{BASE_URL}/incidents/{inc_id}/runbook/execute?approved=false", timeout=5.0)
    assert pre_triage.status_code == 409, f"Expected 409, got {pre_triage.status_code}"

    triaged = httpx.post(f"{BASE_URL}/incidents/{inc_id}/triage", timeout=5.0)
    assert triaged.status_code == 200, f"Expected 200, got {triaged.status_code}"
    needs_approval = triaged.json()["recommended_runbook"]["requires_approval"]

    resolved = httpx.post(
        f"{BASE_URL}/incidents/{inc_id}/runbook/execute?approved={str(needs_approval).lower()}",
        timeout=5.0,
    )
    assert resolved.status_code == 200, f"Expected 200, got {resolved.status_code}"
    assert resolved.json()["status"] == "resolved"
    print(f"[OK] Full lifecycle verified for {inc_id} -> resolved")


if __name__ == "__main__":
    main()
