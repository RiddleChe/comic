import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    // Client
    { path: '/',        component: () => import('@/views/client/HomePage.vue') },
    { path: '/events',  component: () => import('@/views/client/EventsPage.vue') },
    { path: '/booking', component: () => import('@/views/client/BookingPage.vue') },

    // Auth
    { path: '/login', component: () => import('@/views/admin/LoginPage.vue') },

    // Admin
    {
      path: '/admin',
      component: () => import('@/components/admin/AdminLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        { path: '',          redirect: '/admin/dashboard' },
        { path: 'dashboard', component: () => import('@/views/admin/DashboardPage.vue') },
        { path: 'bookings',  component: () => import('@/views/admin/BookingsPage.vue') },
        { path: 'events',    component: () => import('@/views/admin/EventsPage.vue') },
        { path: 'visitors',  component: () => import('@/views/admin/VisitorsPage.vue') },
        { path: 'zones',     component: () => import('@/views/admin/ZonesPage.vue') },
        { path: 'venue',     component: () => import('@/views/admin/VenuePage.vue'), meta: { requiresOwner: true } },
      ],
    },

    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(to => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isLoggedIn) return '/login'
  if (to.meta.requiresOwner && !auth.isOwner) return '/admin/dashboard'
})

export default router
