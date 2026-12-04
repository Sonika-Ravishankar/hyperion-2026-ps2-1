import axios from 'axios'

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 15000,
})

// Every failure reaches the UI as a plain Error with a readable message.
client.interceptors.response.use(
  (res) => res,
  (err) => {
    const detail = err.response?.data?.detail
    const message =
      (typeof detail === 'string' && detail) ||
      (err.response ? `Server responded with ${err.response.status}` : 'Cannot reach the backend. Is it running?')
    return Promise.reject(new Error(message))
  }
)

export default client
