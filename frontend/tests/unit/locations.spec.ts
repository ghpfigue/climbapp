import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter, RouterView, type Router } from 'vue-router'

import { apiClient } from '@/api'
import { i18n } from '@/i18n'
import { routes } from '@/router'
import { useSessionStore } from '@/stores/session'

const HEADERS = { 'X-CSRFToken': 'csrf-actual' }

const home = { id: 1, owner: 1, name: 'Casa', type: 'home', is_archived: false }
const hangboardSchema = {
  type: 'object',
  required: ['hold_depths'],
  properties: {
    hold_depths: {
      type: 'array',
      items: { type: 'number', 'x-unit': 'm', exclusiveMinimum: 0 },
      uniqueItems: true,
      description: 'Profundidad de cada regleta.',
    },
    mounting: { type: 'string', enum: ['wall', 'doorway'] },
  },
}
const hangboard = { id: 5, owner: null, slug: 'hangboard', name: 'Hangboard', description: '', properties_schema: hangboardSchema }
const customType = {
  id: 9,
  owner: 1,
  slug: 'custom-1',
  name: 'Rodillo',
  description: '',
  properties_schema: {
    type: 'object',
    required: ['constructor'],
    properties: { constructor: { type: 'string', title: 'Fabricante', description: 'Marca del rodillo' } },
  },
}
const item = {
  id: 20,
  owner: 1,
  location: 1,
  equipment_type: 5,
  name: 'Tabla del pasillo',
  properties: { hold_depths: [0.01, 0.015], mounting: 'doorway' },
  schema_version: 1,
  properties_schema: hangboardSchema,
}
const mornings = {
  id: 30,
  owner: 1,
  location: 1,
  equipment_item: null,
  weekdays: [1, 3],
  starts_at: '08:00:00',
  ends_at: '00:00:00',
  valid_from: null,
  valid_until: null,
}
const holiday = {
  id: 40,
  owner: 1,
  location: 1,
  equipment_item: null,
  starts_on: '2027-01-01',
  ends_on: '2027-01-01',
  reason: 'Feriado',
}

function apiResult(body: unknown, status = 200) {
  const response = new Response(status === 204 ? null : JSON.stringify(body), { status })
  return response.ok ? { data: body, response } : { error: body, response }
}

let responses: Record<string, unknown>
let wrapper: VueWrapper | undefined
let router: Router

async function open(path: string) {
  const pinia = createPinia()
  setActivePinia(pinia)
  const session = useSessionStore()
  session.status = 'authenticated'
  session.csrfToken = HEADERS['X-CSRFToken']

  router = createRouter({ history: createMemoryHistory(), routes })
  await router.push(path)
  wrapper = mount(RouterView, { attachTo: document.body, global: { plugins: [i18n, router, pinia] } })
  await flushPromises()
  return wrapper
}

function button(name: string) {
  const found = wrapper!.findAll('button').find((candidate) =>
    (candidate.attributes('aria-label') ?? candidate.text()) === name)
  if (!found) {
    throw new Error(`No hay un botón "${name}"`)
  }
  return found
}

function control(label: string) {
  const found = wrapper!.findAll('label').find((candidate) => candidate.text().startsWith(label))
  if (!found) {
    throw new Error(`No hay un campo "${label}"`)
  }
  return found.attributes('for') ? wrapper!.get(`[id="${found.attributes('for')}"]`) : found.get('input')
}

async function submit() {
  await wrapper!.get('form').trigger('submit')
  await flushPromises()
}

describe('ubicaciones y equipamiento', () => {
  beforeEach(() => {
    i18n.global.locale.value = 'es'
    responses = {
      '/api/locations': [home, { ...home, id: 2, name: 'Muro viejo', is_archived: true }],
      '/api/locations/{id}': home,
      '/api/equipment-items': [item],
      '/api/equipment-types': [hangboard, customType],
      '/api/profile/preferences': { unit_system: 'metric' },
      '/api/availability-windows': [mornings],
      '/api/availability-exceptions': [holiday],
    }
    vi.spyOn(apiClient, 'GET').mockImplementation(async (path) => apiResult(responses[path as string]) as never)
  })

  afterEach(() => {
    wrapper?.unmount()
    wrapper = undefined
  })

  it('lista las ubicaciones en uso y abre la que se crea', async () => {
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(apiResult(home, 201) as never)
    const view = await open('/locations')
    expect(view.findAll('.link-list li').map((entry) => entry.text())).toEqual(['CasaCasa'])

    await button('Agregar ubicación').trigger('click')
    await control('Nombre').setValue(' Casa ')
    await control('Tipo de lugar').setValue('home')
    await submit()

    expect(post).toHaveBeenCalledWith('/api/locations', { headers: HEADERS, body: { name: 'Casa', type: 'home' } })
    await vi.waitFor(() => expect(router.currentRoute.value.fullPath).toBe('/locations/1'))
  })

  it('muestra el inventario y la disponibilidad de la ubicación', async () => {
    const view = await open('/locations/1')
    const text = view.get('main').text()

    expect(view.get('h1').text()).toBe('Casa')
    expect(text).toContain('Tabla del pasillo')
    expect(text).toContain('10; 15 mm')
    expect(text).toContain('Marco de puerta')
    expect(text).toContain('lun, mié · 08:00–24:00')
    expect(text).toContain('1 ene 2027')
    expect(text).toContain('Feriado')
  })

  it('consulta la disponibilidad de una pieza al desplegarla', async () => {
    const view = await open('/locations/1')
    const details = view.get('details')
    ;(details.element as HTMLDetailsElement).open = true
    await details.trigger('toggle')
    await flushPromises()

    expect(apiClient.GET).toHaveBeenCalledWith('/api/availability-windows', { params: { query: { equipment_item: 20 } } })
  })

  it('genera el formulario según el esquema del tipo elegido', async () => {
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(apiResult({ ...item, id: 21, name: 'Nueva' }, 201) as never)
    const view = await open('/locations/1')
    await button('Agregar equipamiento').trigger('click')
    expect(view.get('form').text()).not.toContain('Profundidad de las regletas')

    await control('Tipo de equipamiento').setValue(9)
    expect(view.get('form').text()).toContain('Fabricante')
    expect(view.get('form').text()).toContain('Marca del rodillo')

    await control('Tipo de equipamiento').setValue(5)
    expect(view.get('form').text()).not.toContain('Fabricante')
    await view.get('[aria-label="Profundidad de las regletas (mm), valor 1"]').setValue('10')
    await button('Agregar valor a Profundidad de las regletas (mm)').trigger('click')
    await flushPromises()
    const second = view.get('[aria-label="Profundidad de las regletas (mm), valor 2"]')
    expect(document.activeElement).toBe(second.element)
    await second.setValue('20')
    await control('Forma de fijación').setValue('wall')
    await submit()

    expect(post).toHaveBeenCalledWith('/api/equipment-items', {
      headers: HEADERS,
      body: {
        location: 1,
        equipment_type: 5,
        name: '',
        properties: { hold_depths: [{ value: 10, unit: 'mm' }, { value: 20, unit: 'mm' }], mounting: 'wall' },
      },
    })
    expect(view.text()).toContain('Nueva')
    expect(document.activeElement).toBe(button('Agregar equipamiento').element)
  })

  it('muestra errores accesibles sin enviar un formulario inválido', async () => {
    const patch = vi.spyOn(apiClient, 'PATCH')
    const view = await open('/locations/1')
    await button('Editar Tabla del pasillo').trigger('click')
    const second = view.get('[aria-label="Profundidad de las regletas (mm), valor 2"]')
    await second.setValue('0')
    await submit()

    expect(patch).not.toHaveBeenCalled()
    const summary = view.get('form [role="alert"]')
    expect(document.activeElement).toBe(summary.element)
    expect(second.attributes('aria-invalid')).toBe('true')
    expect(view.get('[aria-label$="valor 1"]').attributes('aria-invalid')).toBeUndefined()
    expect(document.getElementById(second.attributes('aria-describedby')!)?.textContent)
      .toContain('El valor debe ser mayor que 0 mm.')

    await summary.get('a').trigger('click')
    expect(document.activeElement).toBe(second.element)
  })

  it('asocia con su campo los errores que devuelve la API', async () => {
    vi.spyOn(apiClient, 'PATCH').mockResolvedValue(
      apiResult({ properties: { mounting: ['is not one of'] } }, 400) as never,
    )
    const view = await open('/locations/1')
    await button('Editar Tabla del pasillo').trigger('click')
    await submit()

    expect(control('Forma de fijación').attributes('aria-invalid')).toBe('true')
    expect(view.get('form [role="alert"]').text()).toContain('Forma de fijación: El valor no es válido.')
  })

  it('indica con qué horario se superpone el que se intenta guardar', async () => {
    const post = vi.spyOn(apiClient, 'POST').mockResolvedValue(
      apiResult({ detail: 'overlap', code: 'availability_window_overlap', conflicts: [mornings] }, 409) as never,
    )
    const view = await open('/locations/1')
    await button('Agregar horario').trigger('click')
    await submit()
    expect(view.get('form [role="alert"]').text()).toContain('Elegí al menos un día.')
    expect(post).not.toHaveBeenCalled()

    await control('lunes').setValue(true)
    await control('Desde la hora').setValue('10:00')
    await control('Hasta la hora').setValue('12:00')
    await submit()

    expect(post).toHaveBeenCalledWith('/api/availability-windows', {
      headers: HEADERS,
      body: { location: 1, weekdays: [1], starts_at: '10:00', ends_at: '12:00', valid_from: null, valid_until: null },
    })
    expect(view.get('form [role="alert"]').text()).toContain('lun, mié · 08:00–24:00')
  })

  it('pide confirmación antes de eliminar una pieza', async () => {
    const remove = vi.spyOn(apiClient, 'DELETE')
      .mockResolvedValueOnce(apiResult({}, 500) as never)
      .mockResolvedValueOnce(apiResult(undefined, 204) as never)
    const view = await open('/locations/1')
    await button('Eliminar Tabla del pasillo').trigger('click')
    expect(remove).not.toHaveBeenCalled()

    await button('Sí, eliminar').trigger('click')
    await flushPromises()
    expect(view.text()).toContain('No pudimos eliminarlo.')

    await button('Sí, eliminar').trigger('click')
    await flushPromises()
    expect(remove).toHaveBeenLastCalledWith('/api/equipment-items/{id}', { headers: HEADERS, params: { path: { id: 20 } } })
    expect(view.text()).toContain('Todavía no hay equipamiento en esta ubicación.')
  })
})
