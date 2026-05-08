import api from './index'

export const createBooking = (data: {
  name: string; phone: string; zone_id: string
  start_time: string; duration_min: number; guests_count: number
}) => api.post('/api/v1/bookings', data)

export const cancelBooking = (id: string, phone: string) =>
  api.delete(`/api/v1/bookings/${id}`, { params: { phone } })

// Admin
export const adminGetBookings = (params?: any) => api.get('/api/v1/admin/bookings', { params })
export const adminUpdateBooking = (id: string, status: string) =>
  api.patch(`/api/v1/admin/bookings/${id}`, { status })
export const adminMarkBookingSeen = (id: string) =>
  api.post(`/api/v1/admin/bookings/${id}/mark-seen`)
