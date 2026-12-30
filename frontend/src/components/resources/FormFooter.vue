<script setup lang="ts">
import { useI18n } from 'vue-i18n'

defineProps<{ saving: boolean; failure: string | null }>()
defineEmits<{ cancel: [] }>()

const { t } = useI18n()
</script>

<template>
  <p v-if="failure" class="form-error" role="alert">
    {{ t(`resources.form.failures.${failure}`) }}
    <slot name="failure" />
  </p>
  <div class="form-actions">
    <button class="button" type="submit" :disabled="saving">
      {{ saving ? t('resources.form.saving') : t('resources.form.save') }}
    </button>
    <button class="button button--secondary" type="button" :disabled="saving" @click="$emit('cancel')">
      {{ t('resources.form.cancel') }}
    </button>
  </div>
</template>
