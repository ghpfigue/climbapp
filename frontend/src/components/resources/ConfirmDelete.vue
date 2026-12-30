<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { useI18n } from 'vue-i18n'

const props = defineProps<{
  /** Nombre de lo que se elimina, para distinguir los botones de una lista. */
  name: string
  warning?: string
  /** Elimina el recurso e informa si lo logró. */
  action: () => Promise<boolean>
}>()

const { t } = useI18n()
const confirming = ref(false)
const deleting = ref(false)
const failed = ref(false)
const trigger = ref<HTMLButtonElement | null>(null)
const confirmation = ref<HTMLButtonElement | null>(null)

async function open(): Promise<void> {
  confirming.value = true
  failed.value = false
  await nextTick()
  confirmation.value?.focus()
}

async function cancel(): Promise<void> {
  confirming.value = false
  await nextTick()
  trigger.value?.focus()
}

async function confirm(): Promise<void> {
  if (deleting.value) {
    return
  }
  deleting.value = true
  failed.value = false
  failed.value = !(await props.action())
  deleting.value = false
}
</script>

<template>
  <button
    v-if="!confirming"
    ref="trigger"
    class="button button--secondary"
    type="button"
    :aria-label="t('resources.delete.actionFor', { name })"
    @click="open"
  >
    {{ t('resources.delete.action') }}
  </button>
  <div v-else class="confirm-delete" role="group" :aria-label="t('resources.delete.question', { name })">
    <p>{{ t('resources.delete.question', { name }) }} {{ warning }}</p>
    <p v-if="failed" class="form-error" role="alert">{{ t('resources.delete.error') }}</p>
    <div class="form-actions">
      <button
        ref="confirmation"
        class="button button--danger"
        type="button"
        :aria-disabled="deleting"
        @click="confirm"
      >
        {{ deleting ? t('resources.delete.deleting') : t('resources.delete.confirm') }}
      </button>
      <button class="button button--secondary" type="button" :disabled="deleting" @click="cancel">
        {{ t('resources.form.cancel') }}
      </button>
    </div>
  </div>
</template>
