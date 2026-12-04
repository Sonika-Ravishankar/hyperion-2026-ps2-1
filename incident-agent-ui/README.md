# Triage Desk: incident triage frontend

React + Vite + Tailwind v4 + Axios + React Router + Recharts + Lucide.

## Run it

```bash
npm install
npm run dev        # http://localhost:5173, uses mock data by default
```

Switch to the real backend by editing `.env`:

```
VITE_USE_MOCK=false
VITE_API_BASE_URL=http://localhost:8000
```

The FastAPI app needs CORS enabled for `http://localhost:5173`:

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])
```

## Demo script (about 3 minutes)

1. Dashboard: note the amber "waiting for your approval" banner, the service health panel, and the severity chart.
2. Report an incident, for example title "Checkout returns 502", description mentioning "502 errors", service `web-gateway`.
3. Watch the timeline move: submitted, triaging, investigating, awaiting approval (about 8 seconds).
4. Read the causes and evidence, then click **Approve and run**.
5. Watch the steps execute and recovery verification pass.
6. Failure path: report something mentioning "vpn" or "packet loss". Verification fails and the UI says it needs an engineer.
7. Reject path: on any incident awaiting approval, click Reject and give a reason.
8. History: search, filter by status and severity, paginate.

## Folder structure

```
src/
  api/          client.js (Axios), incidents.js, dashboard.js, mock/store.js (fake backend)
  components/   ui/ (Button, Card, Badge, States, Field), layout/, dashboard/, incidents/
  hooks/        useFetch.js (loading, error, polling)
  pages/        Dashboard, NewIncident, IncidentDetail, History
  utils/        constants.js (statuses, severities), format.js
```

Pages never call Axios directly. Only `src/api/` talks to the network, and it switches between mock and real.

## API contract (agree this with the backend developer)

Status values: `submitted, triaging, investigating, awaiting_approval, executing, verifying, resolved, failed, escalated`
Severity values: `critical, high, medium, low`
`category` and `severity` may be `null` until triage finishes.

| Method | Path | Response |
|---|---|---|
| GET | `/api/dashboard/summary` | `{ totals:{total,open,critical,resolved,awaiting_approval}, severity_distribution:[{severity,count}], recent_activity:[{id,incident_id,title,status,message,at}] }` |
| GET | `/api/services/health` | `[{ name, status:"healthy"\|"degraded"\|"down", latency_ms, open_incidents }]` |
| GET | `/api/incidents?status=&severity=&q=&page=&page_size=` | `{ items:[Incident], total, page, page_size }` |
| POST | `/api/incidents` | body `{ title, description, service, reporter, reported_impact }`, returns `Incident` |
| GET | `/api/incidents/{id}` | `Incident` (404 with `{detail}` if missing) |
| GET | `/api/incidents/{id}/investigation` | `{ ready:false }` or `{ ready:true, summary, probable_causes:[{cause,confidence}], evidence:[{source,detail,level}], runbook:{id,title,steps[]}, recommended_actions:[{id,title,description,risk,command,requires_approval}], approval:{status:"pending"\|"approved"\|"rejected",decided_at,reason} }` |
| POST | `/api/incidents/{id}/approve` | body `{ action_id }` |
| POST | `/api/incidents/{id}/reject` | body `{ action_id, reason }` |
| GET | `/api/incidents/{id}/execution` | `{ ready:false }` or `{ ready:true, steps:[{name,status:"pending"\|"running"\|"done"\|"failed",output}], verification:{status:"pending"\|"running"\|"passed"\|"failed", checks:[{name,passed,detail}]} }` |

`Incident` = `{ id, title, description, service, reporter, category, severity, status, created_at, updated_at, timeline:[{status, at}] }`

Errors: return `{ "detail": "readable message" }`. The UI shows it as is.
`level` and `risk` use the severity values (`high, medium, low`).
