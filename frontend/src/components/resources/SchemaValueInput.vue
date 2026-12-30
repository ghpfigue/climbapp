<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import type { SchemaField } from '@/resources/schemaForm'
import { useSchemaText } from '@/resources/useSchemaText'

const props = defineProps<{
  id: string
  field: SchemaField
  isCommon: boolean
}>()
const model = defineModel<string>({ required: true })

const { t } = useI18n()
const { optionLabel } = useSchemaText()

// Los teclados decimales de los teléfonos no incluyen el signo negativo.
const inputMode = computed(() => {
  const { kind, integer, minimum, exclusiveMinimum } = props.field
  if (kind !== 'number' || (minimum ?? exclusiveMinimum ?? -1) < 0) {
    return undefined
  }
  return integer ? 'numeric' : 'decimal'
})
</script>

<template>
  <select v-if="field.kind === 'choice' || field.kind === 'boolean'" :id="id" v-model="model">
    <option value="">{{ t('resources.form.choose') }}</option>
    <template v-if="field.kind === 'boolean'">
      <option value="true">{{ t('resources.yes') }}</option>
      <option value="false">{{ t('resources.no') }}</option>
    </template>
    <template v-else>
      <option v-for="option in field.options" :key="option" :value="option">
        {{ optionLabel(option, isCommon) }}
      </option>
    </template>
  </select>
  <input v-else :id="id" v-model="model" type="text" :inputmode="inputMode" autocomplete="off" />
</template>
