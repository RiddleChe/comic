<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useNotificationsStore } from '@/stores/notifications'

defineProps<{ title: string }>()
const router = useRouter()
const notifs = useNotificationsStore()
</script>

<template>
  <header class="topbar">
    <div class="topbar-left">
      <div class="accent-dot" />
      <span class="topbar-title">{{ title }}</span>
    </div>
    <div class="topbar-right">
      <button
        v-if="notifs.newBookingsCount > 0"
        class="alert-btn"
        @click="router.push('/admin/bookings')"
      >
        <span class="blink-dot" />
        {{ notifs.newBookingsCount }} НОВЫХ ЗАЯВОК
      </button>
    </div>
  </header>
</template>

<style scoped>
.topbar {
  height: 52px; flex-shrink: 0;
  background: var(--a-bk2); border-bottom: 3px solid var(--a-border);
  display: flex; align-items: center; padding: 0 1.5rem;
  justify-content: space-between;
}
.topbar-left { display: flex; align-items: center; gap: 0.6rem; }
.accent-dot { width: 8px; height: 8px; background: var(--a-or); }
.topbar-title {
  font-family: 'Barlow Condensed', sans-serif; font-weight: 700;
  font-size: 0.8rem; letter-spacing: 3px; color: rgba(250,247,242,0.35);
}
.topbar-right { display: flex; align-items: center; gap: 1rem; }
.alert-btn {
  display: flex; align-items: center; gap: 0.4rem;
  background: rgba(196,18,48,0.12); border: 2px solid rgba(196,18,48,0.4);
  color: #ff6b6b; cursor: pointer; padding: 0.25rem 0.7rem;
  font-family: 'Barlow Condensed', sans-serif; font-weight: 700;
  font-size: 0.7rem; letter-spacing: 1.5px; transition: all 0.15s;
}
.alert-btn:hover { background: rgba(196,18,48,0.2); }
.blink-dot {
  width: 7px; height: 7px; background: var(--a-rd);
  display: inline-block; animation: blink 1.2s infinite;
}
@keyframes blink { 0%,100% { opacity: 1; } 50% { opacity: 0.2; } }
</style>
