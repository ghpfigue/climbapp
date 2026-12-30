/** Fechas locales como `AAAA-MM-DD`, sin hora ni zona: se operan en UTC para no depender del dispositivo. */
export type LocalDate = string

export const WEEKDAYS = [1, 2, 3, 4, 5, 6, 7] as const
export type Weekday = (typeof WEEKDAYS)[number]

const DAY_MS = 24 * 60 * 60 * 1000
const MONDAY: LocalDate = '2024-01-01'

function toUtc(date: LocalDate): Date {
  return new Date(`${date}T00:00:00Z`)
}

export function addDays(date: LocalDate, days: number): LocalDate {
  return new Date(toUtc(date).getTime() + days * DAY_MS).toISOString().slice(0, 10)
}

/** Día ISO: 1 = lunes, 7 = domingo. */
export function isoWeekday(date: LocalDate): Weekday {
  return (toUtc(date).getUTCDay() || 7) as Weekday
}

export function startOfWeek(date: LocalDate): LocalDate {
  return addDays(date, 1 - isoWeekday(date))
}

export function weekDates(weekStart: LocalDate): LocalDate[] {
  return WEEKDAYS.map((weekday) => addDays(weekStart, weekday - 1))
}

export function todayIn(timeZone: string, now = new Date()): LocalDate {
  const parts = new Intl.DateTimeFormat('en', {
    timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).formatToParts(now)
  const part = (type: string) => parts.find((item) => item.type === type)?.value ?? ''
  return `${part('year')}-${part('month')}-${part('day')}`
}

export function formatDay(date: LocalDate, locale: string): string {
  return new Intl.DateTimeFormat(locale, {
    timeZone: 'UTC',
    weekday: 'long',
    day: 'numeric',
    month: 'short',
  }).format(toUtc(date))
}

export function formatRange(first: LocalDate, last: LocalDate, locale: string): string {
  return new Intl.DateTimeFormat(locale, {
    timeZone: 'UTC',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).formatRange(toUtc(first), toUtc(last))
}

export function weekdayName(weekday: Weekday, locale: string, style: 'long' | 'short' = 'long'): string {
  return new Intl.DateTimeFormat(locale, { timeZone: 'UTC', weekday: style }).format(
    toUtc(addDays(MONDAY, weekday - 1)),
  )
}

export function formatWeekdays(weekdays: readonly Weekday[], locale: string): string {
  return new Intl.ListFormat(locale, { type: 'conjunction' }).format(
    weekdays.map((weekday) => weekdayName(weekday, locale)),
  )
}

export function formatDuration(seconds: number): string {
  const minutes = Math.round(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const rest = minutes % 60
  return [hours ? `${hours} h` : '', rest || !hours ? `${rest} min` : ''].filter(Boolean).join(' ')
}

/** `HH:MM:SS` → `HH:MM`, como lo esperan los campos de hora. */
export function shortTime(time: string): string {
  return time.slice(0, 5)
}
