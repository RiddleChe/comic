<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { login } from '@/api/auth'

const router = useRouter()
const auth   = useAuthStore()

const loginVal = ref('')
const password = ref('')
const error    = ref('')
const loading  = ref(false)

async function submit() {
  if (!loginVal.value || !password.value) return
  error.value = ''
  loading.value = true
  try {
    const res = await login(loginVal.value, password.value)
    auth.setToken(res.data.access_token)
    router.push('/admin/dashboard')
  } catch (e: any) {
    error.value = e.response?.status === 401
      ? 'Неверный логин или пароль'
      : 'Ошибка сервера. Попробуйте позже.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="speedlines" />
    <div class="bg-text">ВХОД</div>

    <div class="login-card">
      <div class="card-caption">АВТОРИЗАЦИЯ</div>
      <div class="card-logo">КОМИКС</div>
      <div class="card-sub">ПАНЕЛЬ УПРАВЛЕНИЯ</div>

      <form @submit.prevent="submit" class="login-form">
        <div class="field">
          <label class="field-label">ЛОГИН</label>
          <input v-model="loginVal" type="text" class="field-input" placeholder="owner" autocomplete="username" />
        </div>
        <div class="field">
          <label class="field-label">ПАРОЛЬ</label>
          <input v-model="password" type="password" class="field-input" placeholder="••••••••" autocomplete="current-password" />
        </div>
        <div v-if="error" class="error-msg">{{ error }}</div>
        <button type="submit" class="login-btn" :disabled="loading">
          {{ loading ? 'ВХОДИМ...' : 'ВОЙТИ' }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh; background: #09090F;
  display: flex; align-items: center; justify-content: center;
  position: relative; overflow: hidden;
}
.speedlines {
  position: absolute; inset: 0;
  background: repeating-conic-gradient(rgba(255,85,0,0.04) 0deg 1.2deg, transparent 1.2deg 5deg);
  pointer-events: none;
}
.bg-text {
  position: absolute; font-family: 'Barlow Condensed', sans-serif; font-weight: 800;
  font-size: 22vw; color: transparent;
  -webkit-text-stroke: 2px rgba(255,85,0,0.06);
  line-height: 1; user-select: none; pointer-events: none;
  top: 50%; transform: translateY(-50%);
}
.login-card {
  position: relative; z-index: 1;
  background: #13131F; border: 4px solid #FF5500;
  box-shadow: 8px 8px 0 #09090F;
  padding: 2.5rem 2rem; width: 100%; max-width: 380px;
}
.card-caption {
  display: inline-block; background: #FFD000; color: #09090F;
  font-family: 'Oswald', sans-serif; font-weight: 700;
  font-size: 0.6rem; letter-spacing: 2.5px; text-transform: uppercase;
  padding: 0.2rem 0.8rem; border: 2.5px solid #09090F;
  margin-bottom: 1rem;
}
.card-logo {
  font-family: 'Barlow Condensed', sans-serif; font-weight: 800;
  font-size: 3.5rem; letter-spacing: 6px; color: #FF5500;
  text-shadow: 4px 4px 0 rgba(0,0,0,0.5); line-height: 1;
}
.card-sub {
  font-family: 'Oswald', sans-serif; font-size: 0.55rem;
  letter-spacing: 3px; text-transform: uppercase;
  color: rgba(250,247,242,0.3); margin-bottom: 2rem;
}
.login-form { display: flex; flex-direction: column; gap: 0; }
.field { margin-bottom: 1rem; }
.field-label {
  display: block; font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.65rem; letter-spacing: 2.5px; text-transform: uppercase;
  color: rgba(250,247,242,0.38); margin-bottom: 0.35rem;
}
.field-input {
  width: 100%; background: #0F0F1C; border: 2px solid #1E1E30;
  color: #FAF7F2; font-family: 'Oswald', sans-serif; font-size: 0.9rem;
  padding: 0.55rem 0.85rem; outline: none; transition: border-color 0.15s;
}
.field-input:focus { border-color: #FF5500; }
.error-msg {
  font-family: 'Oswald', sans-serif; font-size: 0.8rem;
  color: #ff6b6b; margin-bottom: 0.5rem;
}
.login-btn {
  width: 100%; padding: 0.7rem;
  background: #FF5500; color: #09090F;
  font-family: 'Barlow Condensed', sans-serif; font-weight: 800;
  font-size: 1.1rem; letter-spacing: 3px;
  border: 2.5px solid #09090F; box-shadow: 4px 4px 0 #09090F;
  cursor: pointer; transition: all 0.15s; margin-top: 0.5rem;
}
.login-btn:hover:not(:disabled) { transform: translate(-2px,-2px); box-shadow: 6px 6px 0 #09090F; background: #FFD000; }
.login-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
