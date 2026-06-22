import axios from 'axios'

import { useAuthStore } from '../context/store'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const apiClient = axios.create({ baseURL: BASE_URL })

apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)

export const authAPI = {
  signup: (data) => apiClient.post('/auth/signup', data).then((r) => r.data),
  login: (data) => apiClient.post('/auth/login', data).then((r) => r.data),
  google: (credential) => apiClient.post('/auth/google', { credential }).then((r) => r.data),
  forgotPassword: (data) => apiClient.post('/auth/forgot-password', data).then((r) => r.data),
  verifyOtpReset: (data) => apiClient.post('/auth/verify-otp-reset', data).then((r) => r.data),
  verifyEmail: (data) => apiClient.post('/auth/verify-email', data).then((r) => r.data),
}

export const productsAPI = {
  list: (params) => apiClient.get('/products/', { params }).then((r) => r.data),
  homepage: () => apiClient.get('/products/homepage').then((r) => r.data),
  recommendations: () => apiClient.get('/products/recommendations').then((r) => r.data),
  detail: (id) => apiClient.get(`/products/${id}`).then((r) => r.data),
  categories: () => apiClient.get('/categories/').then((r) => r.data),
}

export const cartAPI = {
  get: () => apiClient.get('/cart/').then((r) => r.data),
  add: (data) => apiClient.post('/cart/add', data).then((r) => r.data),
  update: (itemId, data) => apiClient.patch(`/cart/${itemId}`, data).then((r) => r.data),
  remove: (itemId) => apiClient.delete(`/cart/${itemId}`).then((r) => r.data),
  clear: () => apiClient.delete('/cart/').then((r) => r.data),
}

export const discountsAPI = {
  validate: (data) => apiClient.post('/discounts/validate', data).then((r) => r.data),
}

export const ordersAPI = {
  place: (data) => apiClient.post('/orders/place', data).then((r) => r.data),
  myOrders: () => apiClient.get('/orders/my-orders').then((r) => r.data),
}

export const aiAPI = {
  scanOrderList: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient
      .post('/ai/scan-order-list', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
      .then((r) => r.data)
  },
  supportChat: (data) => apiClient.post('/ai/support-chat', data).then((r) => r.data),
}

export const adminAPI = {
  dashboard: () => apiClient.get('/admin/dashboard').then((r) => r.data),
  users: (params) => apiClient.get('/admin/users', { params }).then((r) => r.data),
  updateUser: (userId, data) => apiClient.patch(`/admin/users/${userId}`, data).then((r) => r.data),
  createProduct: (data) => apiClient.post('/admin/products', data).then((r) => r.data),
  updateProduct: (productId, data) => apiClient.patch(`/admin/products/${productId}`, data).then((r) => r.data),
  listDiscounts: () => apiClient.get('/admin/discounts').then((r) => r.data),
  createDiscount: (data) => apiClient.post('/admin/discounts', data).then((r) => r.data),
}
