import { SEVERITY_META, STATUS_META } from '../../utils/constants'

const base = 'inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-medium'

export function SeverityBadge({ severity }) {
  const m = SEVERITY_META[severity]
  if (!m) return <span className={`${base} bg-line/60 text-muted`}>Not classified yet</span>
  return (
    <span className={`${base} ${m.badge}`}>
      <span className={`size-1.5 rounded-full ${m.dot}`} />
      {m.label}
    </span>
  )
}

export function StatusBadge({ status }) {
  const m = STATUS_META[status] ?? { label: status, badge: 'bg-line text-muted', dot: 'bg-muted' }
  return (
    <span className={`${base} ${m.badge}`}>
      <span className={`size-1.5 rounded-full ${m.dot} ${m.active ? 'animate-pulse motion-reduce:animate-none' : ''}`} />
      {m.label}
    </span>
  )
}
