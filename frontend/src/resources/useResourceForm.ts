import { ref, shallowRef } from 'vue'

import type { FieldErrors } from './errors'
import { send, type CsrfHeaders } from './requests'

type FormFailure = 'unavailable' | 'rejected' | 'conflict'

interface ResourceFormOptions<T> {
  /** Campos del formulario que pueden mostrar un error de la API. */
  fields: () => string[]
  validate: () => FieldErrors
  request: (headers: CsrfHeaders) => Promise<{ data?: T; error?: unknown; response: Response }>
  saved: (entry: T) => void
}

/** Las propiedades del equipamiento llegan anidadas; el resto de los errores, en la raíz. */
function rejectedFields(body: unknown): string[] {
  if (typeof body !== 'object' || body === null) {
    return []
  }
  return Object.entries(body).flatMap(([name, detail]) =>
    name === 'properties' && typeof detail === 'object' && detail !== null && !Array.isArray(detail)
      ? Object.keys(detail).map(propertyKey)
      : [name],
  )
}

/** Clave de error de una propiedad del esquema, que puede llamarse igual que un campo propio de la pieza. */
export function propertyKey(name: string): string {
  return `properties.${name}`
}

/** Ciclo de envío común: validar, guardar y asociar los rechazos de la API con sus campos. */
export function useResourceForm<T>(options: ResourceFormOptions<T>) {
  const saving = ref(false)
  const errors = shallowRef<FieldErrors>(new Map())
  const failure = ref<FormFailure | null>(null)
  const failureBody = shallowRef<unknown>()

  async function submit(): Promise<void> {
    if (saving.value) {
      return
    }

    failure.value = null
    errors.value = options.validate()
    if (errors.value.size) {
      return
    }

    saving.value = true
    const result = await send(options.request)
    saving.value = false

    if (result.ok) {
      if (result.data) {
        options.saved(result.data)
      }
      return
    }

    failureBody.value = result.error
    if (result.status === 409) {
      failure.value = 'conflict'
    } else if (result.status === 400) {
      const known = options.fields()
      const rejected = rejectedFields(result.error)
      // Los mensajes de la API están en inglés: se muestra uno propio en el idioma de la interfaz.
      errors.value = new Map(
        rejected.filter((name) => known.includes(name)).map((name) => [name, { code: 'invalid' }]),
      )
      if (errors.value.size < rejected.length || !rejected.length) {
        failure.value = 'rejected'
      }
    } else {
      failure.value = 'unavailable'
    }
  }

  return { saving, errors, failure, failureBody, submit }
}
