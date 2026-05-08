import api from './index'

export const getZones = () => api.get('/api/v1/zones')
export const getZoneAvailability = (id: string, date: string) =>
  api.get(`/api/v1/zones/${id}/availability`, { params: { date } })

// Admin (owner only)
export const adminGetZones    = ()                     => api.get('/api/v1/admin/zones')
export const adminCreateZone  = (data: any)            => api.post('/api/v1/admin/zones', data)
export const adminUpdateZone  = (id: string, data: any) => api.patch(`/api/v1/admin/zones/${id}`, data)
export const adminDeleteZone  = (id: string)           => api.delete(`/api/v1/admin/zones/${id}`)
