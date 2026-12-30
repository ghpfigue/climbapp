import type { AvailabilityWindow } from './types'

export type Weekday = AvailabilityWindow['weekdays'][number]

/** Días ISO: 1 es lunes y 7, domingo. */
export const WEEKDAYS: Weekday[] = [1, 2, 3, 4, 5, 6, 7]

export function weekdayName(day: Weekday, locale: string, width: 'long' | 'short' = 'long'): string {
  // El 1 de enero de 2024 fue lunes.
  return new Intl.DateTimeFormat(locale, { weekday: width, timeZone: 'UTC' }).format(Date.UTC(2024, 0, day))
}

/** Las fechas son civiles: se formatean en UTC para que la zona del navegador no las corra un día. */
export function formatDate(date: string, locale: string): string {
  return new Intl.DateTimeFormat(locale, { dateStyle: 'medium', timeZone: 'UTC' }).format(
    new Date(`${date}T00:00:00Z`),
  )
}

export function shortTime(time: string): string {
  return time.slice(0, 5)
}

export function formatHours(window: AvailabilityWindow): string {
  const end = shortTime(window.ends_at)
  return `${shortTime(window.starts_at)}–${end === '00:00' ? '24:00' : end}`
}
