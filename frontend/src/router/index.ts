import { createRouter, createWebHistory } from 'vue-router'
import type { RouteLocationNormalized, RouteRecordRaw, Router } from 'vue-router'

import { onSessionExpired } from '@/api'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { useSessionStore } from '@/stores/session'

export const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: DefaultLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('@/views/HomeView.vue'),
        meta: { titleKey: 'home.title' },
      },
      {
        path: 'schedule',
        name: 'schedule',
        component: () => import('@/views/ScheduleView.vue'),
        meta: { titleKey: 'schedule.title' },
      },
      {
        path: 'sessions',
        name: 'sessions',
        component: () => import('@/views/SessionsView.vue'),
        meta: { titleKey: 'sessions.title' },
      },
      {
        path: 'climbing',
        name: 'climbing',
        component: () => import('@/views/ClimbingView.vue'),
        meta: { titleKey: 'climbing.title' },
      },
      {
        path: 'locations',
        name: 'locations',
        component: () => import('@/views/LocationsView.vue'),
        meta: { titleKey: 'resources.locations.title' },
      },
      {
        path: 'locations/:id(\\d+)',
        name: 'location',
        component: () => import('@/views/LocationView.vue'),
        meta: { titleKey: 'resources.locations.detailTitle' },
      },
      {
        path: 'settings',
        name: 'settings',
        component: () => import('@/views/SettingsView.vue'),
        meta: { titleKey: 'settings.title' },
      },
      {
        path: 'settings/privacy',
        name: 'privacy',
        component: () => import('@/views/PrivacyView.vue'),
        meta: { titleKey: 'privacy.title' },
      },
    ],
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { titleKey: 'login.title' },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { titleKey: 'common.notFound' },
  },
]

function requiresAuthentication(route: RouteLocationNormalized): boolean {
  return route.matched.some((record) => record.meta.requiresAuth === true)
}

function redirectToLogin(
  router: Router,
  route: RouteLocationNormalized,
  expired = false,
): void {
  if (route.name === 'login') {
    return
  }

  void router.replace({
    name: 'login',
    query: {
      redirect: route.fullPath,
      ...(expired ? { reason: 'expired' } : {}),
    },
  })
}

export function installAuthRouting(router: Router): () => void {
  const removeGuard = router.beforeEach(async (to) => {
    if (!requiresAuthentication(to)) {
      return true
    }

    const session = useSessionStore()
    if (await session.restoreSession()) {
      return true
    }

    return { name: 'login', query: { redirect: to.fullPath } }
  })

  const removeExpirationListener = onSessionExpired((detail) => {
    const path = new URL(detail.url, 'http://climbapp.local').pathname
    if (path === '/api/auth/login' || path === '/api/auth/csrf') {
      return
    }

    const session = useSessionStore()
    if (path === '/api/auth/me' && session.status !== 'authenticated') {
      return
    }

    session.expire()
    redirectToLogin(router, router.currentRoute.value, true)
  })

  return () => {
    removeGuard()
    removeExpirationListener()
  }
}

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})
