import api from './index'

export const getPublicEvents = (params?: any) => api.get('/api/v1/events', { params })
export const getPublicEvent  = (id: string)   => api.get(`/api/v1/events/${id}`)
export const getCategories   = ()             => api.get('/api/v1/event-categories')

export const registerForEvent = (eventId: string, data: { name: string; phone: string }) =>
  api.post(`/api/v1/events/${eventId}/register`, data)

export const cancelRegistration = (regId: string, phone: string) =>
  api.delete(`/api/v1/registrations/${regId}`, { params: { phone } })

// Admin
export const adminGetEvents  = ()             => api.get('/api/v1/admin/events')
export const adminCreateEvent = (data: any)   => api.post('/api/v1/admin/events', data)
export const adminUpdateEvent = (id: string, data: any) => api.patch(`/api/v1/admin/events/${id}`, data)
export const adminPublishEvent = (id: string) => api.patch(`/api/v1/admin/events/${id}/publish`)
export const adminDeleteEvent  = (id: string) => api.delete(`/api/v1/admin/events/${id}`)

export const getEventRegistrations = (eventId: string) =>
  api.get(`/api/v1/admin/events/${eventId}/registrations`)

export const updateAttendance = (regId: string, attended: boolean) =>
  api.patch(`/api/v1/admin/registrations/${regId}/attendance`, { attended })

export const markRegistrationSeen = (regId: string) =>
  api.post(`/api/v1/admin/registrations/${regId}/mark-seen`)

export const adminGetCategories    = ()             => api.get('/api/v1/event-categories')
export const adminCreateCategory   = (name: string) => api.post('/api/v1/admin/event-categories', { name })
export const adminDeleteCategory   = (id: string)   => api.delete(`/api/v1/admin/event-categories/${id}`)
