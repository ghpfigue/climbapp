<script setup lang="ts">
import { ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { components } from '@/api'
import BaseSheet from '@/components/schedule/BaseSheet.vue'
import ConfirmDelete from '@/components/schedule/ConfirmDelete.vue'
import DurationField from '@/components/schedule/DurationField.vue'
import WeekdayPicker from '@/components/schedule/WeekdayPicker.vue'
import { WEEKDAYS, shortTime, type Weekday } from '@/schedule/dates'
import {
  CONSTRAINT_TYPES,
  type ConstraintSeverity,
  type ConstraintType,
  type ScheduleConstraint,
} from '@/schedule/types'
import { useSave } from '@/schedule/useSave'

type Parameters = ScheduleConstraint['parameters']
type AnyParameters = Partial<
  components['schemas']['MaxDurationParameters'] & components['schemas']['TimeWindowParameters']
>

const props = defineProps<{ constraint: ScheduleConstraint | null }>()
const emit = defineEmits<{ close: []; saved: [] }>()

const { t } = useI18n()
const { saving, errors, save } = useSave()
const id = useId()

const initial: AnyParameters = props.constraint?.parameters ?? {}
const type = ref<ConstraintType>(props.constraint?.type ?? 'rest_days')
const severity = ref<ConstraintSeverity>(props.constraint?.severity ?? 'hard')
const restDays = ref<Weekday[]>(type.value === 'rest_days' ? [...(initial.weekdays ?? [])] : [])
const windowDays = ref<Weekday[]>([
  ...((type.value === 'time_window' && initial.weekdays) || WEEKDAYS),
])
const startTime = ref(shortTime(initial.start_time ?? '18:00'))
const endTime = ref(shortTime(initial.end_time ?? '22:00'))
const maxDaily = ref<number | null>(initial.max_daily_s ?? null)
const maxWeekly = ref<number | null>(initial.max_weekly_s ?? null)

function parameters(): Parameters {
  switch (type.value) {
    case 'rest_days':
      return { weekdays: restDays.value }
    case 'max_duration':
      return {
        ...(maxDaily.value !== null ? { max_daily_s: maxDaily.value } : {}),
        ...(maxWeekly.value !== null ? { max_weekly_s: maxWeekly.value } : {}),
      }
    case 'time_window':
      return { weekdays: windowDays.value, start_time: startTime.value, end_time: endTime.value }
  }
}

function validate(): string[] {
  const days = { rest_days: restDays.value, time_window: windowDays.value, max_duration: null }[type.value]
  if (days?.length === 0) {
    return [t('schedule.errors.weekdays')]
  }
  if (type.value === 'max_duration' && maxDaily.value === null && maxWeekly.value === null) {
    return [t('schedule.errors.maxDuration')]
  }
  return []
}

async function submit(): Promise<void> {
  errors.value = validate()
  if (errors.value.length) {
    return
  }

  const body = { type: type.value, severity: severity.value, parameters: parameters() }
  const done = await save((headers) =>
    props.constraint
      ? apiClient.PATCH('/api/schedule/constraints/{id}', {
          headers,
          params: { path: { id: props.constraint.id } },
          body,
        })
      : apiClient.POST('/api/schedule/constraints', { headers, body: body as ScheduleConstraint }),
  )
  if (done) {
    emit('saved')
  }
}

async function remove(): Promise<void> {
  const path = { id: props.constraint!.id }
  if (
    await save((headers) =>
      apiClient.DELETE('/api/schedule/constraints/{id}', { headers, params: { path } }),
    )
  ) {
    emit('saved')
  }
}
</script>

<template>
  <BaseSheet
    :title="t(constraint ? 'schedule.constraints.edit' : 'schedule.constraints.add')"
    :busy="saving"
    :errors="errors"
    @close="emit('close')"
  >
    <form :id="`${id}-form`" class="sheet__form" @submit.prevent="submit">
      <fieldset class="form-group">
        <legend>{{ t('schedule.constraints.severity') }}</legend>
        <label v-for="option in ['hard', 'soft'] as const" :key="option" class="choice">
          <input v-model="severity" type="radio" :name="`${id}-severity`" :value="option" />
          <span>
            {{ t(`schedule.constraints.severities.${option}`) }}
            <span class="form-hint">{{ t(`schedule.constraints.severityHint.${option}`) }}</span>
          </span>
        </label>
      </fieldset>

      <div class="form-field">
        <label :for="`${id}-type`">{{ t('schedule.constraints.type') }}</label>
        <select :id="`${id}-type`" v-model="type">
          <option v-for="option in CONSTRAINT_TYPES" :key="option" :value="option">
            {{ t(`schedule.constraints.types.${option}`) }}
          </option>
        </select>
      </div>

      <WeekdayPicker
        v-if="type === 'rest_days'"
        v-model="restDays"
        :label="t('schedule.constraints.restDays')"
      />
      <template v-else-if="type === 'max_duration'">
        <DurationField v-model="maxDaily" :label="t('schedule.constraints.maxDaily')" />
        <DurationField v-model="maxWeekly" :label="t('schedule.constraints.maxWeekly')" :max-hours="168" />
      </template>
      <template v-else>
        <WeekdayPicker v-model="windowDays" :label="t('schedule.weekdays')" />
        <div class="form-row">
          <div class="form-field">
            <label :for="`${id}-from`">{{ t('schedule.constraints.windowStart') }}</label>
            <input :id="`${id}-from`" v-model="startTime" type="time" required />
          </div>
          <div class="form-field">
            <label :for="`${id}-to`">{{ t('schedule.constraints.windowEnd') }}</label>
            <input :id="`${id}-to`" v-model="endTime" type="time" required />
          </div>
        </div>
        <p class="form-hint">{{ t('schedule.constraints.windowHint') }}</p>
      </template>
    </form>

    <template #footer>
      <button class="button" type="submit" :form="`${id}-form`" :disabled="saving">
        {{ t(saving ? 'schedule.saving' : 'schedule.save') }}
      </button>
      <ConfirmDelete
        v-if="constraint"
        :label="t('schedule.constraints.delete')"
        :warning="t('schedule.constraints.deleteWarning')"
        :disabled="saving"
        @confirm="remove"
      />
    </template>
  </BaseSheet>
</template>
