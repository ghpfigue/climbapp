import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'

import { i18n } from '@/i18n'
import { LOCALE_STORAGE_KEY, useLocaleStore } from '@/stores/locale'

describe('almacén de idioma', () => {
  beforeEach(() => {
    window.localStorage.clear()
    setActivePinia(createPinia())
    i18n.global.locale.value = 'es'
  })

  it('arranca en español por defecto', () => {
    const store = useLocaleStore()

    expect(store.locale).toBe('es')
    expect(i18n.global.locale.value).toBe('es')
  })

  it('cambia a inglés y deja la preferencia guardada', () => {
    const store = useLocaleStore()

    store.setLocale('en')

    expect(store.locale).toBe('en')
    expect(i18n.global.locale.value).toBe('en')
    expect(window.localStorage.getItem(LOCALE_STORAGE_KEY)).toBe('en')
    expect(document.documentElement.lang).toBe('en')
  })

  it('recupera el idioma guardado en una sesión nueva', () => {
    window.localStorage.setItem(LOCALE_STORAGE_KEY, 'en')

    const store = useLocaleStore()

    expect(store.locale).toBe('en')
  })

  it('ignora un valor guardado que no está soportado', () => {
    window.localStorage.setItem(LOCALE_STORAGE_KEY, 'fr')

    const store = useLocaleStore()

    expect(store.locale).toBe('es')
  })
})
