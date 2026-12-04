import client from './client'
import { USE_MOCK } from '../utils/constants'
import * as mock from './mock/store'

// Each call uses the mock when VITE_USE_MOCK=true, else the FastAPI backend.
const call = (mockFn, realFn) => (...args) => (USE_MOCK ? mockFn(...args) : realFn(...args))
const data = (p) => p.then((r) => r.data)

export const listIncidents = call(mock.listIncidents, (params) => data(client.get('/api/incidents', { params })))
export const getIncident = call(mock.getIncident, (id) => data(client.get(`/api/incidents/${id}`)))
export const createIncident = call(mock.createIncident, (body) => data(client.post('/api/incidents', body)))
export const getInvestigation = call(mock.getInvestigation, (id) => data(client.get(`/api/incidents/${id}/investigation`)))
export const approveAction = call(mock.approveAction, (id, body) => data(client.post(`/api/incidents/${id}/approve`, body)))
export const rejectAction = call(mock.rejectAction, (id, body) => data(client.post(`/api/incidents/${id}/reject`, body)))
export const getExecution = call(mock.getExecution, (id) => data(client.get(`/api/incidents/${id}/execution`)))
