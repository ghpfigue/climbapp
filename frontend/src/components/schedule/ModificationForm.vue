<script setup lang="ts">
import { computed, ref, useId, watch } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import BaseSheet from '@/components/schedule/BaseSheet.vue'
import DurationField from '@/components/schedule/DurationField.vue'
import LocationField from '@/components/schedule/LocationField.vue'
import { formatWeekdays, shortTime, type LocalDate } from '@/schedule/dates'
import type {
  AffectedDates,
  Location,
  RecurringActivity,
  TemporaryModification,
} from '@/schedule/types'
import { useSave } from '@/schedule/useSave'

const props = defineProps<{
  /** Actividad elegida al abrir; nula para todas las que se repiten. */
  activityId: number | null
  startsOn: LocalDate
  endsOn: LocalDate
  activities: RecurringActivity[]
  locations: Location[]
  timeZone: string
}>()
const emit = defineEmits<{ close: []; saved: [dates: AffectedDates] }>()

const { t, locale } = useI18n()
const { saving, errors, save } = useSave()
const id = useId()

const activityId = ref(props.activityId)
const action = ref<TemporaryModification['action']>('cancel')
const startsOn = ref(props.startsOn)
const endsOn = ref(props.endsOn)
const startTime = ref('')
const duration = ref<number | null>(null)
const location = ref<number | null>(null)

const activity = computed(() => props.activities.find(({ id }) => id === activityId.value))
const otherTimeZone = computed(() => {
  const zone = activity.value?.time_zone
  return zone && zone !== props.timeZone ? zone : null
})

// Solo se pueden cancelar todas a la vez: cambiarlas necesita una actividad.
watch(activityId, (next) => {
  if (next === null) {
    action.value = 'cancel'
  }
})
watch(startsOn, (next) => {
  if (endsOn.value < next) {
    endsOn.value = next
  }
})

function activityLabel({ type, weekdays, start_time }: RecurringActivity): string {
  return `${t(`schedule.types.${type}`)} · ${formatWeekdays(weekdays, locale.value)} · ${shortTime(start_time)}`
}

async function submit(): Promise<void> {
  const changes =
    action.value === 'change'
      ? {
          start_time: startTime.value || null,
          duration_s: duration.value,
          location: location.value,
        }
      : {}
  const body = {
    recurring_activity: activityId.value,
    action: action.value,
    starts_on: startsOn.value,
    ends_on: endsOn.value,
    ...changes,
  } as TemporaryModification

  const done = await save((headers) =>
    apiClient.POST('/api/schedule/temporary-modifications', { headers, body }),
  )
  if (done) {
    emit('saved', { from: startsOn.value, to: endsOn.value })
  }
}
</script>

<template>
  <BaseSheet
    :title="t('schedule.temporaryChange')"
    :busy="saving"
    :errors="errors"
    @close="emit('close')"
  >
    <form :id="`${id}-form`" class="sheet__form" @submit.prevent="submit">
      <p class="form-hint">{{ t('schedule.temporaryChangeHint') }}</p>

      <div class="form-field">
        <label :for="`${id}-activity`">{{ t('schedule.activity') }}</label>
        <select :id="`${id}-activity`" v-model="activityId">
          <option :value="null">{{ t('schedule.allRecurring') }}</option>
          <option v-for="option in activities" :key="option.id" :value="option.id">
            {{ activityLabel(option) }}
          </option>
        </select>
      </div>

      <fieldset class="form-group">
        <legend>{{ t('schedule.action') }}</legend>
        <label class="choice">
          <input v-model="action" type="radio" :name="`${id}-action`" value="cancel" />
          {{ t('schedule.actions.cancel') }}
        </label>
        <label class="choice">
          <input
            v-model="action"
            type="radio"
            :name="`${id}-action`"
            value="change"
            :disabled="activityId === null"
          />
          {{ t('schedule.actions.change') }}
        </label>
      </fieldset>

      <div class="form-row">
        <div class="form-field">
          <label :for="`${id}-starts`">{{ t('schedule.startsOn') }}</label>
          <input :id="`${id}-starts`" v-model="startsOn" type="date" required />
        </div>
        <div class="form-field">
          <label :for="`${id}-ends`">{{ t('schedule.endsOn') }}</label>
          <input :id="`${id}-ends`" v-model="endsOn" type="date" required :min="startsOn" />
        </div>
      </div>

      <template v-if="action === 'change'">
        <p class="form-hint">{{ t('schedule.keepUsualHint') }}</p>
        <p v-if="otherTimeZone" class="form-hint">
          {{ t('schedule.otherTimeZone', { zone: otherTimeZone }) }}
        </p>
        <div class="form-field">
          <label :for="`${id}-time`">{{ t('schedule.newStartTime') }}</label>
          <input :id="`${id}-time`" v-model="startTime" type="time" />
        </div>
        <DurationField v-model="duration" :label="t('schedule.newDuration')" />
        <LocationField
          v-model="location"
          :label="t('schedule.newLocation')"
          :empty-label="t('schedule.usualLocation')"
          :locations="locations"
        />
      </template>
    </form>

    <template #footer>
      <button class="button" type="submit" :form="`${id}-form`" :disabled="saving">
        {{ t(saving ? 'schedule.saving' : 'schedule.save') }}
      </button>
    </template>
  </BaseSheet>
</template>
