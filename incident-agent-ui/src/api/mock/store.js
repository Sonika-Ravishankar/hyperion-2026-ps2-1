// MOCK BACKEND. Stands in for FastAPI while VITE_USE_MOCK=true.
// Classification and investigation text below are canned so the UI can be demoed.
// Real AI logic lives in the backend, never in the frontend.
import { STATUS_FLOW as FLOW } from '../../utils/constants'

const MIN = 60_000
const NOW0 = Date.now()
const delay = (ms = 300) => new Promise((r) => setTimeout(r, ms))
const iso = (ms) => new Date(ms).toISOString()
const ev = (source, detail, level) => ({ source, detail, level })

const SERVICE_BASE = {
  'web-gateway': 38,
  'payments-api': 112,
  'postgres-primary': 9,
  'auth-service': 64,
  'file-storage': 150,
  'vpn-gateway': 83,
}

const T = {
  'Service Outage': {
    summary: 'web-gateway stopped answering health checks right after a configuration reload.',
    causes: [
      { cause: 'nginx failed to restart after an invalid config reload', confidence: 82 },
      { cause: 'Upstream application pool is unreachable', confidence: 11 },
      { cause: 'Host ran out of file descriptors', confidence: 7 },
    ],
    evidence: [
      ev('systemd journal', 'nginx.service entered failed state at 09:41 with exit code 1', 'high'),
      ev('Config check', 'nginx -t reports an unknown directive on line 42 of app.conf', 'high'),
      ev('Health probe', 'HTTP 502 on 3 of 3 probes in the last 5 minutes', 'medium'),
    ],
    runbook: {
      id: 'RB-014',
      title: 'Restore web service after a bad config reload',
      steps: [
        'Confirm the failing unit and its last exit code',
        'Validate the active config with nginx -t',
        'Restore the last known good config',
        'Restart the service and watch the health probe',
      ],
    },
    action: {
      title: 'Restore last good config and restart nginx',
      description: 'Copies the last known good config into place and restarts the service. Expect about 5 seconds of dropped connections.',
      risk: 'medium',
      command: 'sudo cp /etc/nginx/backup/app.conf /etc/nginx/sites-enabled/app.conf && sudo systemctl restart nginx',
    },
    steps: [
      ['Back up current config', 'Saved to /var/backups/app.conf.bad'],
      ['Restore last known good config', '1 file restored'],
      ['Restart nginx.service', 'active (running) after 2.1s'],
    ],
    checks: [
      ['Health probe returns 200', true, '200 OK in 41 ms'],
      ['nginx.service is active', true, 'active (running)'],
      ['Error rate below 1%', true, '0.2% over the last 60s'],
    ],
    outcome: 'success',
  },
  Database: {
    summary: 'postgres-primary has exhausted its connection pool, so new queries are queueing.',
    causes: [
      { cause: 'Idle transactions are holding connections open', confidence: 76 },
      { cause: 'Connection leak in the latest payments-api deploy', confidence: 18 },
      { cause: 'max_connections is set too low', confidence: 6 },
    ],
    evidence: [
      ev('pg_stat_activity', '96 of 100 connections are idle in transaction, the oldest for 47 min', 'high'),
      ev('Application logs', '"remaining connection slots are reserved" appeared 212 times in 10 min', 'high'),
      ev('Metrics', 'Query p95 rose from 40 ms to 3.8 s', 'medium'),
    ],
    runbook: {
      id: 'RB-021',
      title: 'Free stuck database connections',
      steps: [
        'Snapshot pg_stat_activity for the post-incident review',
        'Terminate sessions idle in transaction for over 15 minutes',
        'Confirm free connection slots',
        'Notify the owning team about the leak',
      ],
    },
    action: {
      title: 'Terminate idle transactions older than 15 minutes',
      description: 'Ends stale sessions so the pool can recover. Open transactions on those sessions are rolled back.',
      risk: 'high',
      command: `psql -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle in transaction' AND now() - state_change > interval '15 minutes';"`,
    },
    steps: [
      ['Snapshot pg_stat_activity', '96 rows saved'],
      ['Terminate stale sessions', '81 sessions terminated'],
      ['Confirm pool has free slots', '19 of 100 connections in use'],
    ],
    checks: [
      ['Connections below 70% of max', true, '19 of 100 in use'],
      ['Query p95 under 200 ms', true, '62 ms'],
      ['payments-api health check passes', true, '200 OK'],
    ],
    outcome: 'success',
  },
  Performance: {
    summary: 'auth-service CPU is pinned near 97% because a worker is stuck in a retry loop.',
    causes: [
      { cause: 'Runaway worker stuck in a retry loop', confidence: 71 },
      { cause: 'Traffic spike from a misconfigured client', confidence: 22 },
      { cause: 'Memory pressure causing swap thrash', confidence: 7 },
    ],
    evidence: [
      ev('top', 'PID 8841 (auth-worker) has used 94% CPU for 22 minutes', 'high'),
      ev('Application logs', 'The same token refresh failed 14,000 times in 10 minutes', 'high'),
      ev('Metrics', 'Latency is up 6x with no matching rise in traffic', 'medium'),
    ],
    runbook: {
      id: 'RB-009',
      title: 'Recover from a runaway worker',
      steps: [
        'Identify the process using the CPU',
        'Drain in-flight requests',
        'Restart the worker',
        'Watch CPU and latency for 2 minutes',
      ],
    },
    action: {
      title: 'Restart the auth-worker process',
      description: 'Drains requests, then restarts the worker. In-flight logins retry automatically.',
      risk: 'low',
      command: 'sudo systemctl restart auth-worker',
    },
    steps: [
      ['Drain in-flight requests', '0 requests pending'],
      ['Restart auth-worker', 'New PID 9120'],
      ['Warm token cache', 'Cache primed'],
    ],
    checks: [
      ['CPU under 60%', true, '23% average'],
      ['Latency p95 under 300 ms', true, '118 ms'],
      ['No retry errors in logs', true, '0 in the last 60s'],
    ],
    outcome: 'success',
  },
  'Disk Space': {
    summary: 'file-storage is at 96% disk usage, driven by application logs that stopped rotating.',
    causes: [
      { cause: 'Log rotation job stopped running', confidence: 79 },
      { cause: 'Large temp files left by a failed export', confidence: 16 },
      { cause: 'Genuine data growth', confidence: 5 },
    ],
    evidence: [
      ev('df', '/var is 96% full (188 GB of 196 GB)', 'high'),
      ev('du', '/var/log/app holds 141 GB and the oldest file is 94 days old', 'high'),
      ev('cron', 'logrotate has not run since 12 Sep', 'medium'),
    ],
    runbook: {
      id: 'RB-003',
      title: 'Reclaim disk space safely',
      steps: [
        'Find the largest directories',
        'Compress logs older than 7 days',
        'Delete archives older than 30 days',
        'Re-enable the rotation schedule',
      ],
    },
    action: {
      title: 'Rotate and compress logs older than 7 days',
      description: 'Forces a log rotation and removes compressed archives older than 30 days.',
      risk: 'low',
      command: 'sudo logrotate -f /etc/logrotate.d/app && sudo find /var/log/app -name "*.gz" -mtime +30 -delete',
    },
    steps: [
      ['Compress logs older than 7 days', '141 GB reduced to 12 GB'],
      ['Delete archives older than 30 days', '38 files removed'],
      ['Re-enable logrotate timer', 'Timer active'],
    ],
    checks: [
      ['Disk usage under 80%', true, '41% used'],
      ['Test write succeeds', true, 'Wrote 10 MB in 0.3s'],
      ['logrotate timer is active', true, 'Next run in 23 h'],
    ],
    outcome: 'success',
  },
  Network: {
    summary: 'vpn-gateway is dropping packets on its uplink, which explains the timeouts and slow connections.',
    causes: [
      { cause: 'Packet loss on the primary uplink', confidence: 68 },
      { cause: 'DNS resolver failing intermittently', confidence: 21 },
      { cause: 'MTU mismatch after a firmware update', confidence: 11 },
    ],
    evidence: [
      ev('ping', 'Gateway to upstream shows 9% packet loss over 5 minutes', 'high'),
      ev('Interface counters', 'eth1 recorded 4,310 CRC errors in the last hour', 'high'),
      ev('DNS', 'Resolver answers in 30 ms with no failures', 'low'),
    ],
    runbook: {
      id: 'RB-031',
      title: 'Fail over a degraded uplink',
      steps: [
        'Confirm loss on the primary uplink',
        'Verify the secondary uplink is reachable',
        'Switch the default route',
        'Flush connection tracking and re-test',
      ],
    },
    action: {
      title: 'Fail over to the secondary uplink',
      description: 'Moves all VPN traffic to eth2. Existing sessions reconnect once.',
      risk: 'high',
      command: 'sudo ip route replace default via 10.0.2.1 dev eth2',
    },
    steps: [
      ['Verify secondary uplink is reachable', '10.0.2.1 replies in 6 ms'],
      ['Switch default route to eth2', 'Route updated'],
      ['Flush connection tracking', '1,204 entries cleared'],
    ],
    // Network incidents fail verification so the failure path can be demoed.
    checks: [
      ['Gateway is reachable', true, '6 ms'],
      ['Packet loss below 2%', false, '7% loss over 60s'],
      ['Latency under 80 ms', false, '212 ms average'],
    ],
    outcome: 'failure',
  },
}

// id, title, description, service, reporter, category, severity, age (min), state
const SEEDS = [
  ['INC-1051', 'Checkout returning 502 errors', 'Customers see a 502 page when paying. It started right after the 09:40 deploy.', 'web-gateway', 'Priya Nair', 'Service Outage', 'critical', 12, 'awaiting_approval'],
  ['INC-1050', 'Payments API timing out', 'payments-api requests hang for 30 seconds then fail. Database dashboards look busy.', 'postgres-primary', 'Marcus Lee', 'Database', 'high', 48, 'awaiting_approval'],
  ['INC-1049', 'Login page very slow', 'Staff report 10+ second logins since lunchtime.', 'auth-service', 'Aisha Khan', 'Performance', 'medium', 95, 'investigating'],
  ['INC-1048', 'Shared drive nearly full', 'Uploads to the shared drive fail with "no space left on device".', 'file-storage', 'Tom Becker', 'Disk Space', 'medium', 240, 'resolved'],
  ['INC-1047', 'VPN drops every few minutes', 'Remote staff get disconnected repeatedly and reconnecting is slow.', 'vpn-gateway', 'Lena Fischer', 'Network', 'high', 420, 'failed'],
  ['INC-1046', 'Marketing site is down', 'The landing page shows "connection refused" for everyone.', 'web-gateway', 'Dev Patel', 'Service Outage', 'critical', 1300, 'resolved'],
  ['INC-1045', 'Reports exporting slowly', 'The monthly report export takes over 20 minutes.', 'postgres-primary', 'Sara Idris', 'Database', 'low', 2000, 'resolved'],
  ['INC-1044', 'Auth service CPU alert', 'Pager fired for sustained high CPU on the auth hosts.', 'auth-service', 'On-call bot', 'Performance', 'high', 2900, 'resolved'],
  ['INC-1043', 'Printer VLAN unreachable', 'Office printers cannot be reached from laptops.', 'vpn-gateway', 'Jonas Weber', 'Network', 'low', 4000, 'escalated'],
]

let nextId = 1052
const store = SEEDS.map(([id, title, description, service, reporter, category, severity, age, state]) => {
  const t0 = NOW0 - age * MIN
  const inc = {
    id, title, description, service, reporter, category, severity,
    t0, preScale: 20, postScale: 20,
    approvedAt: null, rejectedAt: null, rejectReason: null, fixed: null,
  }
  if (state === 'resolved' || state === 'failed') inc.approvedAt = t0 + 5 * MIN
  else if (state === 'escalated') {
    inc.rejectedAt = t0 + 10 * MIN
    inc.rejectReason = 'Handing over to the network team.'
  } else inc.fixed = state
  return inc
})

// ---- lifecycle derived from timestamps ----
const PRE = [0, 1500, 4000, 8000]
const POST = [0, 3000, 6000]

function statusOf(i) {
  if (i.approvedAt) {
    const e = (Date.now() - i.approvedAt) / i.postScale
    if (e < 3000) return 'executing'
    if (e < 6000) return 'verifying'
    return T[i.category].outcome === 'success' ? 'resolved' : 'failed'
  }
  if (i.rejectedAt) return 'escalated'
  if (i.fixed) return i.fixed
  const e = Date.now() - i.t0
  if (e < PRE[1]) return 'submitted'
  if (e < PRE[2]) return 'triaging'
  if (e < PRE[3]) return 'investigating'
  return 'awaiting_approval'
}

function timelineOf(i) {
  const st = statusOf(i)
  const at = (s) => {
    if (s === 'escalated') return i.rejectedAt
    if (s === 'failed') return i.approvedAt + POST[2] * i.postScale
    const k = FLOW.indexOf(s)
    return k <= 3 ? i.t0 + PRE[k] * i.preScale : i.approvedAt + POST[k - 4] * i.postScale
  }
  let list
  if (st === 'failed') list = [...FLOW.slice(0, 6), 'failed']
  else if (st === 'escalated') list = [...FLOW.slice(0, 4), 'escalated']
  else list = FLOW.slice(0, FLOW.indexOf(st) + 1)
  return list.map((s) => ({ status: s, at: iso(at(s)) }))
}

function toPublic(i) {
  const timeline = timelineOf(i)
  const status = timeline[timeline.length - 1].status
  // Category and severity only exist once triage has finished, like a real backend.
  const classified = timeline.some((e) => e.status === 'investigating')
  return {
    id: i.id, title: i.title, description: i.description, service: i.service, reporter: i.reporter,
    category: classified ? i.category : null,
    severity: classified ? i.severity : null,
    status,
    created_at: iso(i.t0),
    updated_at: timeline[timeline.length - 1].at,
    timeline,
  }
}

function find(id) {
  const i = store.find((x) => x.id === id)
  if (!i) throw new Error(`Incident ${id} was not found`)
  return i
}

function classify(text, hint) {
  const s = text.toLowerCase()
  let category = 'Performance'
  if (/\b(down|outage|502|503|unavailable|crash|not responding)\b/.test(s)) category = 'Service Outage'
  else if (/(database|postgres|mysql|sql|connection pool)/.test(s)) category = 'Database'
  else if (/(disk|storage|space|full)/.test(s)) category = 'Disk Space'
  else if (/(network|vpn|dns|latency|packet|timeout)/.test(s)) category = 'Network'
  let severity = ['low', 'medium', 'high', 'critical'].includes(hint) ? hint : 'medium'
  if (category === 'Service Outage' && (severity === 'low' || severity === 'medium')) severity = 'high'
  return { category, severity }
}

// ---- API surface (mirrors the backend contract) ----
export async function listIncidents({ status, severity, q, page = 1, page_size = 8 } = {}) {
  await delay()
  let items = store.map(toPublic)
  if (status) items = items.filter((i) => i.status === status)
  if (severity) items = items.filter((i) => i.severity === severity)
  if (q) {
    const s = q.toLowerCase()
    items = items.filter((i) => [i.id, i.title, i.service, i.category].some((v) => (v || '').toLowerCase().includes(s)))
  }
  items.sort((a, b) => b.created_at.localeCompare(a.created_at))
  const start = (Number(page) - 1) * page_size
  return { items: items.slice(start, start + page_size), total: items.length, page: Number(page), page_size }
}

export async function getIncident(id) {
  await delay(200)
  return toPublic(find(id))
}

export async function createIncident(body) {
  await delay(500)
  const { category, severity } = classify(`${body.title} ${body.description}`, body.reported_impact)
  const inc = {
    id: `INC-${nextId++}`,
    title: body.title, description: body.description,
    service: body.service, reporter: body.reporter || 'Anonymous',
    category, severity,
    t0: Date.now(), preScale: 1, postScale: 1,
    approvedAt: null, rejectedAt: null, rejectReason: null, fixed: null,
  }
  store.push(inc)
  return toPublic(inc)
}

export async function getInvestigation(id) {
  await delay(250)
  const i = find(id)
  const reached = timelineOf(i).some((e) => e.status === 'awaiting_approval')
  if (!reached) return { ready: false }
  const t = T[i.category]
  const decided = i.approvedAt ? 'approved' : i.rejectedAt ? 'rejected' : 'pending'
  return {
    ready: true,
    incident_id: i.id,
    summary: t.summary,
    probable_causes: t.causes,
    evidence: t.evidence,
    runbook: t.runbook,
    recommended_actions: [{ id: `${i.id}-A1`, ...t.action, requires_approval: true }],
    approval: {
      status: decided,
      decided_at: i.approvedAt ? iso(i.approvedAt) : i.rejectedAt ? iso(i.rejectedAt) : null,
      reason: i.rejectReason,
    },
  }
}

export async function approveAction(id) {
  await delay(400)
  const i = find(id)
  if (statusOf(i) !== 'awaiting_approval') throw new Error('This incident is not waiting for approval')
  i.approvedAt = Date.now()
  i.postScale = 1
  return { ok: true }
}

export async function rejectAction(id, { reason } = {}) {
  await delay(400)
  const i = find(id)
  if (statusOf(i) !== 'awaiting_approval') throw new Error('This incident is not waiting for approval')
  i.rejectedAt = Date.now()
  i.rejectReason = reason || 'No reason given'
  return { ok: true }
}

export async function getExecution(id) {
  await delay(250)
  const i = find(id)
  if (!i.approvedAt) return { ready: false }
  const t = T[i.category]
  const e = (Date.now() - i.approvedAt) / i.postScale
  const steps = t.steps.map(([name, output], k) => {
    const done = e >= (k + 1) * 1000
    const running = !done && e >= k * 1000
    return { name, status: done ? 'done' : running ? 'running' : 'pending', output: done ? output : null }
  })
  let verification = { status: 'pending', checks: [] }
  if (e >= 6000) {
    verification = {
      status: t.outcome === 'success' ? 'passed' : 'failed',
      checks: t.checks.map(([name, passed, detail]) => ({ name, passed, detail })),
    }
  } else if (e >= 3000) verification = { status: 'running', checks: [] }
  return { ready: true, steps, verification }
}

export async function getSummary() {
  await delay()
  const all = store.map(toPublic)
  const classified = all.filter((i) => i.severity)
  const activity = all
    .flatMap((i) => i.timeline.map((e) => ({ i, e })))
    .filter(({ e }) => new Date(e.at).getTime() <= Date.now())
    .sort((a, b) => b.e.at.localeCompare(a.e.at))
    .slice(0, 8)
    .map(({ i, e }) => ({
      id: `${i.id}-${e.status}`,
      incident_id: i.id,
      title: i.title,
      status: e.status,
      at: e.at,
      message: {
        submitted: 'Incident reported',
        triaging: 'Triage started',
        investigating: `Classified as ${i.category}, ${i.severity} severity. Collecting evidence`,
        awaiting_approval: 'Fix proposed. Waiting for your approval',
        executing: 'Approved. Running the fix',
        verifying: 'Fix finished. Checking recovery',
        resolved: 'Recovery verified. Incident resolved',
        failed: 'Recovery check failed. Needs a person',
        escalated: 'Fix rejected. Escalated to on-call',
      }[e.status],
    }))
  return {
    totals: {
      total: all.length,
      open: all.filter((i) => i.status !== 'resolved').length,
      critical: all.filter((i) => i.severity === 'critical' && i.status !== 'resolved').length,
      resolved: all.filter((i) => i.status === 'resolved').length,
      awaiting_approval: all.filter((i) => i.status === 'awaiting_approval').length,
    },
    severity_distribution: ['critical', 'high', 'medium', 'low'].map((s) => ({
      severity: s,
      count: classified.filter((i) => i.severity === s).length,
    })),
    recent_activity: activity,
  }
}

export async function getServiceHealth() {
  await delay(250)
  const open = store.map(toPublic).filter((i) => i.status !== 'resolved')
  return Object.entries(SERVICE_BASE).map(([name, base]) => {
    const mine = open.filter((i) => i.service === name)
    const status = mine.some((i) => i.severity === 'critical')
      ? 'down'
      : mine.some((i) => i.severity === 'high' || i.severity === 'medium')
        ? 'degraded'
        : 'healthy'
    return {
      name,
      status,
      latency_ms: status === 'down' ? null : Math.round(base * (status === 'degraded' ? 2.6 : 1)),
      open_incidents: mine.length,
    }
  })
}
