// Mock is on unless VITE_USE_MOCK is exactly "false"
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'

// Happy-path order of an incident. Terminal side-exits: failed, escalated.
export const STATUS_FLOW = [
  'submitted',
  'triaging',
  'investigating',
  'awaiting_approval',
  'executing',
  'verifying',
  'resolved',
]
export const TERMINAL = ['resolved', 'failed', 'escalated']

export const STATUS_META = {
  submitted: { label: 'Submitted', badge: 'bg-brand/10 text-brand', dot: 'bg-brand', active: true },
  triaging: { label: 'Triaging', badge: 'bg-brand/10 text-brand', dot: 'bg-brand', active: true },
  investigating: { label: 'Investigating', badge: 'bg-brand/10 text-brand', dot: 'bg-brand', active: true },
  awaiting_approval: { label: 'Awaiting approval', badge: 'bg-gate-soft text-[#8a5a00]', dot: 'bg-gate', active: true },
  executing: { label: 'Executing', badge: 'bg-brand/10 text-brand', dot: 'bg-brand', active: true },
  verifying: { label: 'Verifying', badge: 'bg-brand/10 text-brand', dot: 'bg-brand', active: true },
  resolved: { label: 'Resolved', badge: 'bg-ok/10 text-ok', dot: 'bg-ok' },
  failed: { label: 'Failed', badge: 'bg-crit/10 text-crit', dot: 'bg-crit' },
  escalated: { label: 'Escalated', badge: 'bg-crit/10 text-crit', dot: 'bg-crit' },
}

export const SEVERITIES = ['critical', 'high', 'medium', 'low']
export const SEVERITY_META = {
  critical: { label: 'Critical', badge: 'bg-crit/10 text-crit', dot: 'bg-crit', color: '#bf3a24' },
  high: { label: 'High', badge: 'bg-high/10 text-high', dot: 'bg-high', color: '#c4600f' },
  medium: { label: 'Medium', badge: 'bg-med/15 text-med', dot: 'bg-med', color: '#b58900' },
  low: { label: 'Low', badge: 'bg-low/10 text-low', dot: 'bg-low', color: '#3f7350' },
}
