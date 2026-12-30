<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import { formatDate, formatHours, weekdayName } from '@/resources/format'
import { send } from '@/resources/requests'
import type { AvailabilityException, AvailabilityResource, AvailabilityWindow } from '@/resources/types'

import AvailabilityExceptionForm from './AvailabilityExceptionForm.vue'
import AvailabilityWindowForm from './AvailabilityWindowForm.vue'
import EditableList from './EditableList.vue'

const props = defineProps<{
  resource: AvailabilityResource
  /** Nivel de los títulos de horarios y excepciones. */
  level: 3 | 4
}>()

const { t, locale } = useI18n()
const windows = ref<AvailabilityWindow[]>([])
const exceptions = ref<AvailabilityException[]>([])
const loading = ref(true)
const loadError = ref(false)

async function load(): Promise<void> {
  loading.value = true
  loadError.value = false
  const params = { query: props.resource }

  try {
    const [windowList, exceptionList] = await Promise.all([
      apiClient.GET('/api/availability-windows', { params }),
      apiClient.GET('/api/availability-exceptions', { params }),
    ])
    if (windowList.data && exceptionList.data) {
      windows.value = windowList.data
      exceptions.value = exceptionList.data
    } else {
      loadError.value = true
    }
  } catch {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

function hoursText(window: AvailabilityWindow): string {
  const days = window.weekdays.length === 7
    ? t('resources.availability.everyDay')
    : window.weekdays.map((day) => weekdayName(day, locale.value, 'short')).join(', ')
  return `${days} · ${formatHours(window)}`
}

function validityText(window: AvailabilityWindow): string {
  const from = window.valid_from && formatDate(window.valid_from, locale.value)
  const until = window.valid_until && formatDate(window.valid_until, locale.value)
  if (from && until) {
    return t('resources.availability.between', { from, until })
  }
  if (from) {
    return t('resources.availability.from', { from })
  }
  return until ? t('resources.availability.until', { until }) : ''
}

function windowText(window: AvailabilityWindow): string {
  return [hoursText(window), validityText(window)].filter(Boolean).join(' · ')
}

function exceptionText(exception: AvailabilityException): string {
  const from = formatDate(exception.starts_on, locale.value)
  return exception.starts_on === exception.ends_on
    ? from
    : t('resources.availability.between', { from, until: formatDate(exception.ends_on, locale.value) })
}

async function removeWindow(id: number): Promise<boolean> {
  return (await send((headers) =>
    apiClient.DELETE('/api/availability-windows/{id}', { headers, params: { path: { id } } }),
  )).ok
}

async function removeException(id: number): Promise<boolean> {
  return (await send((headers) =>
    apiClient.DELETE('/api/availability-exceptions/{id}', { headers, params: { path: { id } } }),
  )).ok
}

onMounted(load)
</script>

<template>
  <p v-if="loading" role="status">{{ t('resources.availability.loading') }}</p>
  <template v-else-if="loadError">
    <p class="form-error" role="alert">{{ t('resources.availability.loadError') }}</p>
    <button class="button" type="button" @click="load">{{ t('resources.retry') }}</button>
  </template>
  <template v-else>
    <EditableList
      v-model="windows"
      :title="t('resources.availability.windows')"
      :level="level"
      :add-label="t('resources.availability.addWindow')"
      :empty-text="t('resources.availability.noWindows')"
      :name-of="windowText"
      :remove="removeWindow"
    >
      <template #entry="{ entry }">
        <p class="editable-list__name">{{ hoursText(entry) }}</p>
        <p v-if="validityText(entry)" class="card__body">{{ validityText(entry) }}</p>
      </template>
      <template #form="{ entry, saved, cancel }">
        <AvailabilityWindowForm
          :resource="resource"
          :entry="entry"
          :describe="windowText"
          @saved="saved"
          @cancel="cancel"
        />
      </template>
    </EditableList>
    <EditableList
      v-model="exceptions"
      :title="t('resources.availability.exceptions')"
      :level="level"
      :add-label="t('resources.availability.addException')"
      :empty-text="t('resources.availability.noExceptions')"
      :name-of="exceptionText"
      :remove="removeException"
    >
      <template #entry="{ entry }">
        <p class="editable-list__name">{{ exceptionText(entry) }}</p>
        <p v-if="entry.reason" class="card__body">{{ entry.reason }}</p>
      </template>
      <template #form="{ entry, saved, cancel }">
        <AvailabilityExceptionForm :resource="resource" :entry="entry" @saved="saved" @cancel="cancel" />
      </template>
    </EditableList>
  </template>
</template>
