import { AlertTriangle, Inbox, Loader2 } from 'lucide-react'
import Button from './Button'

export function LoadingBlock({ label = 'Loading' }) {
  return (
    <div role="status" className="flex items-center justify-center gap-2 p-8 text-sm text-muted">
      <Loader2 className="size-4 animate-spin motion-reduce:animate-none" />
      {label}
    </div>
  )
}

export function EmptyState({ icon: Icon = Inbox, title, message, action }) {
  return (
    <div className="flex flex-col items-center p-8 text-center">
      <Icon className="size-8 text-muted" />
      <h3 className="mt-3 font-medium">{title}</h3>
      {message && <p className="mt-1 max-w-sm text-sm text-muted">{message}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div role="alert" className="flex flex-col items-center p-8 text-center">
      <AlertTriangle className="size-8 text-crit" />
      <h3 className="mt-3 font-medium">This didn't load</h3>
      <p className="mt-1 max-w-sm text-sm text-muted">{message}</p>
      {onRetry && (
        <Button variant="secondary" className="mt-4" onClick={onRetry}>
          Try again
        </Button>
      )}
    </div>
  )
}

// Renders loading / error / empty / data for any useFetch result.
// Existing data stays on screen if a background refresh fails.
export function Async({ state, isEmpty, empty, children }) {
  const { data, loading, error, refetch } = state
  if (!data && loading) return <LoadingBlock />
  if (!data && error) return <ErrorState message={error} onRetry={refetch} />
  if (data && isEmpty?.(data)) return empty
  return children(data)
}
