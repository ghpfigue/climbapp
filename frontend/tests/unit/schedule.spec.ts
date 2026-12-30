import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { apiClient } from '@/api'
import { i18n } from '@/i18n'
import { formatDuration, startOfWeek, todayIn } from '@/schedule/dates'
import type {
  Occurrence,
  RecurringActivity,
  ScheduleConstraint,
  TemporaryModification,
} from '@/schedule/types'
import { groupByDay, isModified } from '@/schedule/week'
import ScheduleView from '@/views/ScheduleView.vue'

const MONDAY = '2026-12-28'
const stamps = { owner: 1, created_at: '2026-12-01T10:00:00Z', updated_at: '2026-12-01T10:00:00Z' }

function occurrence(date: string, overrides: Partial<Occurrence> = {}): Occurrence {
  return {
    occurrence: { recurring_activity: 1, occasional_activity: null, date },
    type: 'climbing',
    starts_at: `${date}T18:00:00-03:00`,
    ends_at: `${date}T19:30:00-03:00`,
    duration_s: 5400,
    location: null,
    flexibility: 'flexible',
    is_locked: false,
    is_removable: true,
    is_replaceable: true,
    is_reschedulable: true,
    is_completed: false,
    start_time_issue: null,
    overlaps: [],
    ...overrides,
  }
}

function recurringActivity(overrides: Partial<RecurringActivity> = {}): RecurringActivity {
  return {
    ...stamps,
    id: 1,
    type: 'climbing',
    weekdays: [2],
    starts_on: '2026-01-01',
    ends_on: null,
    start_time: '18:00:00',
    time_zone: 'America/Argentina/Cordoba',
    duration_s: 5400,
    location: null,
    flexibility: 'flexible',
    is_locked: false,
    is_removable: true,
    is_replaceable: true,
    is_reschedulable: true,
    ...overrides,
  }
}

function modification(overrides: Partial<TemporaryModification> = {}): TemporaryModification {
  return {
    ...stamps,
    id: 7,
    recurring_activity: 1,
    action: 'change',
    starts_on: '2026-12-29',
    ends_on: '2026-12-29',
    start_time: '20:00:00',
    duration_s: null,
    location: null,
    ...overrides,
  }
}

describe('fechas de la agenda', () => {
  it('la semana empieza el lunes, también para un domingo y al cambiar de año', () => {
    expect(startOfWeek('2027-01-03')).toBe(MONDAY)
    expect(startOfWeek(MONDAY)).toBe(MONDAY)
  })

  it('calcula hoy en la zona de la persona', () => {
    const now = new Date('2026-12-30T01:00:00Z')
    expect(todayIn('America/Argentina/Cordoba', now)).toBe('2026-12-29')
    expect(todayIn('UTC', now)).toBe('2026-12-30')
  })

  it('muestra las duraciones en horas y minutos', () => {
    expect([1800, 3600, 5400].map(formatDuration)).toEqual(['30 min', '1 h', '1 h 30 min'])
  })

  it('agrupa por la fecha local y muestra el lunes lo que empezó el domingo', () => {
    const late = occurrence('2026-12-29', { starts_at: '2026-12-29T23:30:00-03:00' })
    const previous = occurrence('2026-12-27', { starts_at: '2026-12-27T23:00:00-03:00' })
    const days = groupByDay([previous, late], MONDAY)

    expect(days).toHaveLength(7)
    expect(days[0].occurrences).toEqual([previous])
    expect(days[1].occurrences).toEqual([late])
  })

  it('marca como modificada solo la ocurrencia alcanzada por el cambio', () => {
    const changes = [modification()]
    expect(isModified(occurrence('2026-12-29'), changes)).toBe(true)
    expect(isModified(occurrence('2027-01-05'), changes)).toBe(false)
    expect(isModified(occurrence('2026-12-29'), [modification({ action: 'cancel' })])).toBe(false)
  })
})

describe('vista de agenda', () => {
  let wrapper: VueWrapper
  let data: Record<string, unknown>

  function ok(body: unknown, status = 200) {
    return { data: body, response: new Response(null, { status }) }
  }

  function mockPost(handler: (path: string, body: never) => unknown) {
    return vi.spyOn(apiClient, 'POST').mockImplementation((async (
      path: string,
      options: { body: never },
    ) => handler(path, options.body)) as never)
  }

  async function mountView(path = '/schedule') {
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: '/schedule', name: 'schedule', component: ScheduleView }],
    })
    await router.push(path)
    const pinia = createPinia()
    setActivePinia(pinia)
    wrapper = mount(ScheduleView, {
      attachTo: document.body,
      global: { plugins: [i18n, router, pinia] },
    })
    await flushPromises()
  }

  function button(text: string) {
    const found = wrapper.findAll('button').find((item) => item.text() === text)
    if (!found) {
      throw new Error(`No hay un botón "${text}"`)
    }
    return found
  }

  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'], now: new Date('2026-12-30T12:00:00Z') })
    i18n.global.locale.value = 'es'
    // jsdom no implementa los diálogos modales.
    HTMLDialogElement.prototype.showModal = function () {
      this.open = true
    }
    HTMLDialogElement.prototype.close = function () {
      this.open = false
    }

    data = {
      '/api/profile/preferences': { language: 'es', time_zone: 'America/Argentina/Cordoba' },
      '/api/auth/csrf': { csrf_token: 'csrf' },
      '/api/locations': [],
      '/api/schedule/occurrences': [],
      '/api/schedule/recurring-activities': [recurringActivity()],
      '/api/schedule/occasional-activities': [],
      '/api/schedule/temporary-modifications': [],
      '/api/schedule/constraints': [],
    }
    vi.spyOn(apiClient, 'GET').mockImplementation((async (path: string) => ok(data[path])) as never)
  })

  afterEach(() => {
    wrapper?.unmount()
    vi.restoreAllMocks()
    vi.useRealTimers()
  })

  it('distingue actividades fijas, flexibles, bloqueadas y ocasionales', async () => {
    data['/api/schedule/occurrences'] = [
      occurrence('2026-12-28', { flexibility: 'fixed' }),
      occurrence('2026-12-29'),
      occurrence('2026-12-30', { flexibility: 'fixed', is_locked: true }),
      occurrence('2026-12-31', {
        occurrence: { recurring_activity: null, occasional_activity: 3, date: '2026-12-31' },
      }),
    ]
    await mountView()

    const cards = wrapper.findAll('.activity')
    const badges = cards.map((card) => card.findAll('.activity-badge').map((badge) => badge.text()))
    expect(badges).toEqual([['Fija'], ['Flexible'], ['Fija', 'Bloqueada'], ['Flexible', 'Ocasional']])
    expect(cards.map((card) => card.classes().filter((name) => name !== 'activity'))).toEqual([
      ['activity--fixed'],
      ['activity--flexible'],
      ['activity--fixed', 'activity--locked'],
      ['activity--flexible', 'activity--occasional'],
    ])
  })

  it('refleja en la semana una cancelación temporal y permite deshacerla', async () => {
    const usual = [occurrence('2026-12-29')]
    data['/api/schedule/occurrences'] = usual
    const post = mockPost((_path, body) => {
      data['/api/schedule/temporary-modifications'] = [
        modification({ action: 'cancel', start_time: null }),
      ]
      data['/api/schedule/occurrences'] = []
      return ok(body, 201)
    })
    await mountView()

    await wrapper.get('.activity').trigger('click')
    await button('Cancelar o cambiar por unos días').trigger('click')
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    expect(post).toHaveBeenCalledWith('/api/schedule/temporary-modifications', {
      headers: { 'X-CSRFToken': 'csrf' },
      body: {
        recurring_activity: 1,
        action: 'cancel',
        starts_on: '2026-12-29',
        ends_on: '2026-12-29',
      },
    })
    expect(wrapper.find('dialog').exists()).toBe(false)
    expect(wrapper.findAll('.activity')).toHaveLength(0)
    expect(wrapper.get('[data-modification="7"]').text()).toContain('Cancelada: Escalada')

    vi.spyOn(apiClient, 'DELETE').mockImplementation((async () => {
      data['/api/schedule/temporary-modifications'] = []
      data['/api/schedule/occurrences'] = usual
      return ok(undefined, 204)
    }) as never)
    await button('Deshacer').trigger('click')
    await flushPromises()

    expect(wrapper.findAll('.activity')).toHaveLength(1)
    expect(wrapper.find('[data-modification]').exists()).toBe(false)
  })

  it('muestra la semana de una actividad ocasional creada para más adelante', async () => {
    const post = mockPost((_path, body) => ok(body, 201))
    await mountView()

    await button('Agregar actividad').trigger('click')
    await wrapper.get('input[value="occasional"]').setValue()
    await wrapper.get('dialog input[type="date"]').setValue('2027-01-14')
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    expect(post.mock.calls[0]).toMatchObject([
      '/api/schedule/occasional-activities',
      { body: { type: 'climbing', date: '2027-01-14', duration_s: 3600 } },
    ])
    expect(wrapper.findAll('.week__day').map((day) => day.attributes('data-date'))[0]).toBe('2027-01-11')
  })

  it('no reenvía la ubicación si no cambió, porque puede estar archivada', async () => {
    data['/api/locations'] = [
      { ...stamps, id: 4, name: 'Muro viejo', type: 'climbing_gym', is_archived: true },
    ]
    data['/api/schedule/recurring-activities'] = [recurringActivity({ location: 4 })]
    data['/api/schedule/occurrences'] = [occurrence('2026-12-29')]
    const patch = vi.spyOn(apiClient, 'PATCH').mockResolvedValue(ok({}) as never)
    await mountView()

    await wrapper.get('.activity').trigger('click')
    await button('Editar todas las semanas').trigger('click')
    expect(wrapper.get('dialog').text()).toContain('Muro viejo')
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    const [, options] = patch.mock.calls[0] as unknown as [string, { body: object }]
    expect(options.body).toMatchObject({ weekdays: [2], start_time: '18:00', ends_on: null })
    expect(options.body).not.toHaveProperty('location')
  })

  it('ignora la respuesta de una semana que ya no se está mirando', async () => {
    await mountView()
    const resolvers: ((value: unknown) => void)[] = []
    vi.mocked(apiClient.GET).mockImplementation(((path: string) =>
      path === '/api/schedule/occurrences'
        ? new Promise((resolve) => resolvers.push(resolve))
        : Promise.resolve(ok(data[path]))) as never)

    const next = wrapper.get('button[aria-label="Semana siguiente"]')
    await next.trigger('click')
    await next.trigger('click')
    resolvers[1](ok([occurrence('2027-01-12')]))
    await flushPromises()
    resolvers[0](ok([occurrence('2027-01-05')]))
    await flushPromises()

    expect(wrapper.get('.week__day').attributes('data-date')).toBe('2027-01-11')
    expect(wrapper.findAll('.activity')).toHaveLength(1)
  })

  it('muestra una restricción obligatoria con otra etiqueta que las preferencias', async () => {
    const soft: ScheduleConstraint = {
      ...stamps,
      id: 1,
      type: 'time_window',
      severity: 'soft',
      parameters: { weekdays: [1, 2, 3, 4, 5, 6, 7], start_time: '18:00:00', end_time: '22:00:00' },
    }
    data['/api/schedule/constraints'] = [soft]
    const post = mockPost((_path, body: ScheduleConstraint) => {
      data['/api/schedule/constraints'] = [soft, { ...stamps, ...body, id: 2 }]
      return ok(body, 201)
    })
    await mountView('/schedule?section=constraints')

    await button('Agregar restricción').trigger('click')
    await wrapper.get('dialog form').trigger('submit')
    expect(wrapper.get('[role="alert"]').text()).toBe('Elegí al menos un día de la semana.')
    expect(post).not.toHaveBeenCalled()

    await wrapper.get('input[aria-label="domingo"]').setValue(true)
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    expect(post.mock.calls[0]).toMatchObject([
      '/api/schedule/constraints',
      { body: { type: 'rest_days', severity: 'hard', parameters: { weekdays: [7] } } },
    ])
    const hardGroup = wrapper.get('[data-severity="hard"]')
    expect(hardGroup.get('.severity-badge--hard').text()).toBe('Obligatoria')
    expect(hardGroup.text()).toContain('domingo')
    const softGroup = wrapper.get('[data-severity="soft"]')
    expect(softGroup.get('.severity-badge--soft').text()).toBe('Preferencia')
    expect(softGroup.text()).toContain('Todos los días · 18:00–22:00')
  })

  it('muestra los errores de validación del servidor y conserva el formulario', async () => {
    mockPost(() => ({
      error: { type: ['Ya tenés una duración máxima.'] },
      response: new Response(null, { status: 400 }),
    }))
    await mountView('/schedule?section=constraints')

    await button('Agregar restricción').trigger('click')
    await wrapper.get('dialog select').setValue('max_duration')
    await wrapper.get('dialog input[type="number"]').setValue('2')
    await wrapper.get('dialog input[type="number"]').trigger('change')
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    expect(wrapper.get('dialog [role="alert"]').text()).toBe('Ya tenés una duración máxima.')
  })
})
