import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { describe, expect, it, vi } from 'vitest'

import {
  createApiClient,
  onSessionExpired,
  SESSION_EXPIRED_EVENT,
  type components,
  type SessionExpiredDetail,
} from '@/api'

const FRONTEND_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const BACKEND_SCHEMA_PATH = resolve(FRONTEND_ROOT, '../backend/openapi.json')
const GENERATED_SCHEMA_TS_PATH = resolve(FRONTEND_ROOT, 'src/api/schema.ts')
const GENERATE_SCRIPT_PATH = resolve(FRONTEND_ROOT, 'scripts/generate-api.mjs')

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

describe('cliente API tipado generado desde OpenAPI', () => {
  it('consume endpoints tipados del esquema como /api/health', async () => {
    const payload: components['schemas']['HealthResponse'] = {
      status: 'ok',
      database: 'ok',
      redis: 'ok',
    }
    const fetchMock = vi.fn(async () => jsonResponse(payload, 200))

    const client = createApiClient({
      baseUrl: 'https://climbapp.test',
      fetch: fetchMock,
    })

    const { data, error, response } = await client.GET('/api/health')

    expect(response.status).toBe(200)
    expect(error).toBeUndefined()
    expect(data).toEqual(payload)
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })

  it('emite un evento de sesión expirada al recibir una respuesta 401', async () => {
    const fetchMock = vi.fn(async () => jsonResponse({ detail: 'Authentication credentials were not provided.' }, 401))
    const events: SessionExpiredDetail[] = []
    const callbackDetails: SessionExpiredDetail[] = []

    const unsubscribe = onSessionExpired((detail) => {
      events.push(detail)
    })

    try {
      const client = createApiClient({
        baseUrl: 'https://climbapp.test',
        fetch: fetchMock,
        onSessionExpired: (detail) => {
          callbackDetails.push(detail)
        },
      })

      const { response } = await client.GET('/api/health')

      expect(response.status).toBe(401)
      expect(events).toHaveLength(1)
      expect(events[0]?.status).toBe(401)
      expect(events[0]?.method).toBe('GET')
      expect(events[0]?.url).toBe('https://climbapp.test/api/health')
      expect(events[0]?.response.status).toBe(401)
      expect(callbackDetails).toEqual(events)
    } finally {
      unsubscribe()
    }
  })

  it('no emite evento de sesión expirada en respuestas distintas de 401 y permite desuscribirse', async () => {
    const target = new EventTarget()
    const received: string[] = []

    const unsubscribe = onSessionExpired((detail, event) => {
      received.push(`${event.type}:${detail.status}`)
    }, target)

    const clientOk = createApiClient({
      baseUrl: 'https://climbapp.test',
      eventTarget: target,
      fetch: vi.fn(async () =>
        jsonResponse({ status: 'unavailable', database: 'ok', redis: 'unavailable' }, 503),
      ),
    })

    await clientOk.GET('/api/health')
    expect(received).toEqual([])

    unsubscribe()

    const client401 = createApiClient({
      baseUrl: 'https://climbapp.test',
      eventTarget: target,
      fetch: vi.fn(async () => jsonResponse({ detail: 'Expired' }, 401)),
    })

    await client401.GET('/api/health')
    expect(received).toEqual([])
    expect(SESSION_EXPIRED_EVENT).toBe('climbapp:session-expired')
  })

  it('verifica que el cliente generado coincida con el esquema OpenAPI y falla si cambia sin regenerar', () => {
    const checkResult = execFileSync(
      process.execPath,
      [GENERATE_SCRIPT_PATH, '--check', '--from-schema'],
      { cwd: FRONTEND_ROOT, encoding: 'utf-8' },
    )
    expect(checkResult).toContain('up to date')

    const tempDir = mkdtempSync(resolve(tmpdir(), 'climbapp-openapi-'))
    try {
      const modifiedSchemaPath = resolve(tempDir, 'openapi.json')
      const schema = JSON.parse(readFileSync(BACKEND_SCHEMA_PATH, 'utf-8')) as Record<string, unknown>
      const paths = schema.paths as Record<string, unknown>
      paths['/api/new-unregenerated-endpoint'] = {
        get: {
          operationId: 'new_endpoint_retrieve',
          responses: {
            '200': {
              description: 'ok',
            },
          },
        },
      }
      writeFileSync(modifiedSchemaPath, JSON.stringify(schema, null, 2), 'utf-8')

      expect(() =>
        execFileSync(
          process.execPath,
          [
            GENERATE_SCRIPT_PATH,
            '--check',
            '--schema',
            modifiedSchemaPath,
            '--output',
            GENERATED_SCHEMA_TS_PATH,
          ],
          { cwd: FRONTEND_ROOT, encoding: 'utf-8', stdio: 'pipe' },
        ),
      ).toThrow(/out of date/)
    } finally {
      rmSync(tempDir, { recursive: true, force: true })
    }
  })
})
