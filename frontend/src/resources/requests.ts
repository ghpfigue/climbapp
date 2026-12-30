import { useSessionStore } from '@/stores/session'

export type CsrfHeaders = { 'X-CSRFToken': string }

interface ApiResult<T> {
  data?: T
  error?: unknown
  response: Response
}

export type SendResult<T> =
  | { ok: true; data: T | undefined }
  | { ok: false; status: number; error: unknown }

/** Envía una modificación con el token CSRF. Sin conexión o sin token, el estado es 0. */
export async function send<T>(request: (headers: CsrfHeaders) => Promise<ApiResult<T>>): Promise<SendResult<T>> {
  try {
    const csrfToken = await useSessionStore().getCsrfToken()
    if (!csrfToken) {
      return { ok: false, status: 0, error: undefined }
    }
    const { data, error, response } = await request({ 'X-CSRFToken': csrfToken })
    return response.ok ? { ok: true, data } : { ok: false, status: response.status, error }
  } catch {
    return { ok: false, status: 0, error: undefined }
  }
}
