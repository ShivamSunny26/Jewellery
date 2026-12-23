const API = import.meta.env.VITE_API_URL
  || (import.meta.env.PROD
    ? 'https://jewellery-ctnt.onrender.com/api/v1'
    : '/api/v1')

let csrfToken = null
let csrfPromise = null

async function getCsrfToken() {
  if (csrfToken) return csrfToken
  if (!csrfPromise) {
    csrfPromise = fetch(`${API}/admin/csrf`, { credentials: 'include', cache: 'no-store' })
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to establish a secure admin session. Please sign in again.')
        const data = await res.json()
        csrfToken = data.csrf_token
        if (!csrfToken) throw new Error('The server did not provide a CSRF token.')
        return csrfToken
      })
      .finally(() => { csrfPromise = null })
  }
  return csrfPromise
}

async function request(path, options = {}, timeoutMs = 30000) {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs)

  try {
    const method = (options.method || 'GET').toUpperCase()
    const isLogin = path === '/admin/login'
    const headers = options.body instanceof FormData
      ? { ...options.headers }
      : { 'Content-Type': 'application/json', ...options.headers }

    if (!['GET', 'HEAD', 'OPTIONS'].includes(method) && !isLogin) {
      headers['X-CSRF-Token'] = await getCsrfToken()
    }

    const res = await fetch(`${API}${path}`, {
      credentials: 'include',
      ...options,
      headers,
      signal: controller.signal,
      cache: 'no-store'
    })

    if (isLogin && res.ok) {
      csrfToken = res.headers.get('X-CSRF-Token')
    }
    if (path === '/admin/logout' && res.ok) csrfToken = null
    if (path === '/admin/change-password' && res.ok) csrfToken = null

    if (res.status === 401) {
      csrfToken = null
      window.dispatchEvent(new Event('auth:401'))
      const err = new Error('Not authenticated. Please sign in again.')
      err.status = 401
      throw err
    }
    if (!res.ok) {
      const body = await res.json().catch(() => ({}))
      if (res.status === 413) {
        throw new Error('The selected file exceeds the upload size limit. Choose a smaller file and try again.')
      }
      throw new Error(body.detail || `Request failed (${res.status})`)
    }
    if (res.status === 204) return null
    return res.json()
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('The server did not respond within 30 seconds. Please try again; if this continues, check the backend service.')
    }
    if (err instanceof TypeError) {
      throw new Error('Could not reach the backend. Check the backend service and your internet connection.')
    }
    throw err
  } finally {
    window.clearTimeout(timeoutId)
  }
}

export const api = {
  login: (u, p) => request('/admin/login', { method: 'POST', body: JSON.stringify({ username: u, password: p }) }),
  logout: () => request('/admin/logout', { method: 'POST' }),
  me: () => request('/admin/me'),
  changePassword: (current_password, new_password) =>
    request('/admin/change-password', { method: 'POST', body: JSON.stringify({ current_password, new_password }) }),
  updateProfile: (full_name) => request('/admin/me', { method: 'PUT', body: JSON.stringify({ full_name }) }),
  stats: () => request('/admin/stats'),
  shopSettings: () => request('/shop-settings/admin'),
  banners: () => request('/admin/banners'),
  createBanner: (data) => request('/admin/banners', { method: 'POST', body: JSON.stringify(data) }),
  updateBanner: (id, data) => request(`/admin/banners/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  uploadBannerImage: (id, file) => {
    const fd = new FormData()
    fd.append('file', file)
    return request(`/admin/banners/${id}/image`, { method: 'POST', body: fd })
  },
  deleteBanner: (id) => request(`/admin/banners/${id}`, { method: 'DELETE' }),
  updateShopSettings: (data) => request('/shop-settings/admin', { method: 'PUT', body: JSON.stringify(data) }),

  recommendationConfigs: () => request('/admin/recommendations/config'),
  saveRecommendationConfig: (slot, data) => request('/admin/recommendations/config/' + encodeURIComponent(slot), { method: 'PUT', body: JSON.stringify(data) }),
  adminOccasions: () => request('/admin/recommendations/occasions'),
  createOccasion: (data) => request('/admin/recommendations/occasions', { method: 'POST', body: JSON.stringify(data) }),
  updateOccasion: (id, data) => request('/admin/recommendations/occasions/' + id, { method: 'PUT', body: JSON.stringify(data) }),
  assignedOccasionProducts: (id) => request('/admin/recommendations/occasions/' + id + '/products'),
  assignOccasionProducts: (id, ornament_ids) => request('/admin/recommendations/occasions/' + id + '/products', { method: 'PUT', body: JSON.stringify({ ornament_ids }) }),
  recommendationOverrides: (slot) => request('/admin/recommendations/overrides' + (slot ? '?slot_key=' + encodeURIComponent(slot) : '')),
  createRecommendationOverride: (data) => request('/admin/recommendations/overrides', { method: 'POST', body: JSON.stringify(data) }),
  deleteRecommendationOverride: (id) => request('/admin/recommendations/overrides/' + id, { method: 'DELETE' }),

  ornaments: () => request('/admin/ornaments'),
  ornament: (id) => request(`/admin/ornaments/${id}`),
  createOrnament: (data) => request('/admin/ornaments', { method: 'POST', body: JSON.stringify(data) }),
  updateOrnament: (id, data) => request(`/admin/ornaments/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteOrnament: (id) => request(`/admin/ornaments/${id}`, { method: 'DELETE' }),
  setVisibility: (id, isVisible) => request(`/admin/ornaments/${id}/visibility`, { method: 'PATCH', body: JSON.stringify({ is_visible: isVisible }) }),
  uploadMedia: (id, mediaType, file) => {
    const fd = new FormData()
    fd.append('media_type', mediaType)
    fd.append('file', file)
    return request(`/admin/ornaments/${id}/media`, { method: 'POST', body: fd })
  },
  deleteMedia: (mediaId) => request(`/admin/media/${mediaId}`, { method: 'DELETE' }),

  categories: () => request('/admin/categories'),
  createCategory: (data) => request('/admin/categories', { method: 'POST', body: JSON.stringify(data) }),
  updateCategory: (id, data) => request(`/admin/categories/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteCategory: (id) => request(`/admin/categories/${id}`, { method: 'DELETE' }),

  rateHistory: (metal) => request(`/admin/rates/history?metal=${metal}&limit=30`),
  setRate: (data) => request('/admin/rates', { method: 'POST', body: JSON.stringify(data) }),
  currentRates: () => request('/rates/current'),
  rateHistoryPublic: (days = 30) => request(`/rates/history?days=${days}`),

  enquiries: (status) => request(`/admin/enquiries${status ? `?status=${status}` : ''}`),
  setEnquiryStatus: (id, status) => request(`/admin/enquiries/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) })
}
