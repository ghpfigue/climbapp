import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { nextTick } from 'vue'
import { createMemoryHistory, createRouter } from 'vue-router'

import App from '@/App.vue'
import { i18n } from '@/i18n'
import { routes } from '@/router'
import { useLocaleStore } from '@/stores/locale'

async function mountApp() {
  const router = createRouter({ history: createMemoryHistory(), routes })
  await router.push('/')
  await router.isReady()

  const pinia = createPinia()
  setActivePinia(pinia)

  const wrapper = mount(App, {
    global: { plugins: [i18n, router, pinia] },
  })

  await flushPromises()

  return { wrapper, router }
}

describe('layout principal', () => {
  beforeEach(() => {
    window.localStorage.clear()
    i18n.global.locale.value = 'es'
    document.documentElement.lang = 'es'
  })

  it('muestra la navegación en español', async () => {
    const { wrapper } = await mountApp()

    const nav = wrapper.get('nav')
    expect(nav.attributes('aria-label')).toBe('Navegación principal')

    const labels = wrapper.findAll('.app-nav__label').map((label) => label.text())
    expect(labels).toEqual(['Inicio', 'Agenda', 'Sesiones', 'Escalada', 'Ubicaciones', 'Ajustes'])
  })

  it('cambia todos los textos del layout al inglés', async () => {
    const { wrapper } = await mountApp()
    const store = useLocaleStore()

    store.setLocale('en')
    await nextTick()

    const labels = wrapper.findAll('.app-nav__label').map((label) => label.text())
    expect(labels).toEqual(['Home', 'Schedule', 'Sessions', 'Climbing', 'Locations', 'Settings'])
    expect(wrapper.text()).not.toContain('Inicio')
    expect(wrapper.text()).not.toContain('Sesiones')
  })

  it('muestra la pantalla de inicio con textos traducidos', async () => {
    const { wrapper } = await mountApp()

    expect(wrapper.get('h1').text()).toBe('Inicio')
    expect(wrapper.text()).toContain('Resumen de tu actividad y de los próximos pasos.')
  })

  it('navega entre las secciones y marca la activa', async () => {
    const { wrapper, router } = await mountApp()

    await router.push('/settings')
    await flushPromises()

    const active = wrapper.findAll('.app-nav__link.is-active')
    expect(active).toHaveLength(1)
    expect(active[0].text()).toBe('Ajustes')
    expect(wrapper.get('h1').text()).toBe('Ajustes')
  })
})
