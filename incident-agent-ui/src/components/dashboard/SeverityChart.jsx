import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts'
import { SEVERITY_META } from '../../utils/constants'

export default function SeverityChart({ data }) {
  const total = data.reduce((n, d) => n + d.count, 0)
  return (
    <div className="flex flex-col items-center gap-4 p-4 sm:flex-row">
      <div className="h-40 w-40 shrink-0">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="count" nameKey="severity" innerRadius={42} outerRadius={70} paddingAngle={2} stroke="none">
              {data.map((d) => (
                <Cell key={d.severity} fill={SEVERITY_META[d.severity]?.color ?? '#999'} />
              ))}
            </Pie>
            <Tooltip formatter={(v, n) => [v, SEVERITY_META[n]?.label ?? n]} />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <ul className="w-full space-y-2 text-sm">
        {data.map((d) => (
          <li key={d.severity} className="flex items-center justify-between">
            <span className="flex items-center gap-2">
              <span className={`size-2.5 rounded-full ${SEVERITY_META[d.severity]?.dot}`} />
              {SEVERITY_META[d.severity]?.label ?? d.severity}
            </span>
            <span className="tabular-nums text-muted">
              {d.count} <span className="text-xs">({total ? Math.round((d.count / total) * 100) : 0}%)</span>
            </span>
          </li>
        ))}
      </ul>
    </div>
  )
}
