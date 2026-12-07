import { defineStore } from 'pinia'
import { ref } from 'vue'

import { DEFAULT_LOCALE, i18n, isSupportedLocale } from '@/i18n'
import type { Locale } from '@/i18n'

export const LOCALE_STORAGE_KEY = 'climbapp.locale'

function readStoredLocale(): Locale {
  if (typeof window === 'undefined') {
    return DEFAULT_LOCALE
  }

  try {
    const stored = window.localStorage.getItem(LOCALE_STORAGE_KEY)
    return isSupportedLocale(stored) ? stored : DEFAULT_LOCALE
  } catch {
    return DEFAULT_LOCALE
  }
}

export const useLocaleStore = defineStore('locale', () => {
  const locale = ref<Locale>(readStoredLocale())

  function applyLocale(next: Locale): void {
    locale.value = next
    i18n.global.locale.value = next

    if (typeof document !== 'undefined') {
      document.documentElement.lang = next
    }
  }

  function setLocale(next: Locale): void {
    applyLocale(next)

    try {
      window.localStorage.setItem(LOCALE_STORAGE_KEY, next)
    } catch {
      // La preferencia vive solo en memoria si el navegador bloquea el almacenamiento.
    }
  }

  return {
    locale,
    applyLocale,
    setLocale,
  }
})
