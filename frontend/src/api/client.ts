import createFetchClient, { type Client, type ClientOptions, type Middleware } from 'openapi-fetch'

import type { components, operations, paths } from './schema'

export type { components, operations, paths }
export type ApiClient = Client<paths>

export const SESSION_EXPIRED_EVENT = 'climbapp:session-expired'

export interface SessionExpiredDetail {
  status: 401
  url: string
  method: string
  response: Response
}

export type SessionExpiredListener = (
  detail: SessionExpiredDetail,
  event: CustomEvent<SessionExpiredDetail>,
) => void

export interface ApiClientOptions extends ClientOptions {
  eventTarget?: EventTarget
  onSessionExpired?: (detail: SessionExpiredDetail) => void
}

function defaultEventTarget(): EventTarget | undefined {
  if (typeof window !== 'undefined' && typeof window.dispatchEvent === 'function') {
    return window
  }
  if (typeof globalThis !== 'undefined' && typeof globalThis.dispatchEvent === 'function') {
    return globalThis
  }
  return undefined
}

export function onSessionExpired(
  listener: SessionExpiredListener,
  target: EventTarget | undefined = defaultEventTarget(),
): () => void {
  if (!target) {
    return () => {}
  }

  const handler: EventListener = (event: Event) => {
    const customEvent = event as CustomEvent<SessionExpiredDetail>
    listener(customEvent.detail, customEvent)
  }

  target.addEventListener(SESSION_EXPIRED_EVENT, handler)
  return () => {
    target.removeEventListener(SESSION_EXPIRED_EVENT, handler)
  }
}

export function createApiClient(options: ApiClientOptions = {}): ApiClient {
  const { eventTarget, onSessionExpired: onSessionExpiredCallback, ...clientOptions } = options

  const client = createFetchClient<paths>({
    baseUrl: '',
    credentials: 'same-origin',
    ...clientOptions,
  })

  const sessionExpiredMiddleware: Middleware = {
    async onResponse({ request, response }) {
      if (response.status === 401) {
        const detail: SessionExpiredDetail = {
          status: 401,
          url: request.url,
          method: request.method,
          response,
        }

        onSessionExpiredCallback?.(detail)

        const target = eventTarget ?? defaultEventTarget()
        if (target && typeof CustomEvent === 'function') {
          target.dispatchEvent(new CustomEvent<SessionExpiredDetail>(SESSION_EXPIRED_EVENT, { detail }))
        }
      }
      return response
    },
  }

  client.use(sessionExpiredMiddleware)
  return client
}

export const apiClient = createApiClient()
