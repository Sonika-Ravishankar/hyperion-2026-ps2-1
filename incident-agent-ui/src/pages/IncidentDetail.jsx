import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { approveAction, getExecution, getIncident, getInvestigation, rejectAction } from '../api/incidents'
import { useFetch } from '../hooks/useFetch'
import { TERMINAL } from '../utils/constants'
import { formatDateTime } from '../utils/format'
import { Card, CardHeader } from '../components/ui/Card'
import { SeverityBadge, StatusBadge } from '../components/ui/Badge'
import { Async } from '../components/ui/States'
import StatusTimeline from '../components/incidents/StatusTimeline'
import InvestigationPanel from '../components/incidents/InvestigationPanel'
import ApprovalCard from '../components/incidents/ApprovalCard'
import ExecutionPanel from '../components/incidents/ExecutionPanel'

function Detail({ label, children }) {
  return (
    <div className="flex justify-between gap-4 py-2 text-sm">
      <dt className="text-muted">{label}</dt>
      <dd className="text-right">{children}</dd>
    </div>
  )
}

export default function IncidentDetail() {
  const { id } = useParams()
  const [busy, setBusy] = useState(null)
  const [actionError, setActionError] = useState(null)

  // Poll the incident until it reaches a final state. Related data reloads when the status changes.
  const incident = useFetch(() => getIncident(id), [id], {
    pollMs: 2000,
    keepPolling: (d) => !TERMINAL.includes(d.status),
  })
  const status = incident.data?.status
  const investigation = useFetch(() => getInvestigation(id), [id, status])
  const running = status === 'executing' || status === 'verifying'
  const execution = useFetch(() => getExecution(id), [id, status], { pollMs: running ? 1500 : 0 })

  async function decide(kind, reason) {
    const action = investigation.data?.recommended_actions?.[0]
    setBusy(kind)
    setActionError(null)
    try {
      if (kind === 'approve') await approveAction(id, { action_id: action.id })
      else await rejectAction(id, { action_id: action.id, reason })
      incident.refetch()
    } catch (e) {
      setActionError(e.message)
    } finally {
      setBusy(null)
    }
  }

  return (
    <>
      <Link to="/history" className="mb-4 inline-flex items-center gap-1 text-sm text-brand hover:underline">
        <ArrowLeft className="size-4" />
        All incidents
      </Link>

      <Async state={incident}>
        {(inc) => {
          const inv = investigation.data
          const action = inv?.recommended_actions?.[0]
          return (
            <>
              <div className="mb-4">
                <p className="font-mono text-sm text-muted">{inc.id}</p>
                <h1 className="mt-1 text-2xl font-semibold">{inc.title}</h1>
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <SeverityBadge severity={inc.severity} />
                  <StatusBadge status={inc.status} />
                  {inc.category && <span className="text-sm text-muted">{inc.category}</span>}
                </div>
              </div>

              <Card className="mb-4">
                <StatusTimeline status={inc.status} timeline={inc.timeline} />
              </Card>

              <div className="grid gap-4 lg:grid-cols-3">
                <div className="space-y-4 lg:col-span-2">
                  <Card>
                    <CardHeader title="Report" />
                    <p className="p-4 text-sm whitespace-pre-wrap">{inc.description}</p>
                  </Card>
                  <Async state={investigation}>{() => <InvestigationPanel data={inv} />}</Async>
                </div>

                <div className="order-first space-y-4 lg:order-none">
                  {action && inv.approval && (
                    <ApprovalCard
                      action={action}
                      approval={inv.approval}
                      busy={busy}
                      error={actionError}
                      onApprove={() => decide('approve')}
                      onReject={(reason) => decide('reject', reason)}
                    />
                  )}
                  <Async state={execution}>{(ex) => <ExecutionPanel execution={ex} />}</Async>
                  <Card>
                    <CardHeader title="Details" />
                    <dl className="divide-y divide-line px-4">
                      <Detail label="Service">
                        <span className="font-mono">{inc.service}</span>
                      </Detail>
                      <Detail label="Reported by">{inc.reporter}</Detail>
                      <Detail label="Opened">{formatDateTime(inc.created_at)}</Detail>
                      <Detail label="Updated">{formatDateTime(inc.updated_at)}</Detail>
                    </dl>
                  </Card>
                </div>
              </div>
            </>
          )
        }}
      </Async>
    </>
  )
}
