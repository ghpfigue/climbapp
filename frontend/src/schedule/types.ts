import type { components } from '@/api'

import type { LocalDate } from './dates'

type Schemas = components['schemas']

export type ActivityType = Schemas['ActivityTypeEnum']
export type ScheduleConstraint = Schemas['ScheduleConstraint']
export type ConstraintSeverity = Schemas['ConstraintSeverityEnum']
export type ConstraintType = Schemas['ScheduleConstraintTypeEnum']
export type Flexibility = Schemas['FlexibilityEnum']
export type Location = Schemas['Location']
export type Occurrence = Schemas['Occurrence']
export type OccasionalActivity = Schemas['OccasionalActivity']
export type RecurringActivity = Schemas['RecurringActivity']
export type TemporaryModification = Schemas['TemporaryModification']

export type EditableActivity =
  | { kind: 'recurring'; value: RecurringActivity }
  | { kind: 'occasional'; value: OccasionalActivity }

/** Fechas que alcanza un cambio; `to` nulo = sin fin. */
export interface AffectedDates {
  from: LocalDate
  to: LocalDate | null
}

export const ACTIVITY_TYPES: ActivityType[] = ['climbing', 'strength', 'cardio', 'other_sport', 'rest']
export const CONSTRAINT_TYPES: ConstraintType[] = ['rest_days', 'max_duration', 'time_window']
