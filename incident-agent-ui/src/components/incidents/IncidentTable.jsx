import { Link } from 'react-router-dom'
import { SeverityBadge, StatusBadge } from '../ui/Badge'
import { timeAgo } from '../../utils/format'

export default function IncidentTable({ items }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-line text-muted">
          <tr>
            <th className="px-4 py-2 font-medium">Incident</th>
            <th className="hidden px-4 py-2 font-medium md:table-cell">Category</th>
            <th className="px-4 py-2 font-medium">Severity</th>
            <th className="px-4 py-2 font-medium">Status</th>
            <th className="hidden px-4 py-2 font-medium sm:table-cell">Reported</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {items.map((i) => (
            <tr key={i.id} className="hover:bg-paper">
              <td className="px-4 py-3">
                <Link to={`/incidents/${i.id}`} className="font-medium text-brand hover:underline">
                  {i.title}
                </Link>
                <p className="font-mono text-xs text-muted">
                  {i.id} on {i.service}
                </p>
              </td>
              <td className="hidden px-4 py-3 md:table-cell">{i.category ?? <span className="text-muted">Pending</span>}</td>
              <td className="px-4 py-3">
                <SeverityBadge severity={i.severity} />
              </td>
              <td className="px-4 py-3">
                <StatusBadge status={i.status} />
              </td>
              <td className="hidden px-4 py-3 text-muted sm:table-cell">{timeAgo(i.created_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
