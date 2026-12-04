
import client from './client'
import { USE_MOCK } from '../utils/constants'
import * as mock from './mock/store'

const call = (mockFn, realFn) => (...args) =>
  USE_MOCK ? mockFn(...args) : realFn(...args)

const data = (promise) => promise.then((response) => response.data)

export const listIncidents = call(
  mock.listIncidents,
  (params) => data(client.get('/incidents', { params }))
)

export const getIncident = call(
  mock.getIncident,
  (id) => data(client.get(`/incidents/${id}`))
)

export const createIncident = call(
  mock.createIncident,
  (body) => data(client.post('/incidents', body))
)

export const getInvestigation = call(
  mock.getInvestigation,
  (id) => data(client.post(`/incidents/${id}/triage`))
)

export const approveAction = call(
  mock.approveAction,
  (id, body) => data(
    client.post(`/incidents/${id}/runbook/execute?approved=true`)
  )
)

export const rejectAction = call(
  mock.rejectAction,
  (id) => Promise.reject(
    new Error('Rejection is not supported by the current backend API')
  )
)

export const getExecution = call(
  mock.getExecution,
  (id) => data(client.get(`/incidents/${id}`))
)
