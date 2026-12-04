import { useEffect, useRef, useState } from 'react'

// Loads data, optionally keeps polling, and never wipes existing data on a failed refresh.
// - deps: refetch when these change
// - pollMs: 0 disables polling
export function useFetch(fetcher, deps = [], { pollMs = 0, keepPolling = () => true } = {}) {
  const [state, setState] = useState({ data: null, loading: true, error: null })
  const [tick, setTick] = useState(0)
  const fetcherRef = useRef(fetcher)
  const keepRef = useRef(keepPolling)
  fetcherRef.current = fetcher
  keepRef.current = keepPolling

  useEffect(() => {
    let cancelled = false
    let timer
    const load = async (silent) => {
      try {
        if (!silent) setState((s) => ({ ...s, loading: true, error: null }))
        const data = await fetcherRef.current()
        if (cancelled) return
        setState({ data, loading: false, error: null })
        if (pollMs && keepRef.current(data)) timer = setTimeout(() => load(true), pollMs)
      } catch (e) {
        if (cancelled) return
        setState((s) => ({ ...s, loading: false, error: e.message || 'Request failed' }))
        if (pollMs && silent) timer = setTimeout(() => load(true), pollMs * 2)
      }
    }
    load(false)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, pollMs, tick])

  return { ...state, refetch: () => setTick((t) => t + 1) }
}
