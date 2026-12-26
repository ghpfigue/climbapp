import { expect, test, type Route } from '@playwright/test'

const preferences = {
  language: 'es',
  time_zone: 'America/Argentina/Cordoba',
  unit_system: 'metric',
  boulder_grade_system: 'fontainebleau',
  sport_grade_system: 'french',
}

function consent(type: string, status = 'not_granted') {
  const granted = status !== 'not_granted'
  return {
    type,
    current_version: 1,
    text: `Texto vigente para ${type}`,
    status,
    granted_version: granted ? 1 : null,
    granted_at: granted ? '2026-01-01T10:00:00Z' : null,
    status_changed_at: granted ? '2026-01-01T10:00:00Z' : null,
  }
}

function consents(externalStatus = 'not_granted') {
  return [
    consent('health_data'),
    consent('external_ai', externalStatus),
    consent('external_ai_sensitive_data'),
  ]
}

async function json(route: Route, body: unknown, status = 200) {
  await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) })
}

test.beforeEach(async ({ page }) => {
  await page.route('**/api/auth/me', async (route) => {
    await json(route, { id: 1, username: 'atleta' })
  })
})

test('los cambios de idioma y unidades se aplican y guardan desde preferencias', async ({ page }) => {
  const changes: unknown[] = []
  await page.route('**/api/profile/preferences', async (route) => {
    if (route.request().method() === 'GET') {
      await json(route, preferences)
      return
    }

    expect(route.request().headers()['x-csrftoken']).toBe('csrf-renovado')
    const body = route.request().postDataJSON() as Record<string, string>
    changes.push(body)
    await json(route, { ...preferences, ...body })
  })
  await page.route('**/api/auth/csrf', async (route) => {
    await json(route, { csrf_token: 'csrf-renovado' })
  })

  await page.goto('/settings')
  await expect(page.getByRole('heading', { level: 1, name: 'Ajustes' })).toBeVisible()

  await page.getByLabel('Idioma de la interfaz').selectOption('en')
  await expect(page.getByRole('heading', { level: 1, name: 'Settings' })).toBeVisible()
  await expect(page.getByText('Preferences saved.')).toBeVisible()

  await page.getByLabel('Unit system').selectOption('imperial')
  await expect(page.getByLabel('Unit system')).toHaveValue('imperial')
  await expect.poll(() => changes).toEqual([{ language: 'en' }, { unit_system: 'imperial' }])
})

test('revocar IA externa actualiza su estado y explica las funciones limitadas', async ({ page }) => {
  await page.route('**/api/consents', async (route) => {
    await json(route, consents('granted'))
  })
  await page.route('**/api/consents/revoke', async (route) => {
    expect(route.request().headers()['x-csrftoken']).toBe('csrf-renovado')
    expect(route.request().postDataJSON()).toEqual({ type: 'external_ai' })
    await json(route, consent('external_ai', 'revoked'))
  })
  await page.route('**/api/auth/csrf', async (route) => {
    await json(route, { csrf_token: 'csrf-renovado' })
  })

  await page.goto('/settings/privacy')
  const externalAi = page.locator('[data-consent-type="external_ai"]')
  await expect(externalAi.getByText('Otorgado', { exact: true })).toBeVisible()
  await externalAi.getByRole('button', { name: 'Revocar consentimiento para IA externa' }).click()

  await expect(externalAi.getByText('Revocado', { exact: true })).toBeVisible()
  await expect(externalAi.getByText('Funciones limitadas')).toBeVisible()
  await expect(externalAi.getByText(/propuestas y respuestas personalizadas/)).toBeVisible()
})

test('el borrado exige confirmación y contraseña y vuelve al login', async ({ page }) => {
  let deletionRequests = 0
  await page.route('**/api/consents', async (route) => {
    await json(route, consents())
  })
  await page.route('**/api/auth/csrf', async (route) => {
    await json(route, { csrf_token: 'csrf-renovado' })
  })
  await page.route('**/api/auth/delete-account', async (route) => {
    deletionRequests += 1
    expect(route.request().headers()['x-csrftoken']).toBe('csrf-renovado')
    expect(route.request().postDataJSON()).toEqual({ password: 'secreto' })
    await route.fulfill({ status: 204 })
  })

  await page.goto('/settings/privacy')
  await page.getByRole('button', { name: 'Eliminar mi cuenta' }).click()
  const submit = page.getByRole('button', { name: 'Eliminar definitivamente' })
  await expect(submit).toBeDisabled()
  expect(deletionRequests).toBe(0)

  await page.getByLabel('Entiendo que se eliminarán mi cuenta y mis datos personales.').check()
  await expect(submit).toBeDisabled()
  await page.getByLabel('Contraseña', { exact: true }).fill('secreto')
  await expect(submit).toBeEnabled()
  await submit.click()

  await expect(page).toHaveURL('/login?reason=deleted')
  await expect(page.getByText('Tu cuenta y tus datos personales fueron eliminados.')).toBeVisible()
  expect(deletionRequests).toBe(1)
})
