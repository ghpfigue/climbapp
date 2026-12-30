<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'

import type { FieldErrors } from '@/resources/errors'

const props = defineProps<{
  errors: FieldErrors
  /** Etiqueta e identificador del primer control de cada campo, en el orden del formulario. */
  fields: { key: string; id: string; label: string }[]
}>()

const { t } = useI18n()
const summary = ref<HTMLElement | null>(null)

const entries = computed(() => props.fields.flatMap(({ key, id, label }) => {
  const error = props.errors.get(key)
  return error
    ? [{ key, label, id: error.index ? `${id}-${error.index}` : id, message: t(`resources.errors.${error.code}`, error.params ?? {}) }]
    : []
}))

// Cada envío produce un mapa nuevo: el foco vuelve al resumen aunque los errores se repitan.
watch(() => props.errors, async () => {
  await nextTick()
  summary.value?.focus()
})

function focusControl(id: string): void {
  document.getElementById(id)?.focus()
}
</script>

<template>
  <div v-if="entries.length" ref="summary" class="form-error" role="alert" tabindex="-1">
    <p class="form-error__title">{{ t('resources.form.errorSummary') }}</p>
    <ul class="form-error__list">
      <li v-for="entry in entries" :key="entry.key">
        <a :href="`#${entry.id}`" @click.prevent="focusControl(entry.id)">{{ entry.label }}: {{ entry.message }}</a>
      </li>
    </ul>
  </div>
</template>
