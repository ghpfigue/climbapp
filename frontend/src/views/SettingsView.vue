<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { components } from '@/api'
import type { Locale } from '@/i18n'
import { useLocaleStore } from '@/stores/locale'
import { useSessionStore } from '@/stores/session'

type AthletePreferences = components['schemas']['AthletePreferences']
type PatchedAthletePreferences = components['schemas']['PatchedAthletePreferences']
type PreferenceField = keyof PatchedAthletePreferences
type Preferences = Required<AthletePreferences>

const DEFAULT_PREFERENCES: Preferences = {
  language: 'es',
  time_zone: 'America/Argentina/Cordoba',
  unit_system: 'metric',
  boulder_grade_system: 'fontainebleau',
  sport_grade_system: 'french',
}

const { t } = useI18n()
const localeStore = useLocaleStore()
const session = useSessionStore()
const preferences = ref<Preferences>({ ...DEFAULT_PREFERENCES })
const loading = ref(true)
const loadError = ref(false)
const saving = ref(false)
const saved = ref(false)
const saveError = ref(false)

async function loadPreferences(): Promise<void> {
  loading.value = true
  loadError.value = false

  try {
    const { data } = await apiClient.GET('/api/profile/preferences')
    if (!data) {
      loadError.value = true
      return
    }

    preferences.value = { ...DEFAULT_PREFERENCES, ...data }
    localeStore.applyLocale(preferences.value.language)
  } catch {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

async function updatePreference(field: PreferenceField, event: Event): Promise<void> {
  const value = (event.target as HTMLInputElement | HTMLSelectElement).value
  if (saving.value || preferences.value[field] === value) {
    return
  }

  const previousPreferences = { ...preferences.value }
  preferences.value = { ...preferences.value, [field]: value }
  if (field === 'language') {
    localeStore.setLocale(value as Locale)
  }

  saving.value = true
  saved.value = false
  saveError.value = false

  try {
    const csrfToken = await session.getCsrfToken()
    const { data } = csrfToken
      ? await apiClient.PATCH('/api/profile/preferences', {
          params: { header: { 'X-CSRFToken': csrfToken } },
          body: { [field]: value } as PatchedAthletePreferences,
        })
      : { data: undefined }

    if (!data) {
      throw new Error('No se pudieron guardar las preferencias')
    }

    preferences.value = { ...DEFAULT_PREFERENCES, ...data }
    if (field === 'language') {
      localeStore.setLocale(preferences.value.language)
    }
    saved.value = true
  } catch {
    preferences.value = previousPreferences
    if (field === 'language') {
      localeStore.setLocale(previousPreferences.language)
    }
    saveError.value = true
  } finally {
    saving.value = false
  }
}

onMounted(loadPreferences)
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('settings.title') }}</h1>
    <p class="view__subtitle">{{ t('settings.subtitle') }}</p>

    <p v-if="loading" class="card" role="status">{{ t('settings.loading') }}</p>
    <div v-else-if="loadError" class="card">
      <p class="form-error" role="alert">{{ t('settings.loadError') }}</p>
      <button class="button" type="button" @click="loadPreferences">
        {{ t('settings.retry') }}
      </button>
    </div>

    <div v-else class="card">
      <div class="form-field">
        <label for="preferences-language">{{ t('settings.language') }}</label>
        <select
          id="preferences-language"
          :value="preferences.language"
          :disabled="saving"
          @change="updatePreference('language', $event)"
        >
          <option value="es">{{ t('language.es') }}</option>
          <option value="en">{{ t('language.en') }}</option>
        </select>
      </div>

      <div class="form-field">
        <label for="preferences-units">{{ t('settings.units') }}</label>
        <select
          id="preferences-units"
          :value="preferences.unit_system"
          :disabled="saving"
          @change="updatePreference('unit_system', $event)"
        >
          <option value="metric">{{ t('settings.unitMetric') }}</option>
          <option value="imperial">{{ t('settings.unitImperial') }}</option>
        </select>
      </div>

      <div class="form-field">
        <label for="preferences-timezone">{{ t('settings.timezone') }}</label>
        <input
          id="preferences-timezone"
          :value="preferences.time_zone"
          :disabled="saving"
          :aria-describedby="'preferences-timezone-hint'"
          autocomplete="off"
          @change="updatePreference('time_zone', $event)"
        />
        <p id="preferences-timezone-hint" class="form-hint">{{ t('settings.timezoneHint') }}</p>
      </div>

      <div class="form-field">
        <label for="preferences-boulder-grade">{{ t('settings.boulderGrade') }}</label>
        <select
          id="preferences-boulder-grade"
          :value="preferences.boulder_grade_system"
          :disabled="saving"
          @change="updatePreference('boulder_grade_system', $event)"
        >
          <option value="fontainebleau">{{ t('settings.grades.fontainebleau') }}</option>
          <option value="v_scale">{{ t('settings.grades.vScale') }}</option>
        </select>
      </div>

      <div class="form-field">
        <label for="preferences-sport-grade">{{ t('settings.sportGrade') }}</label>
        <select
          id="preferences-sport-grade"
          :value="preferences.sport_grade_system"
          :disabled="saving"
          @change="updatePreference('sport_grade_system', $event)"
        >
          <option value="french">{{ t('settings.grades.french') }}</option>
          <option value="uiaa">{{ t('settings.grades.uiaa') }}</option>
          <option value="yds">{{ t('settings.grades.yds') }}</option>
        </select>
      </div>

      <p v-if="saving" class="form-notice" role="status">{{ t('settings.saving') }}</p>
      <p v-else-if="saved" class="form-notice" role="status">{{ t('settings.saved') }}</p>
      <p v-if="saveError" class="form-error" role="alert">{{ t('settings.saveError') }}</p>
    </div>

    <RouterLink class="card card--link" to="/settings/privacy">
      <span class="card__title">{{ t('settings.privacyLink') }}</span>
      <span class="card__body">{{ t('settings.privacyLinkHint') }}</span>
      <span class="card__link-action">{{ t('settings.openPrivacy') }}</span>
    </RouterLink>

    <div class="card">
      <p class="card__title">{{ t('settings.installation') }}</p>
      <p class="card__body">{{ t('settings.installationHint') }}</p>
    </div>
  </section>
</template>
