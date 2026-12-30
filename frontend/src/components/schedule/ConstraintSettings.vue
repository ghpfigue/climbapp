<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import ConstraintForm from '@/components/schedule/ConstraintForm.vue'
import { WEEKDAYS, formatDuration, formatWeekdays, shortTime } from '@/schedule/dates'
import type { ScheduleConstraint } from '@/schedule/types'

const { t, locale } = useI18n()
const constraints = ref<ScheduleConstraint[]>([])
const loading = ref(true)
const loadError = ref(false)
const saved = ref(false)
/** Restricción en edición; nula al crear, indefinida con el formulario cerrado. */
const editing = ref<ScheduleConstraint | null>()

const groups = computed(() =>
  (['hard', 'soft'] as const).map((severity) => ({
    severity,
    constraints: constraints.value.filter((constraint) => constraint.severity === severity),
  })),
)

async function load(): Promise<void> {
  loadError.value = false
  try {
    const { data } = await apiClient.GET('/api/schedule/constraints')
    if (data) {
      constraints.value = data
    } else {
      loadError.value = true
    }
  } catch {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

function open(constraint: ScheduleConstraint | null): void {
  saved.value = false
  editing.value = constraint
}

async function onSaved(): Promise<void> {
  editing.value = undefined
  await load()
  saved.value = !loadError.value
}

function describe({ parameters }: ScheduleConstraint): string {
  if ('start_time' in parameters) {
    const { weekdays = [...WEEKDAYS], start_time, end_time } = parameters
    const days =
      weekdays.length === WEEKDAYS.length
        ? t('schedule.constraints.everyDay')
        : formatWeekdays(weekdays, locale.value)
    return `${days} · ${shortTime(start_time)}–${shortTime(end_time)}`
  }
  if ('weekdays' in parameters) {
    return formatWeekdays(parameters.weekdays, locale.value)
  }
  const { max_daily_s: daily, max_weekly_s: weekly } = parameters as {
    max_daily_s?: number
    max_weekly_s?: number
  }
  return [
    daily ? t('schedule.constraints.perDay', { duration: formatDuration(daily) }) : '',
    weekly ? t('schedule.constraints.perWeek', { duration: formatDuration(weekly) }) : '',
  ]
    .filter(Boolean)
    .join(' · ')
}

onMounted(load)
</script>

<template>
  <div class="schedule-section">
    <p v-if="loading" class="card" role="status">{{ t('schedule.constraints.loading') }}</p>
    <div v-else-if="loadError" class="card">
      <p class="form-error" role="alert">{{ t('schedule.constraints.loadError') }}</p>
      <button class="button" type="button" @click="load">{{ t('schedule.retry') }}</button>
    </div>

    <template v-else>
      <button class="button" type="button" @click="open(null)">
        {{ t('schedule.constraints.add') }}
      </button>
      <p v-if="saved" class="form-notice" role="status">{{ t('schedule.constraints.saved') }}</p>

      <section
        v-for="group in groups"
        :key="group.severity"
        class="card"
        :data-severity="group.severity"
        :aria-labelledby="`constraints-${group.severity}`"
      >
        <h2 :id="`constraints-${group.severity}`" class="card__title">
          {{ t(`schedule.constraints.groups.${group.severity}`) }}
        </h2>
        <p class="card__body">{{ t(`schedule.constraints.severityHint.${group.severity}`) }}</p>
        <ul v-if="group.constraints.length" class="schedule-list">
          <li v-for="constraint in group.constraints" :key="constraint.id">
            <button
              class="constraint"
              :class="`constraint--${constraint.severity}`"
              type="button"
              @click="open(constraint)"
            >
              <span class="constraint__title">
                {{ t(`schedule.constraints.types.${constraint.type}`) }}
                <span class="severity-badge" :class="`severity-badge--${constraint.severity}`">
                  {{ t(`schedule.constraints.severities.${constraint.severity}`) }}
                </span>
              </span>
              <span>{{ describe(constraint) }}</span>
            </button>
          </li>
        </ul>
        <p v-else class="schedule-empty">{{ t(`schedule.constraints.empty.${group.severity}`) }}</p>
      </section>
    </template>

    <ConstraintForm
      v-if="editing !== undefined"
      :constraint="editing"
      @close="editing = undefined"
      @saved="onSaved"
    />
  </div>
</template>
