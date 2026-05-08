<script setup lang="ts">
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationsStore } from '@/stores/notifications'
import RoleBadge from '@/components/ui/RoleBadge.vue'

const router  = useRouter()
const route   = useRoute()
const auth    = useAuthStore()
const notifs  = useNotificationsStore()

const navItems = [
  { path: '/admin/dashboard', label: 'ДАШБОРД',      icon: 'dashboard' },
  { path: '/admin/bookings',  label: 'БРОНИРОВАНИЯ', icon: 'bookings',  badge: true },
  { path: '/admin/events',    label: 'МЕРОПРИЯТИЯ',  icon: 'events' },
  { path: '/admin/visitors',  label: 'ПОСЕТИТЕЛИ',   icon: 'visitors' },
  { path: '/admin/zones',     label: 'ЗОНЫ',         icon: 'zones' },
  { path: '/admin/venue',     label: 'ЗАВЕДЕНИЕ',    icon: 'venue',     ownerOnly: true },
]

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <aside class="sidebar">
    <!-- Logo -->
    <div class="sidebar-logo">
      <div class="logo-dot-bg" />
      <div class="logo-text">КОМИКС</div>
      <div class="logo-sub">ПАНЕЛЬ УПРАВЛЕНИЯ</div>
    </div>

    <!-- Nav -->
    <nav class="sidebar-nav">
      <template v-for="item in navItems" :key="item.path">
        <RouterLink
          v-if="!item.ownerOnly || auth.isOwner"
          :to="item.path"
          class="nav-item"
          :class="{ active: route.path === item.path }"
        >
          <!-- Icons -->
          <svg class="nav-icon" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.8">
            <template v-if="item.icon === 'dashboard'">
              <rect x="1" y="1" width="7" height="7"/><rect x="10" y="1" width="7" height="7"/>
              <rect x="1" y="10" width="7" height="7"/><rect x="10" y="10" width="7" height="7"/>
            </template>
            <template v-else-if="item.icon === 'bookings'">
              <rect x="2" y="1" width="14" height="16"/><line x1="5" y1="6" x2="13" y2="6"/>
              <line x1="5" y1="9" x2="13" y2="9"/><line x1="5" y1="12" x2="9" y2="12"/>
            </template>
            <template v-else-if="item.icon === 'events'">
              <rect x="1" y="3" width="16" height="14"/><line x1="5" y1="1" x2="5" y2="5"/>
              <line x1="13" y1="1" x2="13" y2="5"/><line x1="1" y1="8" x2="17" y2="8"/>
            </template>
            <template v-else-if="item.icon === 'visitors'">
              <circle cx="9" cy="6" r="4"/><path d="M1 17c0-4 3.6-7 8-7s8 3 8 7"/>
            </template>
            <template v-else-if="item.icon === 'zones'">
              <rect x="1" y="1" width="7" height="10"/><rect x="10" y="1" width="7" height="6"/>
              <rect x="10" y="9" width="7" height="8"/><rect x="1" y="13" width="7" height="4"/>
            </template>
            <template v-else-if="item.icon === 'venue'">
              <path d="M1 17 L9 2 L17 17"/><line x1="1" y1="17" x2="17" y2="17"/>
              <rect x="6" y="10" width="6" height="7"/>
            </template>
          </svg>
          <span class="nav-label">{{ item.label }}</span>
          <span v-if="item.badge && notifs.newBookingsCount > 0" class="nav-badge">
            {{ notifs.newBookingsCount }}
          </span>
        </RouterLink>
      </template>
    </nav>

    <!-- User footer -->
    <div class="sidebar-footer">
      <div class="user-row">
        <div class="user-avatar">{{ auth.role?.[0]?.toUpperCase() ?? 'A' }}</div>
        <div class="user-info">
          <div class="user-name">{{ auth.role === 'owner' ? 'Владелец' : 'Администратор' }}</div>
          <RoleBadge :role="auth.role ?? 'admin'" />
        </div>
      </div>
      <button class="logout-btn" @click="logout">ВЫЙТИ</button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 220px; flex-shrink: 0;
  background: var(--a-bk2); border-right: 3px solid var(--a-border);
  display: flex; flex-direction: column; height: 100vh; overflow: hidden; z-index: 50;
}
.sidebar-logo {
  padding: 1.2rem 1.2rem 0.8rem;
  border-bottom: 3px solid var(--a-border);
  background: var(--a-bk); position: relative; overflow: hidden;
}
.logo-dot-bg {
  position: absolute; inset: 0;
  background-image: radial-gradient(circle, rgba(255,85,0,0.06) 1.5px, transparent 1.5px);
  background-size: 16px 16px; pointer-events: none;
}
.logo-text {
  font-family: 'Barlow Condensed', sans-serif; font-weight: 800;
  font-size: 2rem; letter-spacing: 6px; color: var(--a-or);
  text-shadow: 3px 3px 0 rgba(0,0,0,0.5); line-height: 1; position: relative; z-index: 1;
}
.logo-sub {
  font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.48rem; letter-spacing: 3px; text-transform: uppercase;
  color: rgba(250,247,242,0.3); margin-top: 0.2rem; position: relative; z-index: 1;
}
.sidebar-nav { flex: 1; overflow-y: auto; padding: 0.5rem 0; }
.nav-item {
  display: flex; align-items: center; gap: 0.7rem;
  padding: 0.65rem 1.2rem; cursor: pointer;
  font-family: 'Barlow Condensed', sans-serif; font-weight: 700;
  font-size: 0.82rem; letter-spacing: 2px; color: var(--a-muted);
  border-left: 3px solid transparent;
  transition: all 0.15s; text-decoration: none;
}
.nav-item:hover { color: var(--a-wh); background: rgba(255,85,0,0.06); }
.nav-item.active {
  color: var(--a-wh); border-left-color: var(--a-or);
  background: rgba(255,85,0,0.12);
}
.nav-icon { width: 18px; height: 18px; flex-shrink: 0; }
.nav-label { flex: 1; }
.nav-badge {
  background: var(--a-rd); color: #fff;
  font-family: 'Barlow Condensed', sans-serif; font-weight: 800;
  font-size: 0.7rem; padding: 0.05rem 0.45rem;
  border: 2px solid var(--a-bk); min-width: 20px; text-align: center;
}
.sidebar-footer {
  border-top: 3px solid var(--a-border);
  padding: 0.9rem 1.2rem; background: var(--a-bk);
}
.user-row { display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.6rem; }
.user-avatar {
  width: 34px; height: 34px; background: var(--a-or);
  border: 2px solid var(--a-bk);
  display: flex; align-items: center; justify-content: center;
  font-family: 'Barlow Condensed', sans-serif; font-weight: 800;
  font-size: 1rem; color: var(--a-bk); flex-shrink: 0;
}
.user-info { min-width: 0; }
.user-name {
  font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.82rem; color: var(--a-wh);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.logout-btn {
  width: 100%; padding: 0.4rem;
  background: transparent; border: 2px solid var(--a-border);
  color: var(--a-muted); cursor: pointer;
  font-family: 'Barlow Condensed', sans-serif; font-weight: 700;
  font-size: 0.72rem; letter-spacing: 2px; transition: all 0.12s;
}
.logout-btn:hover { border-color: var(--a-rd); color: var(--a-rd); }
</style>
