import { CheckCircle2, Circle, Loader2, XCircle } from 'lucide-react'
import { Card, CardHeader } from '../ui/Card'
import { EmptyState } from '../ui/States'

const STEP_ICON = {
  done: <CheckCircle2 className="size-4 text-ok" />,
  running: <Loader2 className="size-4 animate-spin text-brand motion-reduce:animate-none" />,
  pending: <Circle className="size-4 text-line" />,
  failed: <XCircle className="size-4 text-crit" />,
}

export default function ExecutionPanel({ execution }) {
  if (!execution?.ready) {
    return (
      <Card>
        <CardHeader title="Execution and recovery" />
        <EmptyState title="Nothing has run yet" message="The fix starts as soon as you approve it. Progress and the recovery check show up here." />
      </Card>
    )
  }
  const v = execution.verification

  return (
    <Card>
      <CardHeader title="Execution and recovery" />
      <ul className="divide-y divide-line">
        {execution.steps.map((s) => (
          <li key={s.name} className="flex gap-3 px-4 py-3">
            <span className="mt-0.5">{STEP_ICON[s.status] ?? STEP_ICON.pending}</span>
            <div className="min-w-0">
              <p className={`text-sm ${s.status === 'pending' ? 'text-muted' : ''}`}>{s.name}</p>
              {s.output && <p className="font-mono text-xs text-muted">{s.output}</p>}
            </div>
          </li>
        ))}
      </ul>

      <div className="border-t border-line p-4">
        <h3 className="text-sm font-semibold">Recovery verification</h3>
        {v.status === 'pending' && <p className="mt-1 text-sm text-muted">Starts after the fix finishes.</p>}
        {v.status === 'running' && (
          <p className="mt-1 flex items-center gap-2 text-sm text-brand">
            <Loader2 className="size-4 animate-spin motion-reduce:animate-none" />
            Checking that the service has recovered
          </p>
        )}
        {v.checks.length > 0 && (
          <ul className="mt-2 space-y-2">
            {v.checks.map((c) => (
              <li key={c.name} className="flex gap-2 text-sm">
                {c.passed ? <CheckCircle2 className="mt-0.5 size-4 shrink-0 text-ok" /> : <XCircle className="mt-0.5 size-4 shrink-0 text-crit" />}
                <span>
                  {c.name}
                  <span className="block font-mono text-xs text-muted">{c.detail}</span>
                </span>
              </li>
            ))}
          </ul>
        )}
        {v.status === 'passed' && <p className="mt-3 rounded-md bg-ok/10 p-3 text-sm text-ok">Recovery verified. The incident is resolved.</p>}
        {v.status === 'failed' && (
          <p className="mt-3 rounded-md bg-crit/10 p-3 text-sm text-crit">
            The service has not recovered. The agent could not fix this one, so it needs an engineer.
          </p>
        )}
      </div>
    </Card>
  )
}
