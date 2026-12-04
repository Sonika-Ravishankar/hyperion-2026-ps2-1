import { CheckCircle2, Circle, XCircle } from 'lucide-react'
import { STATUS_FLOW, STATUS_META } from '../../utils/constants'
import { formatTime } from '../../utils/format'

// Shows where the incident is in its lifecycle. Failed/escalated replace the remaining steps.
export default function StatusTimeline({ status, timeline = [] }) {
  const bad = status === 'failed' || status === 'escalated'
  const times = Object.fromEntries(timeline.map((e) => [e.status, e.at]))
  let steps = STATUS_FLOW
  if (bad) {
    const last = Math.max(...timeline.map((e) => STATUS_FLOW.indexOf(e.status)))
    steps = [...STATUS_FLOW.slice(0, last + 1), status]
  }
  const current = steps.indexOf(status)
  const allDone = status === 'resolved'

  return (
    <ol className="flex flex-col gap-3 p-4 md:flex-row md:gap-0">
      {steps.map((s, i) => {
        const isBad = bad && i === current
        const done = allDone || i < current
        const isCurrent = !allDone && i === current && !isBad
        return (
          <li key={s} className="flex items-center gap-3 md:flex-1 md:flex-col md:gap-2 md:text-center">
            <div className="flex items-center md:w-full">
              <span className={`hidden h-px flex-1 md:block ${i === 0 ? 'bg-transparent' : done || isCurrent || isBad ? 'bg-brand/40' : 'bg-line'}`} />
              {isBad ? (
                <XCircle className="size-6 shrink-0 text-crit" />
              ) : done ? (
                <CheckCircle2 className="size-6 shrink-0 text-ok" />
              ) : isCurrent ? (
                <span className="relative flex size-6 shrink-0 items-center justify-center">
                  <span className="absolute size-6 animate-ping rounded-full bg-gate/40 motion-reduce:animate-none" />
                  <span className="size-3 rounded-full bg-gate" />
                </span>
              ) : (
                <Circle className="size-6 shrink-0 text-line" />
              )}
              <span className={`hidden h-px flex-1 md:block ${i === steps.length - 1 ? 'bg-transparent' : done ? 'bg-brand/40' : 'bg-line'}`} />
            </div>
            <div>
              <p className={`text-sm ${isCurrent || isBad ? 'font-semibold' : done ? '' : 'text-muted'}`}>{STATUS_META[s]?.label ?? s}</p>
              <p className="text-xs text-muted">{times[s] && (done || isCurrent || isBad) ? formatTime(times[s]) : ''}</p>
            </div>
          </li>
        )
      })}
    </ol>
  )
}
