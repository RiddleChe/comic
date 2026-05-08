import api from './index'

export const getVenue = () => api.get('/api/v1/venue')
export const updateVenue = (data: any) => api.patch('/api/v1/admin/venue', data)
