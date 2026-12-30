import { ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { useSessionStore } from '@/stores/session'

type SaveRequest = (headers: Record<string, string>) => Promise<{ error?: unknown; response: Response }>

/** Los errores de validación llegan anidados por campo y ya traducidos. */
function validationMessages(error: unknown): string[] {
  if (typeof error === 'string') {
    return [error]
  }
  if (typeof error !== 'object' || error === null) {
    return []
  }
  return [...new Set(Object.values(error).flatMap(validationMessages))]
}

/** Envía una escritura con el token CSRF y expone su progreso y sus errores. */
export function useSave() {
  const { t } = useI18n()
  const session = useSessionStore()
  const saving = ref(false)
  const errors = ref<string[]>([])

  async function save(request: SaveRequest): Promise<boolean> {
    if (saving.value) {
      return false
    }

    saving.value = true
    errors.value = []

    try {
      const csrfToken = await session.getCsrfToken()
      if (csrfToken) {
        const { error, response } = await request({ 'X-CSRFToken': csrfToken })
        if (response.ok) {
          return true
        }
        if (response.status === 400) {
          errors.value = validationMessages(error)
        }
      }
    } catch {
      // Sin respuesta del servidor: se informa el error genérico.
    } finally {
      saving.value = false
    }

    if (errors.value.length === 0) {
      errors.value = [t('schedule.saveError')]
    }
    return false
  }

  return { saving, errors, save }
}
