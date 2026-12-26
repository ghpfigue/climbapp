import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter, type Router } from 'vue-router'

import { apiClient } from '@/api'
import type { components } from '@/api'
import { i18n } from '@/i18n'
import { useSessionStore } from '@/stores/session'
import PrivacyView from '@/views/PrivacyView.vue'
import SettingsView from '@/views/SettingsView.vue'

type AthletePreferences = components['schemas']['AthletePreferences']
type ConsentState = components['schemas']['ConsentState']
type ConsentType = components['schemas']['TypeEnum']

const DEFAULT_PREFERENCES: Required<AthletePreferences> = {
  language: 'es',
  time_zone: 'America/Argentina/Cordoba',
  unit_system: 'metric',
  boulder_grade_system: 'fontainebleau',
  sport_grade_system: 'french',
}

function apiResult(body: unknown, status = 200) {
  const response = new Response(status === 204 ? null : JSON.stringify(body), {
    status,
    headers: status === 204 ? undefined : { 'Content-Type': 'application/json' },
  })

  return status >= 200 && status < 300
    ? { data: status === 204 ? undefined : body, error: undefined, response }
    : { data: undefined, error: body, response }
}

function consent(
  type: ConsentType,
  status: ConsentState['status'] = 'not_granted',
  currentVersion = 1,
): ConsentState {
  const granted = status === 'granted' || status === 'outdated' || status === 'revoked'
  return {
    type,
    current_version: currentVersion,
    text: `Texto vigente para ${type}`,
    status,
    granted_version: granted ? 1 : null,
    granted_at: granted ? '2026-01-01T10:00:00Z' : null,
    status_changed_at: granted ? '2026-01-01T10:00:00Z' : null,
  }
}

function consentList(externalStatus: ConsentState['status'] = 'not_granted'): ConsentState[] {
  return [
    consent('health_data'),
    consent('external_ai', externalStatus),
    consent('external_ai_sensitive_data'),
  ]
}

let wrapper: VueWrapper | undefined
let router: Router | undefined

async function mountView(view: typeof SettingsView | typeof PrivacyView, path: string) {
  const pinia = createPinia()
  setActivePinia(pinia)
  router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/settings', name: 'settings', component: SettingsView },
      { path: '/settings/privacy', name: 'privacy', component: PrivacyView },
      { path: '/login', name: 'login', component: { template: '<p>Sesión finalizada</p>' } },
    ],
  })
  await router.push(path)
  await router.isReady()

  const session = useSessionStore()
  session.user = { id: 1, username: 'atleta' }
  session.status = 'authenticated'
  session.csrfToken = 'csrf-actual'

  wrapper = mount(view, { global: { plugins: [i18n, router, pinia] } })
  await flushPromises()
  return wrapper
}

describe('preferencias y privacidad', () => {
  beforeEach(() => {
    window.localStorage.clear()
    i18n.global.locale.value = 'es'
  })

  afterEach(() => {
    wrapper?.unmount()
    wrapper = undefined
    router = undefined
    vi.useRealTimers()
  })

  it('actualiza el idioma y las unidades inmediatamente y guarda cada cambio', async () => {
    vi.spyOn(apiClient, 'GET').mockResolvedValue(apiResult(DEFAULT_PREFERENCES) as never)
    const patch = vi.spyOn(apiClient, 'PATCH').mockImplementation(async (_path, options) => {
      const body = (options as { body: Partial<AthletePreferences> }).body
      return apiResult({ ...DEFAULT_PREFERENCES, ...body }) as never
    })
    const view = await mountView(SettingsView, '/settings')

    await view.get('#preferences-language').setValue('en')
    expect(view.get('h1').text()).toBe('Settings')
    expect(i18n.global.locale.value).toBe('en')
    await vi.waitFor(() => expect(patch).toHaveBeenCalledTimes(1))
    expect(patch).toHaveBeenLastCalledWith('/api/profile/preferences', {
      params: { header: { 'X-CSRFToken': 'csrf-actual' } },
      body: { language: 'en' },
    })
    await flushPromises()

    await view.get('#preferences-units').setValue('imperial')
    expect((view.get('#preferences-units').element as HTMLSelectElement).value).toBe('imperial')
    await vi.waitFor(() => expect(patch).toHaveBeenCalledTimes(2))
    expect(patch).toHaveBeenLastCalledWith('/api/profile/preferences', {
      params: { header: { 'X-CSRFToken': 'csrf-actual' } },
      body: { unit_system: 'imperial' },
    })
  })

  it('revoca la IA externa y muestra el estado y las funciones limitadas', async () => {
    vi.spyOn(apiClient, 'GET').mockResolvedValue(apiResult(consentList('granted')) as never)
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(
      apiResult(consent('external_ai', 'revoked')) as never,
    )
    const view = await mountView(PrivacyView, '/settings/privacy')
    const externalAi = view.get('[data-consent-type="external_ai"]')

    expect(externalAi.text()).toContain('Otorgado')
    expect(externalAi.text()).not.toContain('Funciones limitadas')

    await externalAi.get('button').trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/api/consents/revoke', {
      params: { header: { 'X-CSRFToken': 'csrf-actual' } },
      body: { type: 'external_ai' },
    })
    expect(externalAi.text()).toContain('Revocado')
    expect(externalAi.text()).toContain('Funciones limitadas')
    expect(externalAi.text()).toContain('propuestas y respuestas personalizadas')
  })

  it('vuelve a cargar el texto ante un conflicto sin otorgar la nueva versión automáticamente', async () => {
    const get = vi.spyOn(apiClient, 'GET')
      .mockResolvedValueOnce(apiResult([consent('external_ai', 'outdated', 2)]) as never)
      .mockResolvedValueOnce(apiResult([consent('external_ai', 'outdated', 3)]) as never)
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(
      apiResult({ detail: 'Version changed' }, 409) as never,
    )
    const view = await mountView(PrivacyView, '/settings/privacy')

    await view.get('[data-consent-type="external_ai"] button').trigger('click')
    await flushPromises()

    expect(post).toHaveBeenCalledTimes(1)
    expect(post).toHaveBeenCalledWith('/api/consents/grant', {
      params: { header: { 'X-CSRFToken': 'csrf-actual' } },
      body: { type: 'external_ai', version: 2 },
    })
    expect(get).toHaveBeenCalledTimes(2)
    expect(view.get('[data-consent-type="external_ai"]').text()).toContain('Versión vigente: 3')
    expect(view.text()).toContain('Revisá la nueva versión y confirmá de nuevo.')
  })

  it('exige confirmación y contraseña antes de borrar la cuenta y limpia la sesión', async () => {
    vi.spyOn(apiClient, 'GET').mockResolvedValue(apiResult(consentList()) as never)
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(apiResult(null, 204) as never)
    const view = await mountView(PrivacyView, '/settings/privacy')

    expect(view.find('#delete-account-password').exists()).toBe(false)
    await view.get('.danger-zone > button').trigger('click')
    const submit = view.get('button[type="submit"]')
    expect(submit.attributes('disabled')).toBeDefined()

    await view.get('#delete-account-confirmation').setValue(true)
    await view.get('#delete-account-password').setValue('secreto')
    expect(submit.attributes('disabled')).toBeUndefined()
    await view.get('.delete-account-form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/api/auth/delete-account', {
      params: { header: { 'X-CSRFToken': 'csrf-actual' } },
      body: { password: 'secreto' },
    })
    expect(useSessionStore().user).toBeNull()
    expect(useSessionStore().csrfToken).toBe('')
    expect(router?.currentRoute.value.name).toBe('login')
    expect(router?.currentRoute.value.query).toEqual({ reason: 'deleted' })
  })

  it('consulta la exportación hasta que está lista y ofrece su descarga', async () => {
    vi.useFakeTimers()
    const get = vi.spyOn(apiClient, 'GET').mockImplementation(async (path) => {
      if (path === '/api/consents') {
        return apiResult(consentList()) as never
      }
      if (path === '/api/privacy/exports/{export_id}') {
        return apiResult({
          id: 'export-1',
          status: 'ready',
          download_url: '/api/privacy/exports/export-1/download?token=firmado',
        }) as never
      }
      throw new Error(`GET inesperado: ${path}`)
    })
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(apiResult({
      id: 'export-1',
      status: 'pending',
      download_url: null,
    }, 202) as never)
    const view = await mountView(PrivacyView, '/settings/privacy')

    const exportButton = view.get('#export-title').element.parentElement?.querySelector('button')
    expect(exportButton).not.toBeNull()
    ;(exportButton as HTMLButtonElement).click()
    await flushPromises()
    await vi.advanceTimersByTimeAsync(1000)
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/api/privacy/exports', {
      params: { header: { 'X-CSRFToken': 'csrf-actual' } },
    })
    expect(get).toHaveBeenCalledWith('/api/privacy/exports/{export_id}', {
      params: { path: { export_id: 'export-1' } },
    })
    const download = view.get('a[download="climbapp-personal-data.json"]')
    expect(download.attributes('href')).toBe('/api/privacy/exports/export-1/download?token=firmado')
  })
})
