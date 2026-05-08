<script setup lang="ts">
import AdminSidebar from './AdminSidebar.vue'
import AdminTopbar from './AdminTopbar.vue'
import { useRoute } from 'vue-router'
import { computed } from 'vue'

const route = useRoute()

const titles: Record<string, string> = {
  '/admin/dashboard': 'ДАШБОРД',
  '/admin/bookings':  'БРОНИРОВАНИЯ',
  '/admin/events':    'МЕРОПРИЯТИЯ',
  '/admin/visitors':  'ПОСЕТИТЕЛИ',
  '/admin/zones':     'ЗОНЫ',
  '/admin/venue':     'ЗАВЕДЕНИЕ',
}
const currentTitle = computed(() => titles[route.path] ?? 'ПАНЕЛЬ УПРАВЛЕНИЯ')
</script>

<template>
  <div class="admin-layout">
    <AdminSidebar />
    <div class="admin-main">
      <AdminTopbar :title="currentTitle" />
      <main class="admin-content">
        <div class="bg-dot" />
        <div class="admin-inner">
          <RouterView />
        </div>
      </main>
    </div>
  </div>
</template>

<style scoped>
.admin-layout { display: flex; height: 100vh; overflow: hidden; background: var(--a-bk); }
.admin-main { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.admin-content { flex: 1; overflow-y: auto; position: relative; background: var(--a-bk); }
.bg-dot {
  position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background-image: radial-gradient(circle, rgba(255,85,0,0.025) 1.5px, transparent 1.5px);
  background-size: 24px 24px;
}
.admin-inner { position: relative; z-index: 1; padding: 1.8rem 2rem; }
</style>
