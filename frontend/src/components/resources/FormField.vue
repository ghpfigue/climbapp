<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import type { FieldError } from '@/resources/errors'

const props = defineProps<{
  /** Identificador del primer control; los demás de un grupo agregan `-1`, `-2`… */
  id: string
  label: string
  hint?: string
  required?: boolean
  error?: FieldError
  /** El campo reúne varios controles y se presenta como un grupo. */
  group?: boolean
}>()

const { t } = useI18n()

const describedby = computed(() => [
  props.hint && `${props.id}-hint`,
  props.error && `${props.id}-error`,
].filter(Boolean).join(' ') || undefined)
</script>

<template>
  <component
    :is="group ? 'fieldset' : 'div'"
    class="form-field"
    :class="{ 'form-field--group': group, 'form-field--invalid': error }"
    :aria-describedby="group ? describedby : undefined"
  >
    <component :is="group ? 'legend' : 'label'" :for="group ? undefined : id">
      {{ label }}
      <span v-if="!required" class="form-field__optional">{{ t('resources.form.optional') }}</span>
    </component>
    <p v-if="hint" :id="`${id}-hint`" class="form-hint">{{ hint }}</p>
    <slot :describedby="describedby" :invalid="error ? true : undefined" />
    <p v-if="error" :id="`${id}-error`" class="form-field__error">
      {{ t(`resources.errors.${error.code}`, error.params ?? {}) }}
    </p>
  </component>
</template>
