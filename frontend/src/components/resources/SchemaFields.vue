<script setup lang="ts">
import { nextTick } from 'vue'
import { useI18n } from 'vue-i18n'

import type { FieldErrors } from '@/resources/errors'
import type { FormValues, SchemaField } from '@/resources/schemaForm'
import { propertyKey } from '@/resources/useResourceForm'
import { useSchemaText } from '@/resources/useSchemaText'

import FormField from './FormField.vue'
import SchemaValueInput from './SchemaValueInput.vue'

const props = defineProps<{
  /** Prefijo de los identificadores: cada campo usa su posición, porque los nombres son texto libre. */
  idPrefix: string
  fields: SchemaField[]
  errors: FieldErrors
  /** El tipo pertenece al catálogo común. */
  isCommon: boolean
}>()
const values = defineModel<FormValues>({ required: true })

const { t } = useI18n()
const { fieldLabelWithUnit, optionLabel } = useSchemaText()

function setValue(field: SchemaField, value: string | string[]): void {
  values.value = { ...values.value, [field.name]: value }
}

function rows(field: SchemaField): string[] {
  return values.value[field.name] as string[]
}

function setRow(field: SchemaField, row: number, text: string): void {
  setValue(field, rows(field).map((current, index) => (index === row ? text : current)))
}

function rowId(index: number, row: number): string {
  const id = `${props.idPrefix}-${index}`
  return row ? `${id}-${row}` : id
}

async function focusRow(index: number, row: number): Promise<void> {
  await nextTick()
  document.getElementById(rowId(index, row))?.focus()
}

async function addRow(field: SchemaField, index: number): Promise<void> {
  const added = rows(field).length
  setValue(field, [...rows(field), ''])
  await focusRow(index, added)
}

async function removeRow(field: SchemaField, index: number, row: number): Promise<void> {
  setValue(field, rows(field).filter((_, current) => current !== row))
  await focusRow(index, Math.max(row - 1, 0))
}

function toggleOption(field: SchemaField, option: string, event: Event): void {
  const selected = new Set(rows(field))
  if ((event.target as HTMLInputElement).checked) {
    selected.add(option)
  } else {
    selected.delete(option)
  }
  // Se conserva el orden del esquema, que puede tener significado.
  setValue(field, field.options.filter((candidate) => selected.has(candidate)))
}

function isInvalidRow(field: SchemaField, row: number): true | undefined {
  const error = props.errors.get(propertyKey(field.name))
  return error && (error.index === undefined || error.index === row) ? true : undefined
}
</script>

<template>
  <FormField
    v-for="(field, index) in fields"
    :id="rowId(index, 0)"
    :key="field.name"
    v-slot="{ describedby, invalid }"
    :label="fieldLabelWithUnit(field, isCommon)"
    :hint="isCommon ? undefined : field.description"
    :required="field.required"
    :error="errors.get(propertyKey(field.name))"
    :group="field.list"
  >
    <SchemaValueInput
      v-if="!field.list"
      :id="rowId(index, 0)"
      :field="field"
      :is-common="isCommon"
      :model-value="values[field.name] as string"
      :required="field.required"
      :aria-invalid="invalid"
      :aria-describedby="describedby"
      @update:model-value="setValue(field, $event)"
    />

    <div v-else-if="field.kind === 'choice'" class="option-grid">
      <label v-for="(option, row) in field.options" :key="option" class="checkbox-field">
        <input
          :id="rowId(index, row)"
          type="checkbox"
          :checked="rows(field).includes(option)"
          :aria-invalid="invalid"
          :aria-describedby="invalid ? describedby : undefined"
          @change="toggleOption(field, option, $event)"
        />
        <span>{{ optionLabel(option, isCommon) }}</span>
      </label>
    </div>

    <template v-else>
      <div v-for="(text, row) in rows(field)" :key="row" class="value-row">
        <SchemaValueInput
          :id="rowId(index, row)"
          :field="field"
          :is-common="isCommon"
          :model-value="text"
          :aria-label="t('resources.form.valueOf', { field: fieldLabelWithUnit(field, isCommon), position: row + 1 })"
          :aria-invalid="isInvalidRow(field, row)"
          :aria-describedby="isInvalidRow(field, row) ? describedby : undefined"
          @update:model-value="setRow(field, row, $event)"
        />
        <button
          v-if="rows(field).length > 1"
          class="button button--secondary"
          type="button"
          :aria-label="t('resources.form.removeValueOf', { field: fieldLabelWithUnit(field, isCommon), position: row + 1 })"
          @click="removeRow(field, index, row)"
        >
          {{ t('resources.form.removeValue') }}
        </button>
      </div>
      <button
        class="button button--secondary"
        type="button"
        :aria-label="t('resources.form.addValueOf', { field: fieldLabelWithUnit(field, isCommon) })"
        @click="addRow(field, index)"
      >
        {{ t('resources.form.addValue') }}
      </button>
    </template>
  </FormField>
</template>
