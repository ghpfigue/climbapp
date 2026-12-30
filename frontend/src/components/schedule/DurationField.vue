<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

withDefaults(defineProps<{ label: string; maxHours?: number }>(), { maxHours: 24 })
/** Duración en segundos; nula si los dos campos están vacíos. */
const model = defineModel<number | null>({ required: true })

const { t } = useI18n()
const totalMinutes = computed(() => (model.value === null ? null : Math.round(model.value / 60)))
const hours = computed(() => (totalMinutes.value === null ? '' : Math.floor(totalMinutes.value / 60)))
const minutes = computed(() => (totalMinutes.value === null ? '' : totalMinutes.value % 60))

function update(part: 'hours' | 'minutes', event: Event): void {
  const value = Number((event.target as HTMLInputElement).value)
  const total =
    part === 'hours'
      ? value * 60 + Number(minutes.value)
      : Number(hours.value) * 60 + value
  model.value = total > 0 ? Math.round(total * 60) : null
}
</script>

<template>
  <fieldset class="form-group">
    <legend>{{ label }}</legend>
    <div class="duration-field">
      <label>
        <input
          type="number"
          inputmode="numeric"
          min="0"
          :max="maxHours"
          :value="hours"
          @change="update('hours', $event)"
        />
        {{ t('schedule.hours') }}
      </label>
      <label>
        <input
          type="number"
          inputmode="numeric"
          min="0"
          :value="minutes"
          @change="update('minutes', $event)"
        />
        {{ t('schedule.minutes') }}
      </label>
    </div>
  </fieldset>
</template>
