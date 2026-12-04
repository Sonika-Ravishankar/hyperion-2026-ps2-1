import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createIncident } from '../api/incidents'
import { getServiceHealth } from '../api/dashboard'
import { useFetch } from '../hooks/useFetch'
import PageHeader from '../components/ui/PageHeader'
import Button from '../components/ui/Button'
import Field, { inputClass } from '../components/ui/Field'
import { Card, CardHeader } from '../components/ui/Card'

const IMPACTS = [
  { value: 'low', label: 'Low: a minor inconvenience' },
  { value: 'medium', label: 'Medium: some people are blocked' },
  { value: 'high', label: 'High: many people are blocked' },
  { value: 'critical', label: 'Critical: the service is down' },
]

const NEXT = [
  ['Triage', 'The agent classifies the incident and sets its severity.'],
  ['Investigation', 'It collects logs and metrics and finds the matching runbook.'],
  ['Your approval', 'You review the proposed fix. Nothing runs without a yes from you.'],
  ['Verification', 'The agent checks that the service has recovered.'],
]

export default function NewIncident() {
  const navigate = useNavigate()
  const services = useFetch(getServiceHealth, [])
  const [form, setForm] = useState({ title: '', description: '', service: '', reporter: '', reported_impact: 'medium' })
  const [errors, setErrors] = useState({})
  const [busy, setBusy] = useState(false)
  const [submitError, setSubmitError] = useState(null)

  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }))

  function validate() {
    const e = {}
    if (form.title.trim().length < 5) e.title = 'Add a short title of at least 5 characters.'
    if (form.description.trim().length < 20) e.description = 'Describe what you are seeing in at least 20 characters so the agent has something to work with.'
    if (!form.service) e.service = 'Choose the affected service, or "Not sure".'
    return e
  }

  async function onSubmit(ev) {
    ev.preventDefault()
    const e = validate()
    setErrors(e)
    if (Object.keys(e).length) return
    setBusy(true)
    setSubmitError(null)
    try {
      const incident = await createIncident({ ...form, title: form.title.trim(), description: form.description.trim(), reporter: form.reporter.trim() })
      navigate(`/incidents/${incident.id}`)
    } catch (err) {
      setSubmitError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageHeader title="Report an incident" subtitle="Describe the problem. The agent takes it from here." />
      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <form onSubmit={onSubmit} noValidate className="space-y-4 p-4 sm:p-5">
            <Field label="Title" htmlFor="title" error={errors.title}>
              <input id="title" className={inputClass} placeholder="Checkout returns 502 errors" value={form.title} onChange={set('title')} />
            </Field>
            <Field label="What is happening?" htmlFor="description" error={errors.description} hint="Include error messages, when it started, and what changed recently.">
              <textarea id="description" rows={5} className={inputClass} value={form.description} onChange={set('description')} />
            </Field>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Affected service" htmlFor="service" error={errors.service}>
                <select id="service" className={inputClass} value={form.service} onChange={set('service')}>
                  <option value="">Choose a service</option>
                  {services.data?.map((s) => (
                    <option key={s.name} value={s.name}>
                      {s.name}
                    </option>
                  ))}
                  <option value="unknown">Not sure</option>
                </select>
              </Field>
              <Field label="How bad is it?" htmlFor="impact">
                <select id="impact" className={inputClass} value={form.reported_impact} onChange={set('reported_impact')}>
                  {IMPACTS.map((i) => (
                    <option key={i.value} value={i.value}>
                      {i.label}
                    </option>
                  ))}
                </select>
              </Field>
            </div>
            <Field label="Your name" htmlFor="reporter" hint="Optional. Helps the on-call engineer follow up.">
              <input id="reporter" className={inputClass} value={form.reporter} onChange={set('reporter')} />
            </Field>

            {submitError && (
              <p role="alert" className="rounded-md bg-crit/10 p-3 text-sm text-crit">
                Could not submit the incident. {submitError}
              </p>
            )}
            <div className="flex justify-end">
              <Button type="submit" loading={busy}>
                Submit incident
              </Button>
            </div>
          </form>
        </Card>

        <Card className="h-fit">
          <CardHeader title="What happens next" />
          <ol className="space-y-4 p-4">
            {NEXT.map(([title, text], i) => (
              <li key={title} className="flex gap-3">
                <span className="flex size-6 shrink-0 items-center justify-center rounded-full bg-brand/10 text-xs font-semibold text-brand">{i + 1}</span>
                <div>
                  <p className="text-sm font-medium">{title}</p>
                  <p className="text-sm text-muted">{text}</p>
                </div>
              </li>
            ))}
          </ol>
        </Card>
      </div>
    </>
  )
}
