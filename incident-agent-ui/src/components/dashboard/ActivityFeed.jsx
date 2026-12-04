import { Link } from 'react-router-dom'
import { STATUS_META } from '../../utils/constants'
import { timeAgo } from '../../utils/format'

export default function ActivityFeed({ items }) {
  return (
    <ul className="divide-y divide-line">
      {items.map((a) => (
        <li key={a.id}>
          <Link to={`/incidents/${a.incident_id}`} className="flex items-start gap-3 px-4 py-3 hover:bg-paper">
            <span className={`mt-1.5 size-2 shrink-0 rounded-full ${STATUS_META[a.status]?.dot ?? 'bg-muted'}`} />
            <div className="min-w-0 flex-1">
              <p className="text-sm">{a.message}</p>
              <p className="truncate text-xs text-muted">
                {a.incident_id}: {a.title}
              </p>
            </div>
            <span className="shrink-0 text-xs text-muted">{timeAgo(a.at)}</span>
          </Link>
        </li>
      ))}
    </ul>
  )
}
