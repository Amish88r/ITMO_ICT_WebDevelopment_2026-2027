import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const url = error.config?.url || ''
      if (!url.includes('/auth/token/login/')) {
        localStorage.removeItem('auth_token')
        localStorage.removeItem('auth_username')
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(error)
  },
)

export function extractErrorMessage(err, fallback = 'Произошла ошибка при обращении к серверу.') {
  const data = err?.response?.data
  if (!data) {
    return err?.message || fallback
  }
  if (typeof data === 'string') {
    return data.length < 300 ? data : fallback
  }
  if (data.detail) {
    return data.detail
  }
  if (Array.isArray(data.non_field_errors)) {
    return data.non_field_errors.join(' ')
  }
  if (typeof data === 'object') {
    return Object.entries(data)
      .map(([key, val]) => `${key}: ${Array.isArray(val) ? val.join(', ') : val}`)
      .join('; ')
  }
  return fallback
}

export default api
