import api from './index'

export const login = (login: string, password: string) =>
  api.post('/api/v1/auth/login', { login, password })
