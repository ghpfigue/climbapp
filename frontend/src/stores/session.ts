import { defineStore } from 'pinia'
import { ref } from 'vue'

import { apiClient } from '@/api'
import type { components } from '@/api'

export type SessionUser = components['schemas']['SessionUser']
export type SessionStatus = 'unknown' | 'checking' | 'authenticated' | 'unauthenticated'
export type LoginError = 'invalid' | 'rateLimited' | 'unavailable'
export type LoginResult = { ok: true } | { ok: false; error: LoginError }

export const useSessionStore = defineStore('session', () => {
  const user = ref<SessionUser | null>(null)
  const csrfToken = ref('')
  const status = ref<SessionStatus>('unknown')
  let sessionRequest: Promise<boolean> | null = null
  let csrfRequest: Promise<string> | null = null

  async function restoreSession(): Promise<boolean> {
    if (status.value === 'authenticated') {
      return true
    }
    if (status.value === 'unauthenticated') {
      return false
    }
    if (sessionRequest) {
      return sessionRequest
    }

    status.value = 'checking'
    sessionRequest = (async () => {
      try {
        const { data, response } = await apiClient.GET('/api/auth/me')

        if (data) {
          user.value = data
          status.value = 'authenticated'
          return true
        }

        status.value = response.status === 401 ? 'unauthenticated' : 'unknown'
        return false
      } catch {
        status.value = 'unknown'
        return false
      }
    })()

    try {
      return await sessionRequest
    } finally {
      sessionRequest = null
    }
  }

  async function getCsrfToken(): Promise<string> {
    if (csrfToken.value) {
      return csrfToken.value
    }
    if (csrfRequest) {
      return csrfRequest
    }

    csrfRequest = (async () => {
      try {
        const { data } = await apiClient.GET('/api/auth/csrf')
        csrfToken.value = data?.csrf_token ?? ''
      } catch {
        csrfToken.value = ''
      }
      return csrfToken.value
    })()

    try {
      return await csrfRequest
    } finally {
      csrfRequest = null
    }
  }

  async function login(username: string, password: string): Promise<LoginResult> {
    try {
      const { data: csrfData } = await apiClient.GET('/api/auth/csrf')
      if (!csrfData) {
        return { ok: false, error: 'unavailable' }
      }

      const { data, response } = await apiClient.POST('/api/auth/login', {
        params: { header: { 'X-CSRFToken': csrfData.csrf_token } },
        body: { username, password },
      })

      if (data) {
        user.value = data.user
        csrfToken.value = data.csrf_token
        status.value = 'authenticated'
        return { ok: true }
      }

      if (response.status === 400 || response.status === 401) {
        return { ok: false, error: 'invalid' }
      }
      if (response.status === 429) {
        return { ok: false, error: 'rateLimited' }
      }
      return { ok: false, error: 'unavailable' }
    } catch {
      return { ok: false, error: 'unavailable' }
    }
  }

  function expire(): void {
    user.value = null
    csrfToken.value = ''
    status.value = 'unauthenticated'
  }

  return {
    user,
    csrfToken,
    status,
    restoreSession,
    getCsrfToken,
    login,
    expire,
  }
})
