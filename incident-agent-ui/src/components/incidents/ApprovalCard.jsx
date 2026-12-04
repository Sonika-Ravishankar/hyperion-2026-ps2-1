import { useState } from 'react'
import { ShieldAlert, ShieldCheck, ShieldX } from 'lucide-react'
import { Card } from '../ui/Card'
import Button from '../ui/Button'
import { inputClass } from '../ui/Field'
import { SEVERITY_META } from '../../utils/constants'
import { formatDateTime } from '../../utils/format'

// The human-in-the-loop gate: nothing runs until a person approves.
export default function ApprovalCard({ action, approval, busy, error, onApprove, onReject }) {
  const [rejecting, setRejecting] = useState(false)
  const [reason, setReason] = useState('')
  const status = approval?.status
  const pending = status === 'pending'
  const risk = SEVERITY_META[action.risk]

  const head = pending
    ? { Icon: ShieldAlert, text: 'Your approval is needed before anything runs', cls: 'bg-gate-soft text-[#8a5a00]' }
    : status === 'approved'
      ? { Icon: ShieldCheck, text: 'You approved this action', cls: 'bg-ok/10 text-ok' }
      : { Icon: ShieldX, text: 'You rejected this action', cls: 'bg-crit/10 text-crit' }

  return (
    <Card className={`overflow-hidden ${pending ? 'border-gate' : ''}`}>
      <div className={`flex items-center gap-2 px-4 py-3 text-sm font-semibold ${head.cls}`}>
        <head.Icon className="size-4 shrink-0" />
        {head.text}
      </div>

      <div className="space-y-3 p-4">
        <div>
          <p className="font-medium">{action.title}</p>
          <p className="mt-1 text-sm text-muted">{action.description}</p>
        </div>

        <pre className="overflow-x-auto rounded-md bg-rail p-3 font-mono text-xs leading-relaxed whitespace-pre-wrap break-all text-white/90">{action.command}</pre>

        {risk && (
          <p className="flex items-center gap-2 text-sm">
            <span className={`size-2 rounded-full ${risk.dot}`} />
            {risk.label} risk
          </p>
        )}

        {!pending && approval?.decided_at && (
          <p className="text-sm text-muted">
            {formatDateTime(approval.decided_at)}
            {status === 'rejected' && approval.reason ? `. Reason: ${approval.reason}` : ''}
          </p>
        )}

        {error && (
          <p role="alert" className="text-sm text-crit">
            {error}
          </p>
        )}

        {pending && !rejecting && (
          <div className="flex flex-wrap gap-2 pt-1">
            <Button variant="gate" loading={busy === 'approve'} disabled={!!busy} onClick={onApprove}>
              Approve and run
            </Button>
            <Button variant="secondary" disabled={!!busy} onClick={() => setRejecting(true)}>
              Reject
            </Button>
          </div>
        )}

        {pending && rejecting && (
          <div className="space-y-2 pt-1">
            <label htmlFor="reject-reason" className="block text-sm font-medium">
              Why are you rejecting it?
            </label>
            <textarea
              id="reject-reason"
              rows={3}
              className={inputClass}
              placeholder="This is passed to the on-call engineer"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
            />
            <div className="flex flex-wrap gap-2">
              <Button variant="danger" loading={busy === 'reject'} disabled={!!busy} onClick={() => onReject(reason.trim())}>
                Reject and escalate
              </Button>
              <Button variant="secondary" disabled={!!busy} onClick={() => setRejecting(false)}>
                Cancel
              </Button>
            </div>
          </div>
        )}
      </div>
    </Card>
  )
}
