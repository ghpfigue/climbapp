<script setup lang="ts">
import { computed, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { components } from '@/api'
import type { FieldErrors } from '@/resources/errors'
import { shortTime, WEEKDAYS, weekdayName, type Weekday } from '@/resources/format'
import type { AvailabilityResource, AvailabilityWindow } from '@/resources/types'
import { useResourceForm } from '@/resources/useResourceForm'

import FormErrorSummary from './FormErrorSummary.vue'
import FormField from './FormField.vue'
import FormFooter from './FormFooter.vue'

const props = defineProps<{
  resource: AvailabilityResource
  entry?: AvailabilityWindow
  /** Describe un horario, para indicar con cuáles se superpone el que se quiso guardar. */
  describe: (window: AvailabilityWindow) => string
}>()
const emit = defineEmits<{ saved: [entry: AvailabilityWindow]; cancel: [] }>()

const { t, locale } = useI18n()
const id = useId()
const weekdays = ref<Weekday[]>([...(props.entry?.weekdays ?? [])])
const startsAt = ref(shortTime(props.entry?.starts_at ?? ''))
const endsAt = ref(shortTime(props.entry?.ends_at ?? ''))
const validFrom = ref(props.entry?.valid_from ?? '')
const validUntil = ref(props.entry?.valid_until ?? '')

const fields = computed(() => [
  { key: 'weekdays', id: `${id}-weekdays`, label: t('resources.availability.weekdays') },
  { key: 'starts_at', id: `${id}-starts-at`, label: t('resources.availability.startsAt') },
  { key: 'ends_at', id: `${id}-ends-at`, label: t('resources.availability.endsAt') },
  { key: 'valid_from', id: `${id}-valid-from`, label: t('resources.availability.validFrom') },
  { key: 'valid_until', id: `${id}-valid-until`, label: t('resources.availability.validUntil') },
])

const { saving, errors, failure, failureBody, submit } = useResourceForm<AvailabilityWindow>({
  fields: () => fields.value.map(({ key }) => key),
  validate: () => {
    const found: FieldErrors = new Map()
    if (!weekdays.value.length) {
      found.set('weekdays', { code: 'weekdays' })
    }
    if (!startsAt.value) {
      found.set('starts_at', { code: 'required' })
    }
    if (!endsAt.value) {
      found.set('ends_at', { code: 'required' })
    } else if (endsAt.value !== '00:00' && endsAt.value <= startsAt.value) {
      found.set('ends_at', { code: 'hoursOrder' })
    }
    if (validFrom.value && validUntil.value && validUntil.value < validFrom.value) {
      found.set('valid_until', { code: 'datesOrder' })
    }
    return found
  },
  request: (headers) => {
    const body = {
      weekdays: weekdays.value,
      starts_at: startsAt.value,
      ends_at: endsAt.value,
      valid_from: validFrom.value || null,
      valid_until: validUntil.value || null,
    }
    return props.entry
      ? apiClient.PATCH('/api/availability-windows/{id}', {
          headers,
          params: { path: { id: props.entry.id } },
          body,
        })
      : apiClient.POST('/api/availability-windows', {
          headers,
          body: { ...props.resource, ...body } as AvailabilityWindow,
        })
  },
  saved: (entry) => emit('saved', entry),
})

const conflicts = computed(() => failure.value === 'conflict'
  ? (failureBody.value as Partial<components['schemas']['AvailabilityConflict']> | undefined)?.conflicts ?? []
  : [])
</script>

<template>
  <form class="resource-form" novalidate @submit.prevent="submit">
    <FormErrorSummary :errors="errors" :fields="fields" />
    <FormField
      :id="`${id}-weekdays`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.weekdays')"
      :error="errors.get('weekdays')"
      required
      group
    >
      <div class="option-grid">
        <label v-for="(day, index) in WEEKDAYS" :key="day" class="checkbox-field">
          <input
            :id="index ? `${id}-weekdays-${index}` : `${id}-weekdays`"
            v-model="weekdays"
            type="checkbox"
            :value="day"
            :aria-invalid="invalid"
            :aria-describedby="invalid ? describedby : undefined"
          />
          <span>{{ weekdayName(day, locale) }}</span>
        </label>
      </div>
    </FormField>
    <FormField
      :id="`${id}-starts-at`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.startsAt')"
      :error="errors.get('starts_at')"
      required
    >
      <input
        :id="`${id}-starts-at`"
        v-model="startsAt"
        type="time"
        required
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormField
      :id="`${id}-ends-at`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.endsAt')"
      :hint="t('resources.availability.endsAtHint')"
      :error="errors.get('ends_at')"
      required
    >
      <input
        :id="`${id}-ends-at`"
        v-model="endsAt"
        type="time"
        required
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormField
      :id="`${id}-valid-from`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.validFrom')"
      :error="errors.get('valid_from')"
    >
      <input
        :id="`${id}-valid-from`"
        v-model="validFrom"
        type="date"
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormField
      :id="`${id}-valid-until`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.validUntil')"
      :error="errors.get('valid_until')"
    >
      <input
        :id="`${id}-valid-until`"
        v-model="validUntil"
        type="date"
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormFooter :saving="saving" :failure="failure" @cancel="emit('cancel')">
      <template #failure>
        <span v-for="conflict in conflicts" :key="conflict.id" class="form-error__detail">
          {{ describe(conflict) }}
        </span>
      </template>
    </FormFooter>
  </form>
</template>
