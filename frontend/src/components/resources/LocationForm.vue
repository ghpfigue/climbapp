<script setup lang="ts">
import { computed, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { FieldErrors } from '@/resources/errors'
import { LOCATION_TYPES, type Location, type LocationType } from '@/resources/types'
import { useResourceForm } from '@/resources/useResourceForm'

import FormErrorSummary from './FormErrorSummary.vue'
import FormField from './FormField.vue'
import FormFooter from './FormFooter.vue'

const props = defineProps<{ location?: Location }>()
const emit = defineEmits<{ saved: [location: Location]; cancel: [] }>()

const { t } = useI18n()
const id = useId()
const name = ref(props.location?.name ?? '')
const type = ref<LocationType | ''>(props.location?.type ?? '')

const fields = computed(() => [
  { key: 'name', id: `${id}-name`, label: t('resources.locations.name') },
  { key: 'type', id: `${id}-type`, label: t('resources.locations.type') },
])

const { saving, errors, failure, submit } = useResourceForm<Location>({
  fields: () => fields.value.map(({ key }) => key),
  validate: () => {
    const found: FieldErrors = new Map()
    if (!name.value.trim()) {
      found.set('name', { code: 'required' })
    }
    if (!type.value) {
      found.set('type', { code: 'required' })
    }
    return found
  },
  request: (headers) => {
    const body = { name: name.value.trim(), type: type.value as LocationType }
    return props.location
      ? apiClient.PATCH('/api/locations/{id}', {
          headers,
          params: { path: { id: props.location.id } },
          body,
        })
      : apiClient.POST('/api/locations', { headers, body: body as Location })
  },
  saved: (location) => emit('saved', location),
})
</script>

<template>
  <form class="resource-form" novalidate @submit.prevent="submit">
    <FormErrorSummary :errors="errors" :fields="fields" />
    <FormField
      :id="`${id}-name`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.locations.name')"
      :error="errors.get('name')"
      required
    >
      <input
        :id="`${id}-name`"
        v-model="name"
        maxlength="120"
        autocomplete="off"
        required
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <FormField
      :id="`${id}-type`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.locations.type')"
      :error="errors.get('type')"
      required
    >
      <select :id="`${id}-type`" v-model="type" required :aria-invalid="invalid" :aria-describedby="describedby">
        <option value="" disabled>{{ t('resources.form.choose') }}</option>
        <option v-for="option in LOCATION_TYPES" :key="option" :value="option">
          {{ t(`resources.locations.types.${option}`) }}
        </option>
      </select>
    </FormField>
    <FormFooter :saving="saving" :failure="failure" @cancel="emit('cancel')" />
  </form>
</template>
