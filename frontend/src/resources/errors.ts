/** Error de un campo: `code` es una clave de `resources.errors` e `index`, la posición dentro de una lista. */
export interface FieldError {
  code: string
  params?: Record<string, string | number>
  index?: number
}

/** Un mapa evita confundir nombres de propiedades libres, como `constructor`, con los heredados de Object. */
export type FieldErrors = Map<string, FieldError>
