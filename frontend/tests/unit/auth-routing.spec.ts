import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick } from 'vue'
import { createMemoryHistory, createRouter, type Router } from 'vue-router'

import { apiClient, createApiClient } from '@/api'
import App from '@/App.vue'
import { i18n } from '@/i18n'
import { installAuthRouting, routes } from '@/router'
import { useSessionStore } from '@/stores/session'

function apiResult(body: unknown, status: number) {
  const response = new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

  return status >= 200 && status < 300
    ? { data: body, error: undefined, response }
    : { data: undefined, error: body, response }
}

let wrapper: VueWrapper | undefined
let router: Router | undefined
let uninstallAuthRouting: (() => void) | undefined

async function createAuthApp(path: string) {
  const pinia = createPinia()
  setActivePinia(pinia)
  router = createRouter({ history: createMemoryHistory(), routes })
  uninstallAuthRouting = installAuthRouting(router)

  await router.push(path)
  await router.isReady()

  const appWrapper = mount(App, {
    global: { plugins: [i18n, router, pinia] },
  })
  wrapper = appWrapper
  await flushPromises()

  return { router, wrapper: appWrapper }
}

describe('autenticación y rutas protegidas', () => {
  beforeEach(() => {
    window.localStorage.clear()
    i18n.global.locale.value = 'es'
  })

  afterEach(() => {
    wrapper?.unmount()
    uninstallAuthRouting?.()
    wrapper = undefined
    router = undefined
    uninstallAuthRouting = undefined
  })

  it('redirige a login y vuelve a la ruta original después de ingresar', async () => {
    const get = vi.spyOn(apiClient, 'GET').mockImplementation(async (path) => {
      if (path === '/api/auth/me') {
        return apiResult({ detail: 'Unauthenticated' }, 401) as never
      }
      if (path === '/api/auth/csrf') {
        return apiResult({ csrf_token: 'token-inicial' }, 200) as never
      }
      throw new Error(`GET inesperado: ${path}`)
    })
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(
      apiResult(
        {
          user: { id: 7, username: 'atleta' },
          csrf_token: 'token-renovado',
        },
        200,
      ) as never,
    )
    const originalPath = '/sessions?filter=planned#today'

    const { router, wrapper } = await createAuthApp(originalPath)

    expect(router.currentRoute.value.name).toBe('login')
    expect(router.currentRoute.value.query.redirect).toBe(originalPath)
    expect(wrapper.get('h1').text()).toBe('Iniciar sesión')

    await wrapper.get('#login-username').setValue('atleta')
    await wrapper.get('#login-password').setValue('secreto')
    await wrapper.get('form').trigger('submit')
    await flushPromises()

    // openapi-fetch infers `never` for spied GET args once some path requires params.
    expect(get.mock.calls.map((call) => (call as unknown[])[0])).toEqual(['/api/auth/me', '/api/auth/csrf'])
    expect(post).toHaveBeenCalledWith('/api/auth/login', {
      params: { header: { 'X-CSRFToken': 'token-inicial' } },
      body: { username: 'atleta', password: 'secreto' },
    })
    await vi.waitFor(() => {
      expect(router.currentRoute.value.fullPath).toBe(originalPath)
    })
    await flushPromises()
    expect(wrapper.get('h1').text()).toBe('Sesiones')
    expect(useSessionStore().csrfToken).toBe('token-renovado')
  })

  it('muestra un error localizado y accesible con credenciales inválidas', async () => {
    vi.spyOn(apiClient, 'GET').mockResolvedValue(
      apiResult({ csrf_token: 'token-inicial' }, 200) as never,
    )
    vi.spyOn(apiClient, 'POST').mockResolvedValue(
      apiResult({ detail: 'Invalid credentials.' }, 401) as never,
    )

    const { router, wrapper } = await createAuthApp('/login')
    await wrapper.get('#login-username').setValue('atleta')
    await wrapper.get('#login-password').setValue('incorrecta')
    await wrapper.get('form').trigger('submit')
    await flushPromises()

    const alert = wrapper.get('[role="alert"]')
    expect(alert.text()).toBe('El usuario o la contraseña no son correctos.')
    expect(wrapper.get('#login-username').attributes('aria-describedby')).toBe('login-error')
    expect(wrapper.get('#login-password').attributes('aria-describedby')).toBe('login-error')
    expect(router.currentRoute.value.name).toBe('login')

    i18n.global.locale.value = 'en'
    await nextTick()
    expect(wrapper.get('[role="alert"]').text()).toBe('The username or password is incorrect.')
  })

  it('redirige a login ante un 401 sin eliminar los borradores locales', async () => {
    vi.spyOn(apiClient, 'GET').mockResolvedValue(
      apiResult({ id: 7, username: 'atleta' }, 200) as never,
    )
    const originalPath = '/sessions?filter=planned'
    const { router } = await createAuthApp(originalPath)
    window.localStorage.setItem('climbapp.draft.session', '{"notes":"Sin terminar"}')

    const expiredClient = createApiClient({
      baseUrl: 'http://climbapp.test',
      fetch: vi.fn(async () =>
        new Response(JSON.stringify({ detail: 'Expired' }), {
          status: 401,
          headers: { 'Content-Type': 'application/json' },
        }),
      ),
    })
    await expiredClient.GET('/api/health')
    await flushPromises()

    expect(router.currentRoute.value.name).toBe('login')
    expect(router.currentRoute.value.query).toEqual({
      redirect: originalPath,
      reason: 'expired',
    })
    expect(window.localStorage.getItem('climbapp.draft.session')).toBe('{"notes":"Sin terminar"}')
    expect(wrapper?.get('[role="status"]').text()).toContain('Tu sesión venció.')
    expect(useSessionStore().user).toBeNull()
  })
})
