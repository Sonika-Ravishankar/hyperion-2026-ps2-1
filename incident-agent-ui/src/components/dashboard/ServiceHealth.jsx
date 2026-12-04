const TONE = {
  healthy: { label: 'Healthy', cls: 'bg-ok/10 text-ok', dot: 'bg-ok' },
  degraded: { label: 'Degraded', cls: 'bg-high/10 text-high', dot: 'bg-high' },
  down: { label: 'Down', cls: 'bg-crit/10 text-crit', dot: 'bg-crit' },
}

export default function ServiceHealth({ services }) {
  return (
    <ul className="divide-y divide-line">
      {services.map((s) => {
        const t = TONE[s.status] ?? TONE.healthy
        return (
          <li key={s.name} className="flex items-center justify-between gap-3 px-4 py-2.5">
            <div className="min-w-0">
              <p className="truncate font-mono text-sm">{s.name}</p>
              <p className="text-xs text-muted">{s.latency_ms == null ? 'No response' : `${s.latency_ms} ms`}</p>
            </div>
            <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium ${t.cls}`}>
              <span className={`size-1.5 rounded-full ${t.dot}`} />
              {t.label}
            </span>
          </li>
        )
      })}
    </ul>
  )
}
