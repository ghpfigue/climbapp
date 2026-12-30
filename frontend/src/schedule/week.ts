import { addDays, weekDates, type LocalDate } from './dates'
import type { AffectedDates, Occurrence, TemporaryModification } from './types'

export interface ScheduleDay {
  date: LocalDate
  occurrences: Occurrence[]
}

/**
 * Las fechas y horas de una ocurrencia llegan en la zona horaria de la persona,
 * así que se leen del texto: convertirlas las llevaría a la zona del dispositivo.
 */
export function occurrenceDate(occurrence: Occurrence): LocalDate {
  return occurrence.starts_at.slice(0, 10)
}

export function occurrenceHours(occurrence: Occurrence): { start: string; end: string; endsLater: boolean } {
  return {
    start: occurrence.starts_at.slice(11, 16),
    end: occurrence.ends_at.slice(11, 16),
    endsLater: occurrence.ends_at.slice(0, 10) > occurrenceDate(occurrence),
  }
}

export function occurrenceKey({ occurrence }: Occurrence): string {
  return occurrence.recurring_activity !== null
    ? `recurring-${occurrence.recurring_activity}-${occurrence.date}`
    : `occasional-${occurrence.occasional_activity}`
}

/** Una actividad que empezó antes del lunes y sigue en curso se muestra el lunes. */
export function groupByDay(occurrences: Occurrence[], weekStart: LocalDate): ScheduleDay[] {
  return weekDates(weekStart).map((date) => ({
    date,
    occurrences: occurrences.filter((occurrence) => {
      const startsOn = occurrenceDate(occurrence)
      return startsOn === date || (date === weekStart && startsOn < weekStart)
    }),
  }))
}

export function touchesWeek({ from, to }: AffectedDates, weekStart: LocalDate): boolean {
  return from <= addDays(weekStart, 6) && (to === null || to >= weekStart)
}

export function isModified(occurrence: Occurrence, modifications: TemporaryModification[]): boolean {
  const { recurring_activity: activity, date } = occurrence.occurrence
  return (
    activity !== null &&
    modifications.some(
      (modification) =>
        modification.action === 'change' &&
        modification.recurring_activity === activity &&
        modification.starts_on <= date &&
        modification.ends_on >= date,
    )
  )
}
