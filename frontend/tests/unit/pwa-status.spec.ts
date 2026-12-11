import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick, ref } from 'vue'
import { useRegisterSW } from 'virtual:pwa-register/vue'

import PwaStatus from '@/components/PwaStatus.vue'
import { i18n } from '@/i18n'

const mockedUseRegisterSW = vi.mocked(useRegisterSW)

function mockRegistration(needRefresh = false) {
  const updateServiceWorker = vi.fn(async () => {})
  mockedUseRegisterSW.mockReturnValue({
    needRefresh: ref(needRefresh),
    offlineReady: ref(false),
    updateServiceWorker,
  })

  return updateServiceWorker
}

function mountStatus() {
  return mount(PwaStatus, {
    global: { plugins: [i18n] },
  })
}

describe('estado de la PWA', () => {
  beforeEach(() => {
    mockedUseRegisterSW.mockReset()
    i18n.global.locale.value = 'es'
  })

  it('avisa cuando la aplicación se abre sin conexión', () => {
    vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(false)
    mockRegistration()

    const wrapper = mountStatus()

    expect(wrapper.get('[role="status"]').text()).toBe(
      'Sin conexión. Mostramos la última versión guardada de ClimbApp.',
    )
  })

  it('actualiza el aviso al cambiar la conectividad', async () => {
    const online = vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(true)
    mockRegistration()
    const wrapper = mountStatus()

    expect(wrapper.find('[role="status"]').exists()).toBe(false)

    online.mockReturnValue(false)
    window.dispatchEvent(new Event('offline'))
    await nextTick()

    expect(wrapper.get('[role="status"]').text()).toContain('Sin conexión')

    online.mockReturnValue(true)
    window.dispatchEvent(new Event('online'))
    await nextTick()

    expect(wrapper.find('[role="status"]').exists()).toBe(false)
  })

  it('ofrece instalar la nueva versión cuando el service worker está listo', async () => {
    vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(true)
    const updateServiceWorker = mockRegistration(true)
    const wrapper = mountStatus()

    expect(wrapper.get('[role="status"]').text()).toContain('Hay una nueva versión de ClimbApp.')

    await wrapper.get('button').trigger('click')

    expect(updateServiceWorker).toHaveBeenCalledTimes(1)
  })
})
