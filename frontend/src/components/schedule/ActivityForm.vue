<script setup lang="ts">
import { computed, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import BaseSheet from '@/components/schedule/BaseSheet.vue'
import ConfirmDelete from '@/components/schedule/ConfirmDelete.vue'
import DurationField from '@/components/schedule/DurationField.vue'
import LocationField from '@/components/schedule/LocationField.vue'
import WeekdayPicker from '@/components/schedule/WeekdayPicker.vue'
import { isoWeekday, shortTime, type LocalDate, type Weekday } from '@/schedule/dates'
import {
  ACTIVITY_TYPES,
  type ActivityType,
  type AffectedDates,
  type EditableActivity,
  type Flexibility,
  type Location,
  type OccasionalActivity,
  type RecurringActivity,
} from '@/schedule/types'
import { useSave } from '@/schedule/useSave'

const props = defineProps<{
  /** Actividad a editar; nula para crear una. */
  activity: EditableActivity | null
  defaultDate: LocalDate
  locations: Location[]
  timeZone: string
}>()
const emit = defineEmits<{ close: []; saved: [dates: AffectedDates | null] }>()

const { t } = useI18n()
const { saving, errors, save } = useSave()
const id = useId()

const current = props.activity?.value
const recurring = props.activity?.kind === 'recurring' ? props.activity.value : undefined
const occasional = props.activity?.kind === 'occasional' ? props.activity.value : undefined

const kind = ref<EditableActivity['kind']>(props.activity?.kind ?? 'recurring')
const type = ref<ActivityType>(current?.type ?? 'climbing')
const weekdays = ref<Weekday[]>(recurring ? [...recurring.weekdays] : [isoWeekday(props.defaultDate)])
const startsOn = ref(recurring?.starts_on ?? props.defaultDate)
const endsOn = ref(recurring?.ends_on ?? '')
const date = ref(occasional?.date ?? props.defaultDate)
const startTime = ref(shortTime(current?.start_time ?? '18:00'))
const duration = ref<number | null>(current?.duration_s ?? 3600)
const location = ref<number | null>(current?.location ?? null)
const flexibility = ref<Flexibility>(current?.flexibility ?? 'flexible')
const locked = ref(current?.is_locked ?? false)

const title = computed(() => t(current ? 'schedule.editActivity' : 'schedule.addActivity'))
const otherTimeZone =
  current?.time_zone && current.time_zone !== props.timeZone ? current.time_zone : null

function sendRecurring(headers: Record<string, string>, common: Partial<RecurringActivity>) {
  const body = {
    ...common,
    weekdays: weekdays.value,
    starts_on: startsOn.value,
    ends_on: endsOn.value || null,
  }
  return recurring
    ? apiClient.PATCH('/api/schedule/recurring-activities/{id}', {
        headers,
        params: { path: { id: recurring.id } },
        body,
      })
    : apiClient.POST('/api/schedule/recurring-activities', {
        headers,
        body: body as RecurringActivity,
      })
}

function sendOccasional(headers: Record<string, string>, common: Partial<OccasionalActivity>) {
  const body = { ...common, date: date.value }
  return occasional
    ? apiClient.PATCH('/api/schedule/occasional-activities/{id}', {
        headers,
        params: { path: { id: occasional.id } },
        body,
      })
    : apiClient.POST('/api/schedule/occasional-activities', {
        headers,
        body: body as OccasionalActivity,
      })
}

async function submit(): Promise<void> {
  const isRecurring = kind.value === 'recurring'
  errors.value = [
    ...(isRecurring && weekdays.value.length === 0 ? [t('schedule.errors.weekdays')] : []),
    ...(duration.value === null ? [t('schedule.errors.duration')] : []),
  ]
  if (duration.value === null || errors.value.length) {
    return
  }

  const common = {
    type: type.value,
    start_time: startTime.value,
    duration_s: duration.value,
    flexibility: flexibility.value,
    is_locked: locked.value,
    // El servidor rechaza una ubicación archivada, aunque sea la que ya tenía.
    ...(location.value !== (current?.location ?? null) ? { location: location.value } : {}),
  }
  const done = await save((headers) =>
    isRecurring ? sendRecurring(headers, common) : sendOccasional(headers, common),
  )
  if (done) {
    emit(
      'saved',
      isRecurring
        ? { from: startsOn.value, to: endsOn.value || null }
        : { from: date.value, to: date.value },
    )
  }
}

async function remove(): Promise<void> {
  const path = { id: current!.id }
  const done = await save((headers) =>
    recurring
      ? apiClient.DELETE('/api/schedule/recurring-activities/{id}', { headers, params: { path } })
      : apiClient.DELETE('/api/schedule/occasional-activities/{id}', { headers, params: { path } }),
  )
  if (done) {
    emit('saved', null)
  }
}
</script>

<template>
  <BaseSheet :title="title" :busy="saving" :errors="errors" @close="emit('close')">
    <form :id="`${id}-form`" class="sheet__form" @submit.prevent="submit">
      <p v-if="recurring" class="form-hint">{{ t('schedule.everyWeekHint') }}</p>
      <p v-if="otherTimeZone" class="form-hint">
        {{ t('schedule.otherTimeZone', { zone: otherTimeZone }) }}
      </p>

      <fieldset v-if="!current" class="form-group">
        <legend>{{ t('schedule.repetition') }}</legend>
        <label class="choice">
          <input v-model="kind" type="radio" :name="`${id}-kind`" value="recurring" />
          {{ t('schedule.repeats') }}
        </label>
        <label class="choice">
          <input v-model="kind" type="radio" :name="`${id}-kind`" value="occasional" />
          {{ t('schedule.once') }}
        </label>
      </fieldset>

      <div class="form-field">
        <label :for="`${id}-type`">{{ t('schedule.activity') }}</label>
        <select :id="`${id}-type`" v-model="type">
          <option v-for="option in ACTIVITY_TYPES" :key="option" :value="option">
            {{ t(`schedule.types.${option}`) }}
          </option>
        </select>
      </div>

      <WeekdayPicker v-if="kind === 'recurring'" v-model="weekdays" :label="t('schedule.weekdays')" />
      <div v-else class="form-field">
        <label :for="`${id}-date`">{{ t('schedule.date') }}</label>
        <input :id="`${id}-date`" v-model="date" type="date" required />
      </div>

      <div class="form-field">
        <label :for="`${id}-time`">{{ t('schedule.startTime') }}</label>
        <input :id="`${id}-time`" v-model="startTime" type="time" required />
      </div>
      <DurationField v-model="duration" :label="t('schedule.duration')" />
      <LocationField
        v-model="location"
        :label="t('schedule.location')"
        :empty-label="t('schedule.noLocation')"
        :locations="locations"
      />

      <fieldset class="form-group">
        <legend>{{ t('schedule.planning') }}</legend>
        <label v-for="option in ['fixed', 'flexible'] as const" :key="option" class="choice">
          <input v-model="flexibility" type="radio" :name="`${id}-flexibility`" :value="option" />
          <span>
            {{ t(`schedule.flexibility.${option}`) }}
            <span class="form-hint">{{ t(`schedule.flexibilityHint.${option}`) }}</span>
          </span>
        </label>
        <label class="choice">
          <input v-model="locked" type="checkbox" />
          <span>
            {{ t('schedule.locked') }}
            <span class="form-hint">{{ t('schedule.lockedHint') }}</span>
          </span>
        </label>
      </fieldset>

      <div v-if="kind === 'recurring'" class="form-row">
        <div class="form-field">
          <label :for="`${id}-starts`">{{ t('schedule.startsOn') }}</label>
          <input :id="`${id}-starts`" v-model="startsOn" type="date" required />
        </div>
        <div class="form-field">
          <label :for="`${id}-ends`">{{ t('schedule.endsOnOptional') }}</label>
          <input :id="`${id}-ends`" v-model="endsOn" type="date" :min="startsOn" />
        </div>
      </div>
    </form>

    <template #footer>
      <button class="button" type="submit" :form="`${id}-form`" :disabled="saving">
        {{ t(saving ? 'schedule.saving' : 'schedule.save') }}
      </button>
      <ConfirmDelete
        v-if="current"
        :label="t('schedule.deleteActivity')"
        :warning="t(recurring ? 'schedule.deleteRecurringWarning' : 'schedule.deleteOccasionalWarning')"
        :disabled="saving"
        @confirm="remove"
      />
    </template>
  </BaseSheet>
</template>
