import { createI18n } from 'vue-i18n'

import en from './locales/en'
import es from './locales/es'
import { DEFAULT_LOCALE } from './types'

export const i18n = createI18n({
  legacy: false,
  locale: DEFAULT_LOCALE,
  fallbackLocale: DEFAULT_LOCALE,
  messages: {
    es,
    en,
  },
})

export { DEFAULT_LOCALE, SUPPORTED_LOCALES, isSupportedLocale } from './types'
export type { Locale } from './types'
