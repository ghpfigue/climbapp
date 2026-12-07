import { describe, expect, it } from 'vitest'

import en from '@/i18n/locales/en'
import es from '@/i18n/locales/es'

function flatten(value: unknown, prefix = ''): string[] {
  if (typeof value !== 'object' || value === null) {
    return [prefix]
  }

  return Object.entries(value).flatMap(([key, child]) =>
    flatten(child, prefix ? `${prefix}.${key}` : key),
  )
}

describe('catálogos de traducción', () => {
  it('traduce todas las claves del idioma por defecto', () => {
    expect(flatten(en).sort()).toEqual(flatten(es).sort())
  })

  it('no deja textos vacíos', () => {
    const empty: string[] = []

    for (const catalog of [es, en]) {
      for (const key of flatten(catalog)) {
        const value = key.split('.').reduce<unknown>(
          (acc, part) => (acc as Record<string, unknown>)[part],
          catalog,
        )

        if (typeof value !== 'string' || value.trim() === '') {
          empty.push(key)
        }
      }
    }

    expect(empty).toEqual([])
  })
})
