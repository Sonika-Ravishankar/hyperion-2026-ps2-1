import { Loader2 } from 'lucide-react'
import { Card, CardHeader } from '../ui/Card'
import { SEVERITY_META } from '../../utils/constants'

export default function InvestigationPanel({ data }) {
  if (!data?.ready) {
    return (
      <Card className="p-6">
        <div className="flex items-start gap-3">
          <Loader2 className="mt-0.5 size-5 shrink-0 animate-spin text-brand motion-reduce:animate-none" />
          <div>
            <h2 className="font-semibold">The agent is investigating</h2>
            <p className="text-sm text-muted">It is checking logs, metrics and runbooks. Findings appear here as soon as they are ready.</p>
          </div>
        </div>
      </Card>
    )
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader title="What the agent found" />
        <p className="p-4">{data.summary}</p>
      </Card>

      <Card>
        <CardHeader title="Probable causes" subtitle="Ranked by the agent's confidence" />
        <ul className="divide-y divide-line">
          {data.probable_causes.map((c) => (
            <li key={c.cause} className="px-4 py-3">
              <div className="flex items-baseline justify-between gap-3">
                <p className="text-sm">{c.cause}</p>
                <span className="text-sm font-medium tabular-nums">{c.confidence}%</span>
              </div>
              <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-line">
                <div className="h-full rounded-full bg-brand" style={{ width: `${c.confidence}%` }} />
              </div>
            </li>
          ))}
        </ul>
      </Card>

      <Card>
        <CardHeader title="Evidence collected" />
        <ul className="divide-y divide-line">
          {data.evidence.map((e) => (
            <li key={e.source + e.detail} className="flex gap-3 px-4 py-3">
              <span className={`mt-1.5 size-2 shrink-0 rounded-full ${SEVERITY_META[e.level]?.dot ?? 'bg-muted'}`} />
              <div className="min-w-0">
                <p className="font-mono text-xs text-muted">{e.source}</p>
                <p className="text-sm">{e.detail}</p>
              </div>
            </li>
          ))}
        </ul>
      </Card>

      {data.runbook && (
        <Card>
          <CardHeader title="Runbook" subtitle={`${data.runbook.id}: ${data.runbook.title}`} />
          <ol className="list-decimal space-y-2 p-4 pl-9 text-sm">
            {data.runbook.steps.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ol>
        </Card>
      )}
    </div>
  )
}
