import { expect, test } from '@playwright/test'

test.beforeEach(async ({ page }) => {
  await page.route('**/api/auth/me', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ id: 1, username: 'atleta' }),
    })
  })
})

test('el layout muestra la navegación en español', async ({ page }) => {
  await page.goto('/')

  const nav = page.getByRole('navigation', { name: 'Navegación principal' })
  await expect(nav).toBeVisible()

  for (const label of ['Inicio', 'Agenda', 'Sesiones', 'Escalada', 'Ubicaciones', 'Ajustes']) {
    await expect(nav.getByRole('link', { name: label })).toBeVisible()
  }

  await expect(page.getByRole('heading', { level: 1, name: 'Inicio' })).toBeVisible()
})

test('el selector de idioma muestra los textos del layout en inglés', async ({ page }) => {
  await page.goto('/')

  await page.getByLabel('Idioma').selectOption('en')

  const nav = page.getByRole('navigation', { name: 'Main navigation' })
  await expect(nav).toBeVisible()

  for (const label of ['Home', 'Schedule', 'Sessions', 'Climbing', 'Locations', 'Settings']) {
    await expect(nav.getByRole('link', { name: label })).toBeVisible()
  }

  await expect(page.getByRole('heading', { level: 1, name: 'Home' })).toBeVisible()
  await expect(page.getByRole('heading', { level: 1, name: 'Inicio' })).toHaveCount(0)
})

test('el idioma elegido se mantiene al recargar', async ({ page }) => {
  await page.goto('/')
  await page.getByLabel('Idioma').selectOption('en')

  await page.reload()

  await expect(page.getByRole('navigation', { name: 'Main navigation' })).toBeVisible()
  await expect(page.getByRole('heading', { level: 1, name: 'Home' })).toBeVisible()
})

test('el build de producción incluye un manifest PWA válido', async ({ page, request }) => {
  await page.goto('/')

  await expect(page.locator('link[rel="manifest"]')).toHaveAttribute('href', '/manifest.webmanifest')

  const response = await request.get('/manifest.webmanifest')
  expect(response.ok()).toBeTruthy()

  const manifest = await response.json()

  expect(manifest.name).toBe('ClimbApp')
  expect(manifest.short_name).toBe('ClimbApp')
  expect(manifest.start_url).toBe('/')
  expect(manifest.scope).toBe('/')
  expect(manifest.display).toBe('standalone')
  expect(manifest.theme_color).toBeTruthy()
  expect(manifest.background_color).toBeTruthy()
  expect(manifest.lang).toBe('es')

  const sizes = (manifest.icons as Array<{ sizes: string; type: string; src: string }>).map(
    (icon) => icon.sizes,
  )
  expect(sizes).toContain('192x192')
  expect(sizes).toContain('512x512')

  for (const icon of manifest.icons as Array<{ src: string }>) {
    const iconResponse = await request.get(icon.src)
    expect(iconResponse.ok()).toBeTruthy()
    expect(iconResponse.headers()['content-type']).toContain('image/png')
  }
})

test('abre el shell guardado y avisa cuando no hay conexión', async ({ page, context }) => {
  await page.goto('/')
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready
  })

  // La recarga en línea deja la página controlada por el service worker activado.
  await page.reload()
  await expect(page.getByRole('heading', { level: 1, name: 'Inicio' })).toBeVisible()

  await context.setOffline(true)
  try {
    await page.reload({ waitUntil: 'domcontentloaded' })

    await expect(page.getByRole('heading', { level: 1, name: 'Inicio' })).toBeVisible()
    await expect(page.getByRole('status').filter({ hasText: 'Sin conexión.' })).toBeVisible()
  } finally {
    await context.setOffline(false)
  }
})
