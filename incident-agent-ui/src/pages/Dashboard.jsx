import { Link } from 'react-router-dom'
import { Activity, AlertOctagon, CheckCircle2, ClipboardList, FilePlus2, RefreshCw, ShieldAlert } from 'lucide-react'
import { getSummary, getServiceHealth } from '../api/dashboard'
import { useFetch } from '../hooks/useFetch'
import PageHeader from '../components/ui/PageHeader'
import Button from '../components/ui/Button'
import { Card, CardHeader } from '../components/ui/Card'
import { Async, EmptyState } from '../components/ui/States'
import StatCard from '../components/dashboard/StatCard'
import SeverityChart from '../components/dashboard/SeverityChart'
import ActivityFeed from '../components/dashboard/ActivityFeed'
import ServiceHealth from '../components/dashboard/ServiceHealth'

export default function Dashboard() {
  const summary = useFetch(getSummary, [], { pollMs: 8000 })
  const health = useFetch(getServiceHealth, [], { pollMs: 15000 })

  return (
    <>
      <PageHeader
        title="Operations overview"
        subtitle="Incidents and service health, refreshed automatically"
        action={
          <div className="flex gap-2">
            <Button variant="secondary" icon={RefreshCw} onClick={() => { summary.refetch(); health.refetch() }}>
              Refresh
            </Button>
            <Link to="/incidents/new" className="inline-flex items-center gap-2 rounded-md bg-brand px-4 py-2 text-sm font-medium text-white hover:bg-brand-dark">
              <FilePlus2 className="size-4" />
              Report incident
            </Link>
          </div>
        }
      />

      <Async state={summary}>
        {(s) => (
          <>
            {s.totals.awaiting_approval > 0 && (
              <Link
                to="/history?status=awaiting_approval"
                className="mb-4 flex items-center gap-3 rounded-lg border border-gate bg-gate-soft px-4 py-3 text-[#6b4600] hover:bg-gate-soft/70"
              >
                <ShieldAlert className="size-5 shrink-0" />
                <span className="text-sm font-medium">
                  {s.totals.awaiting_approval} {s.totals.awaiting_approval === 1 ? 'incident is' : 'incidents are'} waiting for your approval
                </span>
              </Link>
            )}
            <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
              <StatCard label="Total incidents" value={s.totals.total} icon={ClipboardList} />
              <StatCard label="Open" value={s.totals.open} icon={Activity} tone="text-high" hint="Not resolved yet" />
              <StatCard label="Critical" value={s.totals.critical} icon={AlertOctagon} tone="text-crit" hint="Open and critical" />
              <StatCard label="Resolved" value={s.totals.resolved} icon={CheckCircle2} tone="text-ok" />
            </div>
          </>
        )}
      </Async>

      <div className="mt-4 grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader title="Recent activity" />
          <Async
            state={summary}
            isEmpty={(s) => s.recent_activity.length === 0}
            empty={<EmptyState title="No activity yet" message="Report an incident and the agent's steps will show up here." />}
          >
            {(s) => <ActivityFeed items={s.recent_activity} />}
          </Async>
        </Card>

        <div className="space-y-4">
          <Card>
            <CardHeader title="Severity distribution" />
            <Async
              state={summary}
              isEmpty={(s) => s.severity_distribution.every((d) => d.count === 0)}
              empty={<EmptyState title="No classified incidents" message="Severity appears once triage finishes." />}
            >
              {(s) => <SeverityChart data={s.severity_distribution} />}
            </Async>
          </Card>
          <Card>
            <CardHeader title="Service health" />
            <Async
              state={health}
              isEmpty={(h) => h.length === 0}
              empty={<EmptyState title="No services reporting" message="Connect services to the backend to see their health here." />}
            >
              {(h) => <ServiceHealth services={h} />}
            </Async>
          </Card>
        </div>
      </div>
    </>
  )
}
