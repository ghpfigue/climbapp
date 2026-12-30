import { expect, test, type Route } from '@playwright/test'

const hangboardSchema = {
  type: 'object',
  required: ['hold_depths'],
  properties: {
    hold_depths: { type: 'array', items: { type: 'number', 'x-unit': 'm', exclusiveMinimum: 0 }, uniqueItems: true },
    grip_types: { type: 'array', items: { type: 'string', enum: ['jug', 'sloper', 'crimp'] }, uniqueItems: true },
    mounting: { type: 'string', enum: ['wall', 'doorway'] },
  },
}

async function json(route: Route, body: unknown, status = 200) {
  await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) })
}

test('agrega equipamiento a una ubicación desde un formulario generado por su esquema', async ({ page }) => {
  await page.route('**/api/auth/me', (route) => json(route, { id: 1, username: 'atleta' }))
  await page.route('**/api/auth/csrf', (route) => json(route, { csrf_token: 'csrf-renovado' }))
  await page.route('**/api/profile/preferences', (route) => json(route, { unit_system: 'metric' }))
  const home = { id: 1, owner: 1, name: 'Casa', type: 'home', is_archived: false }
  await page.route('**/api/locations', (route) => json(route, [home]))
  await page.route('**/api/locations/1', (route) => json(route, home))
  await page.route('**/api/equipment-types', (route) => json(route, [
    { id: 5, owner: null, name: 'Hangboard', description: 'Tabla de agarre.', properties_schema: hangboardSchema },
  ]))
  await page.route('**/api/availability-windows?**', (route) => json(route, [
    { id: 30, location: 1, weekdays: [1, 2, 3, 4, 5, 6, 7], starts_at: '08:00:00', ends_at: '00:00:00' },
  ]))
  await page.route('**/api/availability-exceptions?**', (route) => json(route, []))
  await page.route('**/api/equipment-items?**', (route) => json(route, []))
  await page.route('**/api/equipment-items', async (route) => {
    expect(route.request().headers()['x-csrftoken']).toBe('csrf-renovado')
    expect(route.request().postDataJSON()).toEqual({
      location: 1,
      equipment_type: 5,
      name: '',
      properties: { hold_depths: [{ value: 12.5, unit: 'mm' }], grip_types: ['crimp'] },
    })
    await json(route, {
      id: 20,
      location: 1,
      equipment_type: 5,
      name: '',
      properties: { hold_depths: [0.0125], grip_types: ['crimp'] },
      properties_schema: hangboardSchema,
    }, 201)
  })

  await page.goto('/')
  await page.getByRole('navigation').getByRole('link', { name: 'Ubicaciones' }).click()
  await page.getByRole('link', { name: 'Casa' }).click()
  await expect(page.getByRole('heading', { level: 1, name: 'Casa' })).toBeVisible()
  await expect(page.getByText('Todos los días · 08:00–24:00')).toBeVisible()
  await expect(page.getByText('Todavía no hay equipamiento en esta ubicación.')).toBeVisible()

  await page.getByRole('button', { name: 'Agregar equipamiento' }).click()
  await page.getByLabel('Tipo de equipamiento').selectOption('Hangboard')
  await page.getByRole('button', { name: 'Guardar' }).click()

  const summary = page.getByRole('alert')
  await expect(summary).toBeFocused()
  await summary.getByRole('link', { name: /Profundidad de las regletas/ }).click()
  const depth = page.getByRole('textbox', { name: 'Profundidad de las regletas (mm), valor 1' })
  await expect(depth).toBeFocused()
  await expect(depth).toHaveAccessibleDescription('Completá este dato.')

  await depth.fill('12,5')
  await page.getByLabel('Regleta (crimp)').check()
  await page.getByRole('button', { name: 'Guardar' }).click()

  await expect(page.getByRole('heading', { level: 3, name: 'Hangboard' })).toBeVisible()
  await expect(page.getByText('12,5 mm')).toBeVisible()

  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
  expect(overflow).toBeLessThanOrEqual(0)
})
