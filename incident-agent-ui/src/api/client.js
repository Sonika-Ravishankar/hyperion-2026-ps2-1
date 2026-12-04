
import axios from 'axios'

const client = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL ||
    'http://localhost:8000/api/v1',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
})

// Handle API errors and show readable messages.
client.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error.response?.data?.detail

    const message =
      (typeof detail === 'string' && detail) ||
      (error.response
        ? `Server responded with ${error.response.status}`
        : 'Cannot reach the backend. Is it running?')

    return Promise.reject(new Error(message))
  }
)

export default client
