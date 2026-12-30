import { describe, expect, it } from 'vitest'

import { openSchemaForm, readSchemaForm, schemaFields, type FormValues, type UnitSystem } from '@/resources/schemaForm'

function schema(properties: Record<string, unknown>, required: string[] = []) {
  return { type: 'object', additionalProperties: false, required, properties }
}

const quantity = (unit: string, limits = {}) => ({ type: 'number', 'x-unit': unit, ...limits })

function read(
  definition: unknown,
  values: FormValues,
  { saved = {}, unitSystem = 'metric' as UnitSystem, locale = 'es' } = {},
) {
  const fields = schemaFields(definition, unitSystem)
  const form = openSchemaForm(fields, saved, locale)
  return readSchemaForm(fields, { ...form.values, ...values }, form.stored, locale)
}

describe('formulario por esquema', () => {
  it('deriva el control de cada tipo de propiedad', () => {
    const fields = schemaFields(schema({
      color: { type: 'string', title: 'Color' },
      mounting: { type: 'string', enum: ['wall', 'rack'] },
      is_adjustable: { type: 'boolean' },
      bar_count: { type: 'integer', minimum: 1 },
      hold_depths: { type: 'array', items: quantity('m'), uniqueItems: true },
      nested: { type: 'object' },
    }, ['hold_depths']))

    expect(fields.map(({ name, kind, list, required, inputUnit }) => [name, kind, list, required, inputUnit])).toEqual([
      ['color', 'text', false, false, ''],
      ['mounting', 'choice', false, false, ''],
      ['is_adjustable', 'boolean', false, false, ''],
      ['bar_count', 'number', false, false, ''],
      ['hold_depths', 'number', true, true, 'mm'],
    ])
  })

  it('omite lo que no se completó y envía cada magnitud con su unidad', () => {
    const definition = schema({
      hold_depths: { type: 'array', items: quantity('m') },
      load_step: quantity('kg'),
      max_load: quantity('kg'),
      is_adjustable: { type: 'boolean' },
    })

    expect(read(definition, {
      hold_depths: ['10', ' ', '15,5'],
      load_step: '2,5',
      is_adjustable: 'false',
    })).toEqual({
      properties: {
        hold_depths: [{ value: 10, unit: 'mm' }, { value: 15.5, unit: 'mm' }],
        load_step: 2.5,
        is_adjustable: false,
      },
      errors: new Map(),
    })
  })

  it('conserva el valor guardado de lo que no cambió al mostrarlo en otra unidad', () => {
    const definition = schema({ available_loads: { type: 'array', items: quantity('kg') } })
    const fields = schemaFields(definition, 'imperial')
    const form = openSchemaForm(fields, { available_loads: [20] }, 'es')

    expect(form.values.available_loads).toEqual(['44,092'])
    expect(readSchemaForm(fields, { available_loads: ['44,092', '45'] }, form.stored, 'es').properties).toEqual({
      available_loads: [20, { value: 45, unit: 'lb' }],
    })
  })

  it.each([
    [{ type: 'integer' }, '1,5', { code: 'integer', index: 0 }],
    [{ type: 'integer', minimum: 1 }, '0', { code: 'minimum', params: { limit: '1' }, index: 0 }],
    [quantity('kg', { exclusiveMinimum: 0 }), '0', { code: 'exclusiveMinimum', params: { limit: '0 kg' }, index: 0 }],
    [quantity('°', { maximum: 90 }), '91', { code: 'maximum', params: { limit: '90 °' }, index: 0 }],
    [quantity('kg', { exclusiveMaximum: 5 }), '5', { code: 'exclusiveMaximum', params: { limit: '5 kg' }, index: 0 }],
    [quantity('kg'), 'mucho', { code: 'number', index: 0 }],
    [{ type: 'string', minLength: 3 }, 'ab', { code: 'minLength', params: { limit: 3 }, index: 0 }],
    [{ type: 'string', maxLength: 2 }, 'abc', { code: 'maxLength', params: { limit: 2 }, index: 0 }],
  ])('valida %o con el valor %s', (definition, value, error) => {
    expect(read(schema({ dato: definition }), { dato: value }).errors.get('dato')).toEqual(error)
  })

  it('valida los datos obligatorios y las reglas de las listas', () => {
    const list = { type: 'array', items: quantity('m'), uniqueItems: true, minItems: 2, maxItems: 2 }
    const definition = schema({ hold_depths: list, is_adjustable: { type: 'boolean' } }, ['hold_depths', 'is_adjustable'])
    const errorOf = (depths: string[]) => read(definition, { hold_depths: depths }).errors.get('hold_depths')

    expect(read(definition, {}).errors).toEqual(new Map([
      ['hold_depths', { code: 'required' }],
      ['is_adjustable', { code: 'required' }],
    ]))
    expect(errorOf(['10', '', '10,0'])).toEqual({ code: 'duplicate', index: 2 })
    expect(errorOf(['10'])).toEqual({ code: 'minItems', params: { limit: 2 } })
    expect(errorOf(['10', '15', '20'])).toEqual({ code: 'maxItems', params: { limit: 2 } })
  })
})
