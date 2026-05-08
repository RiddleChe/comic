import api from './index'

export const checkIn = (data: {
  booking_id?: string; tariff_type: string
  name?: string; phone?: string; zone_id?: string; guests_count?: number
}) => api.post('/api/v1/admin/visits/check-in', data)

export const checkOut = (visitId: string) =>
  api.post(`/api/v1/admin/visits/${visitId}/check-out`)

export const getActiveVisits = () =>
  api.get('/api/v1/admin/visits', { params: { status: 'in_progress' } })

export const getVisitCalculation = (visitId: string) =>
  api.get(`/api/v1/admin/visits/${visitId}/calculation`)

export const getDashboard = () => api.get('/api/v1/admin/dashboard')
