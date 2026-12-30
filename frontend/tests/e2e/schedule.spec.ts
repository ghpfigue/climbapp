import { expect, test, type Route } from '@playwright/test'

const stamps = { owner: 1, created_at: '2026-12-01T10:00:00Z', updated_at: '2026-12-01T10:00:00Z' }

function occurrence(id: number, date: string, start: string, end: string, overrides = {}) {
  return {
    occurrence: { recurring_activity: id, occasional_activity: null, date },
    type: 'climbing',
    starts_at: `${date}T${start}:00-03:00`,
    ends_at: `${date}T${end}:00-03:00`,
    duration_s: 5400,
    location: 4,
    flexibility: 'fixed',
    is_locked: false,
    is_removable: true,
    is_replaceable: true,
    is_reschedulable: false,
    start_time_issue: null,
    overlaps: [],
    ...overrides,
  }
}

async function json(route: Route, body: unknown, status = 200) {
  await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) })
}

test.beforeEach(async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-12-30T12:00:00-03:00'))
  const modifications: Record<string, unknown>[] = []
  const constraints: Record<string, unknown>[] = []

  await page.route('**/api/**', async (route) => {
    const path = new URL(route.request().url()).pathname
    const method = route.request().method()
    if (method === 'POST') {
      expect(route.request().headers()['x-csrftoken']).toBe('csrf')
      const list = path.endsWith('constraints') ? constraints : modifications
      const item = { ...stamps, id: list.length + 1, ...route.request().postDataJSON() }
      list.push(item)
      await json(route, item, 201)
      return
    }

    const [change] = modifications
    const responses: Record<string, unknown> = {
      '/api/auth/me': { id: 1, username: 'atleta' },
      '/api/auth/csrf': { csrf_token: 'csrf' },
      '/api/profile/preferences': { language: 'es', time_zone: 'America/Argentina/Cordoba' },
      '/api/locations': [
        { ...stamps, id: 4, name: 'Muro Centro', type: 'climbing_gym', is_archived: false },
      ],
      '/api/schedule/recurring-activities': [
        {
          ...stamps,
          id: 1,
          type: 'climbing',
          weekdays: [1],
          starts_on: '2026-01-01',
          ends_on: null,
          start_time: '18:00:00',
          time_zone: 'America/Argentina/Cordoba',
          duration_s: 5400,
          location: 4,
          flexibility: 'fixed',
          is_locked: false,
        },
      ],
      '/api/schedule/occasional-activities': [],
      '/api/schedule/temporary-modifications': modifications,
      '/api/schedule/constraints': constraints,
      '/api/schedule/occurrences': [
        change
          ? occurrence(1, '2026-12-28', String(change.start_time), '21:30')
          : occurrence(1, '2026-12-28', '18:00', '19:30'),
        occurrence(2, '2026-12-29', '07:00', '08:30', { type: 'cardio', flexibility: 'flexible' }),
        occurrence(3, '2026-12-30', '19:00', '20:30', { type: 'strength', is_locked: true }),
        occurrence(4, '2027-01-02', '10:00', '11:30', {
          type: 'other_sport',
          occurrence: { recurring_activity: null, occasional_activity: 9, date: '2027-01-02' },
        }),
      ],
    }
    await json(route, responses[path], path in responses ? 200 : 404)
  })
})

test('la semana distingue las actividades y refleja un cambio temporal', async ({ page }, testInfo) => {
  await page.goto('/schedule')
  await expect(page.getByRole('heading', { level: 1, name: 'Agenda' })).toBeVisible()

  const monday = page.locator('[data-date="2026-12-28"]')
  await expect(monday.getByText('Fija', { exact: true })).toBeVisible()
  await expect(page.locator('[data-date="2026-12-29"]').getByText('Flexible')).toBeVisible()
  await expect(page.locator('[data-date="2026-12-30"]').getByText('Bloqueada')).toBeVisible()
  await expect(page.locator('[data-date="2027-01-02"]').getByText('Ocasional')).toBeVisible()
  await page.screenshot({ path: testInfo.outputPath('week.png'), fullPage: true })

  await monday.getByRole('button').click()
  await page.getByRole('button', { name: 'Cancelar o cambiar por unos días' }).click()
  const form = page.getByRole('dialog', { name: 'Cambio temporal' })
  await form.getByLabel('Cambiar horario, duración o ubicación').check()
  await form.getByLabel('Nueva hora de inicio').fill('20:00')
  await page.screenshot({ path: testInfo.outputPath('modification.png') })
  await form.getByRole('button', { name: 'Guardar' }).click()

  await expect(form).toBeHidden()
  await expect(monday.getByText('20:00–21:30')).toBeVisible()
  await expect(monday.getByText('Modificada')).toBeVisible()
  await expect(page.getByText('Modificada: Escalada')).toBeVisible()
})

test('una restricción obligatoria se distingue de una preferencia', async ({ page }, testInfo) => {
  await page.goto('/schedule')
  await page.getByRole('link', { name: 'Restricciones' }).click()
  await expect(page.locator('.app-nav__link.is-active')).toHaveText('Agenda')

  for (const [severity, weekday] of [
    ['Obligatoria', 'domingo'],
    ['Preferencia', 'viernes'],
  ]) {
    await page.getByRole('button', { name: 'Agregar restricción' }).click()
    const form = page.getByRole('dialog')
    await form.getByRole('radio', { name: severity }).check()
    await form.getByLabel(weekday).check()
    if (severity === 'Obligatoria') {
      await page.screenshot({ path: testInfo.outputPath('constraint-form.png') })
    }
    await form.getByRole('button', { name: 'Guardar' }).click()
    await expect(form).toBeHidden()
  }

  const hard = page.getByRole('button', { name: /domingo/ })
  await expect(hard.getByText('Obligatoria')).toBeVisible()
  await expect(page.getByRole('button', { name: /viernes/ }).getByText('Preferencia')).toBeVisible()
  await page.screenshot({ path: testInfo.outputPath('constraints.png'), fullPage: true })
})
