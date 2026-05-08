import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

function decodeJwt(token: string): any {
  try {
    const base64 = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(base64))
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const role  = ref<string | null>(null)

  if (token.value) {
    const payload = decodeJwt(token.value)
    role.value = payload?.role ?? null
  }

  const isLoggedIn = computed(() => !!token.value)
  const isOwner    = computed(() => role.value === 'owner')

  function setToken(t: string) {
    token.value = t
    localStorage.setItem('token', t)
    const payload = decodeJwt(t)
    role.value = payload?.role ?? null
  }

  function logout() {
    token.value = null
    role.value  = null
    localStorage.removeItem('token')
  }

  return { token, role, isLoggedIn, isOwner, setToken, logout }
})
