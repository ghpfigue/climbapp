import { useI18n } from 'vue-i18n'

import { formatNumber, type SchemaField } from './schemaForm'

/** Textos de las propiedades: el catálogo común se traduce y los tipos propios usan lo que escribió el atleta. */
export function useSchemaText() {
  const { t, te, locale } = useI18n()

  function translated(key: string): string {
    return te(key) ? t(key) : ''
  }

  function humanize(name: string): string {
    const text = name.replaceAll('_', ' ').trim()
    return text.charAt(0).toUpperCase() + text.slice(1)
  }

  function fieldLabel(field: SchemaField, isCommon: boolean): string {
    return field.title
      || (isCommon && translated(`resources.properties.${field.name}`))
      || humanize(field.name)
  }

  function fieldLabelWithUnit(field: SchemaField, isCommon: boolean): string {
    const label = fieldLabel(field, isCommon)
    return field.inputUnit ? `${label} (${field.inputUnit})` : label
  }

  function optionLabel(option: string, isCommon: boolean): string {
    return isCommon ? translated(`resources.options.${option}`) || humanize(option) : option
  }

  function valueText(field: SchemaField, value: unknown, isCommon: boolean): string {
    const texts = (Array.isArray(value) ? value : [value]).map((item) => {
      if (typeof item === 'boolean') {
        return t(item ? 'resources.yes' : 'resources.no')
      }
      if (typeof item === 'number') {
        return formatNumber(field, item, locale.value)
      }
      return field.kind === 'choice' ? optionLabel(String(item), isCommon) : String(item)
    })
    // El punto y coma evita confundir el separador con la coma decimal.
    const text = texts.join(field.kind === 'number' ? '; ' : ', ')
    return field.inputUnit ? `${text} ${field.inputUnit}` : text
  }

  return { fieldLabel, fieldLabelWithUnit, optionLabel, valueText }
}
