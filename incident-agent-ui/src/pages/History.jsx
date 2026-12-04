import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ChevronLeft, ChevronRight, Search, SearchX } from 'lucide-react'
import { listIncidents } from '../api/incidents'
import { useFetch } from '../hooks/useFetch'
import { SEVERITIES, SEVERITY_META, STATUS_META } from '../utils/constants'
import PageHeader from '../components/ui/PageHeader'
import Button from '../components/ui/Button'
import { Card } from '../components/ui/Card'
import { Async, EmptyState } from '../components/ui/States'
import { inputClass } from '../components/ui/Field'
import IncidentTable from '../components/incidents/IncidentTable'

const PAGE_SIZE = 8

export default function History() {
  const [params, setParams] = useSearchParams()
  const status = params.get('status') ?? ''
  const severity = params.get('severity') ?? ''
  const q = params.get('q') ?? ''
  const page = Number(params.get('page') ?? 1)
  const [search, setSearch] = useState(q)

  const update = (patch) =>
    setParams(
      (prev) => {
        const next = new URLSearchParams(prev)
        Object.entries({ page: 1, ...patch }).forEach(([k, v]) => (v ? next.set(k, String(v)) : next.delete(k)))
        return next
      },
      { replace: true }
    )

  // Wait for a pause in typing before searching
  useEffect(() => {
    const t = setTimeout(() => search !== q && update({ q: search }), 300)
    return () => clearTimeout(t)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search])

  const result = useFetch(() => listIncidents({ status, severity, q, page, page_size: PAGE_SIZE }), [status, severity, q, page])
  const filtered = Boolean(status || severity || q)
  const clear = () => {
    setSearch('')
    setParams({}, { replace: true })
  }

  return (
    <>
      <PageHeader title="Incident history" subtitle="Every incident the agent has handled" />

      <div className="mb-4 grid gap-3 sm:grid-cols-[1fr_auto_auto]">
        <div className="relative">
          <Search className="pointer-events-none absolute top-2.5 left-3 size-4 text-muted" />
          <input aria-label="Search incidents" className={`${inputClass} pl-9`} placeholder="Search by title, ID, service or category" value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <select aria-label="Filter by status" className={inputClass} value={status} onChange={(e) => update({ status: e.target.value })}>
          <option value="">All statuses</option>
          {Object.entries(STATUS_META).map(([k, m]) => (
            <option key={k} value={k}>
              {m.label}
            </option>
          ))}
        </select>
        <select aria-label="Filter by severity" className={inputClass} value={severity} onChange={(e) => update({ severity: e.target.value })}>
          <option value="">All severities</option>
          {SEVERITIES.map((s) => (
            <option key={s} value={s}>
              {SEVERITY_META[s].label}
            </option>
          ))}
        </select>
      </div>

      <Card className={result.loading && result.data ? 'opacity-60 transition-opacity' : ''}>
        <Async
          state={result}
          isEmpty={(d) => d.items.length === 0}
          empty={
            filtered ? (
              <EmptyState icon={SearchX} title="No incidents match" message="Try a different search or clear the filters." action={<Button variant="secondary" onClick={clear}>Clear filters</Button>} />
            ) : (
              <EmptyState
                title="No incidents yet"
                message="Incidents you report will be listed here."
                action={
                  <Link to="/incidents/new" className="rounded-md bg-brand px-4 py-2 text-sm font-medium text-white hover:bg-brand-dark">
                    Report an incident
                  </Link>
                }
              />
            )
          }
        >
          {(d) => {
            const pages = Math.max(1, Math.ceil(d.total / d.page_size))
            const from = (d.page - 1) * d.page_size + 1
            return (
              <>
                <IncidentTable items={d.items} />
                <div className="flex items-center justify-between border-t border-line px-4 py-3 text-sm">
                  <p className="text-muted">
                    {from}-{from + d.items.length - 1} of {d.total}
                  </p>
                  <div className="flex items-center gap-2">
                    <Button variant="secondary" icon={ChevronLeft} disabled={d.page <= 1} onClick={() => update({ page: d.page - 1 })} aria-label="Previous page" />
                    <span className="tabular-nums text-muted">
                      {d.page} / {pages}
                    </span>
                    <Button variant="secondary" icon={ChevronRight} disabled={d.page >= pages} onClick={() => update({ page: d.page + 1 })} aria-label="Next page" />
                  </div>
                </div>
              </>
            )
          }}
        </Async>
      </Card>
    </>
  )
}
