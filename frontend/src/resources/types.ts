import type { components } from '@/api'

type Schemas = components['schemas']

export type Location = Schemas['Location']
export type LocationType = Schemas['LocationTypeEnum']
export type EquipmentType = Schemas['EquipmentType']
export type EquipmentItem = Schemas['EquipmentItem']
export type AvailabilityWindow = Schemas['AvailabilityWindow']
export type AvailabilityException = Schemas['AvailabilityException']

/** Recurso al que pertenece una disponibilidad: una ubicación o una pieza, nunca ambas. */
export type AvailabilityResource = { location: number } | { equipment_item: number }

export const LOCATION_TYPES: LocationType[] = ['home', 'climbing_gym', 'gym', 'outdoor', 'other']

export function upsert<T extends { id: number }>(entries: T[], entry: T): T[] {
  return entries.some(({ id }) => id === entry.id)
    ? entries.map((current) => (current.id === entry.id ? entry : current))
    : [...entries, entry]
}
