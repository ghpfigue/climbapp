<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

const props = defineProps<{ title: string; busy?: boolean; errors?: string[] }>()
const emit = defineEmits<{ close: [] }>()

const { t } = useI18n()
const titleId = useId()
const dialog = ref<HTMLDialogElement | null>(null)

function preventWhileBusy(event: Event): void {
  if (props.busy) {
    event.preventDefault()
  }
}

onMounted(() => dialog.value?.showModal())
// Cerrarlo antes de desmontar devuelve el foco al control que lo abrió.
onBeforeUnmount(() => dialog.value?.close())
</script>

<template>
  <dialog
    ref="dialog"
    class="sheet"
    :aria-labelledby="titleId"
    @cancel="preventWhileBusy"
    @close="emit('close')"
  >
    <div class="sheet__header">
      <h2 :id="titleId" class="sheet__title">{{ title }}</h2>
      <button
        class="icon-button"
        type="button"
        :aria-label="t('schedule.close')"
        :disabled="busy"
        @click="emit('close')"
      >
        <span aria-hidden="true">✕</span>
      </button>
    </div>
    <slot />
    <div v-if="errors?.length" class="form-error" role="alert">
      <p v-for="message in errors" :key="message" class="sheet__error">{{ message }}</p>
    </div>
    <slot name="footer" />
  </dialog>
</template>
