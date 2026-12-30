<script setup lang="ts">
import { computed, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { FieldErrors } from '@/resources/errors'
import type { AvailabilityException, AvailabilityResource } from '@/resources/types'
import { useResourceForm } from '@/resources/useResourceForm'

import FormErrorSummary from './FormErrorSummary.vue'
import FormField from './FormField.vue'
import FormFooter from './FormFooter.vue'

const props = defineProps<{ resource: AvailabilityResource; entry?: AvailabilityException }>()
const emit = defineEmits<{ saved: [entry: AvailabilityException]; cancel: [] }>()

const { t } = useI18n()
const id = useId()
const startsOn = ref(props.entry?.starts_on ?? '')
const endsOn = ref(props.entry?.ends_on ?? '')
const reason = ref(props.entry?.reason ?? '')

const fields = computed(() => [
  { key: 'starts_on', id: `${id}-starts-on`, label: t('resources.availability.startsOn') },
  { key: 'ends_on', id: `${id}-ends-on`, label: t('resources.availability.endsOn') },
  { key: 'reason', id: `${id}-reason`, label: t('resources.availability.reason') },
])

const { saving, errors, failure, submit } = useResourceForm<AvailabilityException>({
  fields: () => fields.value.map(({ key }) => key),
  validate: () => {
    const found: FieldErrors = new Map()
    if (!startsOn.value) {
      found.set('starts_on', { code: 'required' })
    }
    if (!endsOn.value) {
      found.set('ends_on', { code: 'required' })
    } else if (endsOn.value < startsOn.value) {
      found.set('ends_on', { code: 'datesOrder' })
    }
    return found
  },
  request: (headers) => {
    const body = { starts_on: startsOn.value, ends_on: endsOn.value, reason: reason.value.trim() }
    return props.entry
      ? apiClient.PATCH('/api/availability-exceptions/{id}', {
          headers,
          params: { path: { id: props.entry.id } },
          body,
        })
      : apiClient.POST('/api/availability-exceptions', {
          headers,
          body: { ...props.resource, ...body } as AvailabilityException,
        })
  },
  saved: (entry) => emit('saved', entry),
})
</script>

<template>
  <form class="resource-form" novalidate @submit.prevent="submit">
    <FormErrorSummary :errors="errors" :fields="fields" />
    <FormField
      :id="`${id}-starts-on`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.startsOn')"
      :error="errors.get('starts_on')"
      required
    >
      <input
        :id="`${id}-starts-on`"
        v-model="startsOn"
        type="date"
        required
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormField
      :id="`${id}-ends-on`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.endsOn')"
      :hint="t('resources.availability.endsOnHint')"
      :error="errors.get('ends_on')"
      required
    >
      <input
        :id="`${id}-ends-on`"
        v-model="endsOn"
        type="date"
        required
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormField
      :id="`${id}-reason`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.availability.reason')"
      :hint="t('resources.availability.reasonHint')"
      :error="errors.get('reason')"
    >
      <input
        :id="`${id}-reason`"
        v-model="reason"
        maxlength="200"
        autocomplete="off"
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormFooter :saving="saving" :failure="failure" @cancel="emit('cancel')" />
  </form>
</template>
