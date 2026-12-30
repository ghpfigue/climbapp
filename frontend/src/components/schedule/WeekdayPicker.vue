<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import { WEEKDAYS, weekdayName, type Weekday } from '@/schedule/dates'

defineProps<{ label: string }>()
const model = defineModel<Weekday[]>({ required: true })

const { locale } = useI18n()
</script>

<template>
  <fieldset class="form-group">
    <legend>{{ label }}</legend>
    <div class="weekday-picker">
      <label v-for="weekday in WEEKDAYS" :key="weekday" class="weekday-picker__day">
        <input
          v-model="model"
          type="checkbox"
          :value="weekday"
          :aria-label="weekdayName(weekday, locale)"
        />
        <span aria-hidden="true">{{ weekdayName(weekday, locale, 'short') }}</span>
      </label>
    </div>
  </fieldset>
</template>
