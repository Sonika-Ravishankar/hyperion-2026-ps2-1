import client from './client'
import { USE_MOCK } from '../utils/constants'
import * as mock from './mock/store'

export const getSummary = () =>
  USE_MOCK ? mock.getSummary() : client.get('/api/dashboard/summary').then((r) => r.data)

export const getServiceHealth = () =>
  USE_MOCK ? mock.getServiceHealth() : client.get('/api/services/health').then((r) => r.data)
