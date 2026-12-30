import type { FieldError, FieldErrors } from './errors'

export type UnitSystem = 'metric' | 'imperial'
export type FieldKind = 'text' | 'choice' | 'boolean' | 'number'

/** Campo de formulario derivado de una propiedad del esquema de un tipo de equipamiento. */
export interface SchemaField {
  name: string
  kind: FieldKind
  list: boolean
  required: boolean
  title: string
  description: string
  options: string[]
  integer: boolean
  /** Unidad en la que la API guarda la magnitud. */
  unit: string
  /** Unidad en la que el atleta la lee y la escribe. */
  inputUnit: string
  /** Cuántas unidades canónicas equivalen a una unidad de ingreso. */
  factor: number
  minimum?: number
  maximum?: number
  exclusiveMinimum?: number
  exclusiveMaximum?: number
  minLength?: number
  maxLength?: number
  minItems?: number
  maxItems?: number
  uniqueItems: boolean
}

/** Los controles trabajan con texto; vacío significa que la propiedad no se informa. */
export type FormValues = Record<string, string | string[]>

/** Por campo, el valor guardado que corresponde a cada texto mostrado al abrir el formulario. */
type StoredNumbers = Map<string, Map<string, number>>

type JsonObject = Record<string, unknown>

// El catálogo guarda en metros medidas que en escalada se expresan en milímetros.
const MILLIMETER_PROPERTIES = new Set([
  'hold_depths',
  'rung_depths',
  'rung_spacing',
  'bar_spacing',
  'grip_diameter',
  'ring_diameter',
])

const KILOGRAMS_PER_POUND = 0.45359237
const STORED_DECIMALS = 6
const POUND_DECIMALS = 3

function asObject(value: unknown): JsonObject {
  return typeof value === 'object' && value !== null && !Array.isArray(value) ? (value as JsonObject) : {}
}

function asNumber(value: unknown): number | undefined {
  return typeof value === 'number' ? value : undefined
}

function asText(value: unknown): string {
  return typeof value === 'string' ? value : ''
}

function kindOf(schema: JsonObject): FieldKind | null {
  switch (schema.type) {
    case 'string':
      return Array.isArray(schema.enum) ? 'choice' : 'text'
    case 'number':
    case 'integer':
      return 'number'
    case 'boolean':
      return 'boolean'
    default:
      return null
  }
}

function inputUnitOf(name: string, unit: string, unitSystem: UnitSystem): [string, number] {
  if (unit === 'm' && MILLIMETER_PROPERTIES.has(name)) {
    return ['mm', 0.001]
  }
  if (unit === 'kg' && unitSystem === 'imperial') {
    return ['lb', KILOGRAMS_PER_POUND]
  }
  return [unit, 1]
}

export function schemaFields(schema: unknown, unitSystem: UnitSystem = 'metric'): SchemaField[] {
  const root = asObject(schema)
  const required = Array.isArray(root.required) ? root.required : []

  return Object.entries(asObject(root.properties)).flatMap(([name, definition]) => {
    const property = asObject(definition)
    const list = property.type === 'array'
    const value = list ? asObject(property.items) : property
    const kind = kindOf(value)
    if (!kind) {
      return []
    }

    const integer = value.type === 'integer'
    const unit = asText(value['x-unit'])
    // Un entero no se convierte: el resultado dejaría de ser entero.
    const [inputUnit, factor] = integer ? [unit, 1] : inputUnitOf(name, unit, unitSystem)

    return [{
      name,
      kind,
      list,
      required: required.includes(name),
      title: asText(property.title),
      description: asText(property.description),
      options: kind === 'choice' ? (value.enum as unknown[]).map(String) : [],
      integer,
      unit,
      inputUnit,
      factor,
      minimum: asNumber(value.minimum),
      maximum: asNumber(value.maximum),
      exclusiveMinimum: asNumber(value.exclusiveMinimum),
      exclusiveMaximum: asNumber(value.exclusiveMaximum),
      minLength: asNumber(value.minLength),
      maxLength: asNumber(value.maxLength),
      minItems: asNumber(property.minItems),
      maxItems: asNumber(property.maxItems),
      uniqueItems: property.uniqueItems === true,
    }]
  })
}

/** Expresa un valor canónico en la unidad de ingreso, con el separador decimal del idioma. */
export function formatNumber(field: SchemaField, value: number, locale: string): string {
  return new Intl.NumberFormat(locale, {
    maximumFractionDigits: field.inputUnit === 'lb' ? POUND_DECIMALS : STORED_DECIMALS,
    useGrouping: false,
  }).format(value / field.factor)
}

function toText(field: SchemaField, value: unknown, locale: string): string {
  if (value === undefined || value === null) {
    return ''
  }
  return typeof value === 'number' ? formatNumber(field, value, locale) : String(value)
}

export function openSchemaForm(
  fields: SchemaField[],
  properties: Record<string, unknown>,
  locale: string,
): { values: FormValues; stored: StoredNumbers } {
  const current = new Map(Object.entries(properties))
  const values: FormValues = {}
  const stored: StoredNumbers = new Map()

  for (const field of fields) {
    const value = current.get(field.name)
    const items: unknown[] = Array.isArray(value) ? value : value === undefined ? [] : [value]
    const texts = items.map((item) => toText(field, item, locale))

    // Una lista abierta empieza con una fila lista para completar.
    values[field.name] = field.list
      ? texts.length || field.kind === 'choice' ? texts : ['']
      : texts[0] ?? ''
    stored.set(field.name, new Map(items.flatMap((item, index) =>
      typeof item === 'number' ? [[texts[index], item] as const] : [],
    )))
  }

  return { values, stored }
}

function numberError(field: SchemaField, value: number, locale: string): FieldError | null {
  const limit = (bound: number) => ({
    limit: [formatNumber(field, bound, locale), field.inputUnit].filter(Boolean).join(' '),
  })

  if (field.integer && !Number.isInteger(value)) {
    return { code: 'integer' }
  }
  if (field.minimum !== undefined && value < field.minimum) {
    return { code: 'minimum', params: limit(field.minimum) }
  }
  if (field.exclusiveMinimum !== undefined && value <= field.exclusiveMinimum) {
    return { code: 'exclusiveMinimum', params: limit(field.exclusiveMinimum) }
  }
  if (field.maximum !== undefined && value > field.maximum) {
    return { code: 'maximum', params: limit(field.maximum) }
  }
  if (field.exclusiveMaximum !== undefined && value >= field.exclusiveMaximum) {
    return { code: 'exclusiveMaximum', params: limit(field.exclusiveMaximum) }
  }
  return null
}

interface ReadValue {
  /** Valor que se envía a la API. */
  value: unknown
  /** Valor canónico, para detectar repetidos. */
  canonical: unknown
  error: FieldError | null
}

function readValue(
  field: SchemaField,
  text: string,
  stored: Map<string, number> | undefined,
  locale: string,
): ReadValue {
  if (field.kind === 'boolean') {
    return { value: text === 'true', canonical: text, error: null }
  }

  if (field.kind === 'number') {
    if (!/^[+-]?\d+([.,]\d+)?$/.test(text)) {
      return { value: text, canonical: text, error: { code: 'number' } }
    }
    // Un texto sin cambios conserva el valor guardado: convertirlo de nuevo acumularía redondeos.
    const amount = Number(text.replace(',', '.'))
    const kept = stored?.get(text)
    const canonical = kept ?? Number((amount * field.factor).toFixed(STORED_DECIMALS))
    const value = kept === undefined && field.factor !== 1 ? { value: amount, unit: field.inputUnit } : canonical
    return { value, canonical, error: numberError(field, canonical, locale) }
  }

  // JSON Schema cuenta caracteres, no unidades UTF-16.
  const length = [...text].length
  let error: FieldError | null = null
  if (field.minLength !== undefined && length < field.minLength) {
    error = { code: 'minLength', params: { limit: field.minLength } }
  } else if (field.maxLength !== undefined && length > field.maxLength) {
    error = { code: 'maxLength', params: { limit: field.maxLength } }
  }
  return { value: text, canonical: text, error }
}

/** Convierte lo ingresado en las propiedades que espera la API y reúne los errores de cada campo. */
export function readSchemaForm(
  fields: SchemaField[],
  values: FormValues,
  stored: StoredNumbers,
  locale: string,
): { properties: Record<string, unknown>; errors: FieldErrors } {
  const properties: Record<string, unknown> = {}
  const errors: FieldErrors = new Map()

  for (const field of fields) {
    const raw = values[field.name] ?? ''
    // Las opciones se envían tal como las define el esquema; en el resto se ignoran los espacios de los extremos.
    const entries = (Array.isArray(raw) ? raw : [raw])
      .map((text, index) => ({ text: field.kind === 'choice' ? text : text.trim(), index }))
      .filter(({ text }) => text !== '')

    if (!entries.length) {
      if (field.required) {
        errors.set(field.name, { code: 'required' })
      }
      continue
    }

    const seen = new Set<unknown>()
    const result: unknown[] = []
    let error: FieldError | null = null
    for (const { text, index } of entries) {
      const read = readValue(field, text, stored.get(field.name), locale)
      const repeated = field.list && field.uniqueItems && seen.has(read.canonical)
      const found = read.error ?? (repeated ? { code: 'duplicate' } : null)
      if (found && !error) {
        error = { ...found, index }
      }
      seen.add(read.canonical)
      result.push(read.value)
    }

    if (field.list && !error) {
      if (field.minItems !== undefined && result.length < field.minItems) {
        error = { code: 'minItems', params: { limit: field.minItems } }
      } else if (field.maxItems !== undefined && result.length > field.maxItems) {
        error = { code: 'maxItems', params: { limit: field.maxItems } }
      }
    }

    if (error) {
      errors.set(field.name, error)
    }
    properties[field.name] = field.list ? result : result[0]
  }

  return { properties, errors }
}
