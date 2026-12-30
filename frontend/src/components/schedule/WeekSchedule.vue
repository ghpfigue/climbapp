<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import ActivityBadges from '@/components/schedule/ActivityBadges.vue'
import ActivityForm from '@/components/schedule/ActivityForm.vue'
import ModificationForm from '@/components/schedule/ModificationForm.vue'
import OccurrenceSheet from '@/components/schedule/OccurrenceSheet.vue'
import {
  addDays,
  formatDay,
  formatDuration,
  formatRange,
  shortTime,
  startOfWeek,
  todayIn,
  type LocalDate,
} from '@/schedule/dates'
import type {
  AffectedDates,
  EditableActivity,
  Location,
  OccasionalActivity,
  Occurrence,
  RecurringActivity,
  TemporaryModification,
} from '@/schedule/types'
import { useSave } from '@/schedule/useSave'
import {
  groupByDay,
  isModified,
  occurrenceDate,
  occurrenceHours,
  occurrenceKey,
  touchesWeek,
} from '@/schedule/week'

interface WeekData {
  start: LocalDate
  occurrences: Occurrence[]
  recurring: RecurringActivity[]
  occasional: OccasionalActivity[]
  modifications: TemporaryModification[]
}

type Sheet =
  | { name: 'occurrence'; occurrence: Occurrence }
  | { name: 'activity'; activity: EditableActivity | null }
  | { name: 'modification'; activityId: number | null; startsOn: LocalDate; endsOn: LocalDate }

const { t, locale } = useI18n()
const { saving: undoing, errors: undoErrors, save } = useSave()

const settings = ref<{ timeZone: string; locations: Location[] } | null>(null)
const today = ref<LocalDate>('')
const weekStart = ref<LocalDate>('')
const week = ref<WeekData | null>(null)
const loadError = ref(false)
const updated = ref(false)
const sheet = ref<Sheet | null>(null)
let lastRequest = 0

const weekEnd = computed(() => addDays(weekStart.value, 6))
// Hasta que llega la semana pedida no se muestran los datos de la anterior.
const visibleWeek = computed(() => (week.value?.start === weekStart.value ? week.value : null))
const days = computed(() =>
  visibleWeek.value ? groupByDay(visibleWeek.value.occurrences, visibleWeek.value.start) : [],
)
const modifications = computed(() =>
  (visibleWeek.value?.modifications ?? []).filter(({ starts_on, ends_on }) =>
    touchesWeek({ from: starts_on, to: ends_on }, weekStart.value),
  ),
)
const defaultDate = computed(() =>
  touchesWeek({ from: today.value, to: today.value }, weekStart.value) ? today.value : weekStart.value,
)

async function loadSettings(): Promise<void> {
  const [preferences, locations] = await Promise.all([
    apiClient.GET('/api/profile/preferences'),
    apiClient.GET('/api/locations'),
  ])
  if (!preferences.data?.time_zone || !locations.data) {
    throw new Error('No se pudieron cargar los datos de la agenda')
  }

  settings.value = { timeZone: preferences.data.time_zone, locations: locations.data }
  today.value = todayIn(preferences.data.time_zone)
  weekStart.value = startOfWeek(today.value)
}

async function load(): Promise<void> {
  const request = ++lastRequest
  loadError.value = false

  try {
    if (!settings.value) {
      await loadSettings()
    }

    const start = weekStart.value
    const [occurrences, recurring, occasional, changes] = await Promise.all([
      apiClient.GET('/api/schedule/occurrences', {
        params: { query: { starts_on: start, ends_on: addDays(start, 6) } },
      }),
      apiClient.GET('/api/schedule/recurring-activities'),
      apiClient.GET('/api/schedule/occasional-activities'),
      apiClient.GET('/api/schedule/temporary-modifications'),
    ])
    if (request !== lastRequest) {
      return
    }
    if (!occurrences.data || !recurring.data || !occasional.data || !changes.data) {
      throw new Error('No se pudo cargar la semana')
    }

    week.value = {
      start,
      occurrences: occurrences.data,
      recurring: recurring.data,
      occasional: occasional.data,
      modifications: changes.data,
    }
  } catch {
    if (request === lastRequest) {
      loadError.value = true
    }
  }
}

function goToWeek(date: LocalDate): void {
  updated.value = false
  undoErrors.value = []
  weekStart.value = startOfWeek(date)
  void load()
}

function locationName(id: string | number | null | undefined): string | undefined {
  // El esquema declara como texto la ubicación de las ocurrencias, pero llega como número.
  return settings.value?.locations.find((location) => String(location.id) === String(id))?.name
}

function openSheet(next: Sheet): void {
  updated.value = false
  sheet.value = next
}

function editOccurrence({ occurrence }: Occurrence): void {
  const recurring = week.value?.recurring.find(({ id }) => id === occurrence.recurring_activity)
  const occasional = week.value?.occasional.find(({ id }) => id === occurrence.occasional_activity)
  if (recurring) {
    openSheet({ name: 'activity', activity: { kind: 'recurring', value: recurring } })
  } else if (occasional) {
    openSheet({ name: 'activity', activity: { kind: 'occasional', value: occasional } })
  }
}

function modifyOccurrence({ occurrence }: Occurrence): void {
  openSheet({
    name: 'modification',
    activityId: occurrence.recurring_activity,
    startsOn: occurrence.date,
    endsOn: occurrence.date,
  })
}

/** Vuelve a cargar la agenda y, si el cambio cae en otra semana, la muestra. */
async function onSaved(dates: AffectedDates | null): Promise<void> {
  sheet.value = null
  if (dates && !touchesWeek(dates, weekStart.value)) {
    weekStart.value = startOfWeek(dates.from)
  }
  await load()
  updated.value = !loadError.value
}

async function undo(modification: TemporaryModification): Promise<void> {
  updated.value = false
  const done = await save((headers) =>
    apiClient.DELETE('/api/schedule/temporary-modifications/{id}', {
      headers,
      params: { path: { id: modification.id } },
    }),
  )
  if (done) {
    await onSaved(null)
  }
}

function modificationTitle({ action, recurring_activity: id }: TemporaryModification): string {
  const activity = week.value?.recurring.find((item) => item.id === id)
  const name = activity ? t(`schedule.types.${activity.type}`) : t('schedule.allRecurring')
  return t(`schedule.modificationTitle.${action}`, { activity: name })
}

function modificationDetails(modification: TemporaryModification): string {
  return [
    formatRange(modification.starts_on, modification.ends_on, locale.value),
    modification.start_time ? shortTime(modification.start_time) : '',
    modification.duration_s ? formatDuration(modification.duration_s) : '',
    locationName(modification.location) ?? '',
  ]
    .filter(Boolean)
    .join(' · ')
}

onMounted(load)
</script>

<template>
  <div class="schedule-section">
    <template v-if="settings">
      <div class="week-nav">
        <button
          class="icon-button"
          type="button"
          :aria-label="t('schedule.previousWeek')"
          @click="goToWeek(addDays(weekStart, -7))"
        >
          <span aria-hidden="true">‹</span>
        </button>
        <h2 class="week-nav__title" aria-live="polite">
          {{ formatRange(weekStart, weekEnd, locale) }}
        </h2>
        <button
          class="icon-button"
          type="button"
          :aria-label="t('schedule.nextWeek')"
          @click="goToWeek(addDays(weekStart, 7))"
        >
          <span aria-hidden="true">›</span>
        </button>
      </div>
      <button
        v-if="weekStart !== startOfWeek(today)"
        class="button button--secondary"
        type="button"
        @click="goToWeek(today)"
      >
        {{ t('schedule.currentWeek') }}
      </button>
    </template>

    <div v-if="loadError" class="card">
      <p class="form-error" role="alert">{{ t('schedule.loadError') }}</p>
      <button class="button" type="button" @click="load">{{ t('schedule.retry') }}</button>
    </div>
    <p v-else-if="!visibleWeek" class="card" role="status">{{ t('schedule.loading') }}</p>

    <template v-else>
      <div class="form-actions">
        <button class="button" type="button" @click="openSheet({ name: 'activity', activity: null })">
          {{ t('schedule.addActivity') }}
        </button>
        <button
          v-if="visibleWeek.recurring.length"
          class="button button--secondary"
          type="button"
          @click="
            openSheet({ name: 'modification', activityId: null, startsOn: defaultDate, endsOn: weekEnd })
          "
        >
          {{ t('schedule.temporaryChange') }}
        </button>
      </div>
      <p v-if="updated" class="form-notice" role="status">{{ t('schedule.updated') }}</p>

      <section v-if="modifications.length" class="card" aria-labelledby="week-changes">
        <h3 id="week-changes" class="card__title">{{ t('schedule.weekChanges') }}</h3>
        <p v-for="message in undoErrors" :key="message" class="form-error" role="alert">{{ message }}</p>
        <ul class="schedule-list">
          <li
            v-for="modification in modifications"
            :key="modification.id"
            class="modification"
            :data-modification="modification.id"
          >
            <span>
              <strong>{{ modificationTitle(modification) }}</strong>
              <span class="modification__details">{{ modificationDetails(modification) }}</span>
            </span>
            <button
              class="button button--secondary"
              type="button"
              :disabled="undoing"
              :aria-label="t('schedule.undoFor', { change: modificationTitle(modification) })"
              @click="undo(modification)"
            >
              {{ t('schedule.undo') }}
            </button>
          </li>
        </ul>
      </section>

      <ol class="week">
        <li v-for="day in days" :key="day.date" class="week__day" :data-date="day.date">
          <h3 class="week__date" :class="{ 'week__date--today': day.date === today }">
            {{ formatDay(day.date, locale) }}
            <span v-if="day.date === today" class="status-badge status-badge--granted">
              {{ t('schedule.today') }}
            </span>
          </h3>
          <p v-if="!day.occurrences.length" class="schedule-empty">{{ t('schedule.emptyDay') }}</p>
          <ul v-else class="schedule-list">
            <li v-for="occurrence in day.occurrences" :key="occurrenceKey(occurrence)">
              <button
                class="activity"
                :class="[
                  `activity--${occurrence.flexibility}`,
                  {
                    'activity--locked': occurrence.is_locked,
                    'activity--occasional': occurrence.occurrence.occasional_activity !== null,
                  },
                ]"
                type="button"
                @click="openSheet({ name: 'occurrence', occurrence })"
              >
                <span class="activity__time">
                  {{ occurrenceHours(occurrence).start }}–{{ occurrenceHours(occurrence).end }}
                  <template v-if="occurrenceHours(occurrence).endsLater">
                    {{ t('schedule.nextDay') }}
                  </template>
                </span>
                <span class="activity__name">
                  {{ t(`schedule.types.${occurrence.type}`) }}
                  <span v-if="locationName(occurrence.location)" class="activity__location">
                    · {{ locationName(occurrence.location) }}
                  </span>
                </span>
                <ActivityBadges
                  :flexibility="occurrence.flexibility"
                  :locked="occurrence.is_locked"
                  :occasional="occurrence.occurrence.occasional_activity !== null"
                  :modified="isModified(occurrence, visibleWeek.modifications)"
                />
                <span v-if="occurrenceDate(occurrence) < day.date" class="activity__note">
                  {{ t('schedule.startedOn', { day: formatDay(occurrenceDate(occurrence), locale) }) }}
                </span>
                <span v-if="occurrence.overlaps.length" class="activity__note activity__note--warning">
                  {{ t('schedule.overlaps') }}
                </span>
                <span v-if="occurrence.start_time_issue" class="activity__note activity__note--warning">
                  {{ t('schedule.clockChange') }}
                </span>
              </button>
            </li>
          </ul>
        </li>
      </ol>
    </template>

    <template v-if="settings && sheet">
      <OccurrenceSheet
        v-if="sheet.name === 'occurrence'"
        :occurrence="sheet.occurrence"
        :location-name="locationName(sheet.occurrence.location)"
        :modified="isModified(sheet.occurrence, week?.modifications ?? [])"
        @close="sheet = null"
        @edit="editOccurrence(sheet.occurrence)"
        @modify="modifyOccurrence(sheet.occurrence)"
      />
      <ActivityForm
        v-else-if="sheet.name === 'activity'"
        :activity="sheet.activity"
        :default-date="defaultDate"
        :locations="settings.locations"
        :time-zone="settings.timeZone"
        @close="sheet = null"
        @saved="onSaved"
      />
      <ModificationForm
        v-else
        :activity-id="sheet.activityId"
        :starts-on="sheet.startsOn"
        :ends-on="sheet.endsOn"
        :activities="week?.recurring ?? []"
        :locations="settings.locations"
        :time-zone="settings.timeZone"
        @close="sheet = null"
        @saved="onSaved"
      />
    </template>
  </div>
</template>
