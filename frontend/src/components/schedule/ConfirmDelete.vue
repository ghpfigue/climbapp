<script setup lang="ts">
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'

defineProps<{ label: string; warning: string; disabled?: boolean }>()
const emit = defineEmits<{ confirm: [] }>()

const { t } = useI18n()
const confirming = ref(false)
</script>

<template>
  <div class="confirm-delete">
    <button
      v-if="!confirming"
      class="button button--secondary"
      type="button"
      :disabled="disabled"
      @click="confirming = true"
    >
      {{ label }}
    </button>
    <template v-else>
      <p class="confirm-delete__warning" role="alert">{{ warning }}</p>
      <div class="form-actions">
        <button class="button button--danger" type="button" :disabled="disabled" @click="emit('confirm')">
          {{ t('schedule.confirmDelete') }}
        </button>
        <button
          class="button button--secondary"
          type="button"
          :disabled="disabled"
          @click="confirming = false"
        >
          {{ t('schedule.keep') }}
        </button>
      </div>
    </template>
  </div>
</template>
