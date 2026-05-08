import api from './index'

export const getVisitors     = ()                   => api.get('/api/v1/admin/visitors')
export const getVisitorById  = (id: string)         => api.get(`/api/v1/admin/visitors/${id}`)
