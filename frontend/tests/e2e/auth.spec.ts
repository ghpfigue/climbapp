import { expect, test } from '@playwright/test'

test('una ruta privada vuelve a su URL original después del login', async ({ page }) => {
  await page.route('**/api/auth/me', async (route) => {
    await route.fulfill({
      status: 401,
      contentType: 'application/json',
      body: JSON.stringify({ detail: 'Unauthenticated' }),
    })
  })
  await page.route('**/api/auth/csrf', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ csrf_token: 'token-inicial' }),
    })
  })
  await page.route('**/api/auth/login', async (route) => {
    expect(route.request().headers()['x-csrftoken']).toBe('token-inicial')
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        user: { id: 1, username: 'atleta' },
        csrf_token: 'token-renovado',
      }),
    })
  })

  await page.goto('/sessions?filter=planned')
  await expect(page.getByRole('heading', { level: 1, name: 'Iniciar sesión' })).toBeVisible()

  await page.getByLabel('Usuario', { exact: true }).fill('atleta')
  await page.getByLabel('Contraseña', { exact: true }).fill('secreto')
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click()

  await expect(page).toHaveURL('/sessions?filter=planned')
  await expect(page.getByRole('heading', { level: 1, name: 'Sesiones' })).toBeVisible()
})

test('las credenciales inválidas muestran un aviso accesible', async ({ page }) => {
  await page.route('**/api/auth/csrf', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ csrf_token: 'token-inicial' }),
    })
  })
  await page.route('**/api/auth/login', async (route) => {
    await route.fulfill({
      status: 401,
      contentType: 'application/json',
      body: JSON.stringify({ detail: 'Invalid credentials.' }),
    })
  })

  await page.goto('/login')
  await page.getByLabel('Usuario', { exact: true }).fill('atleta')
  await page.getByLabel('Contraseña', { exact: true }).fill('incorrecta')
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click()

  await expect(page.getByRole('alert')).toHaveText(
    'El usuario o la contraseña no son correctos.',
  )
  await expect(page.getByLabel('Usuario', { exact: true })).toHaveAttribute(
    'aria-describedby',
    'login-error',
  )
})
