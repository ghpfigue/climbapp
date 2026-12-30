<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import { apiClient } from '@/api'
import LocationForm from '@/components/resources/LocationForm.vue'
import type { Location } from '@/resources/types'

const { t } = useI18n()
const router = useRouter()
const locations = ref<Location[]>([])
const loading = ref(true)
const loadError = ref(false)
const adding = ref(false)
const addButton = ref<HTMLButtonElement | null>(null)

async function load(): Promise<void> {
  loading.value = true
  loadError.value = false

  try {
    const { data } = await apiClient.GET('/api/locations')
    if (data) {
      // Las archivadas solo se conservan para el historial.
      locations.value = data.filter((location) => !location.is_archived)
    } else {
      loadError.value = true
    }
  } catch {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

async function cancel(): Promise<void> {
  adding.value = false
  await nextTick()
  addButton.value?.focus()
}

function open(location: Location): void {
  void router.push({ name: 'location', params: { id: location.id } })
}

onMounted(load)
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('resources.locations.title') }}</h1>
    <p class="view__subtitle">{{ t('resources.locations.subtitle') }}</p>

    <p v-if="loading" class="card" role="status">{{ t('resources.locations.loading') }}</p>
    <div v-else-if="loadError" class="card">
      <p class="form-error" role="alert">{{ t('resources.locations.loadError') }}</p>
      <button class="button" type="button" @click="load">{{ t('resources.retry') }}</button>
    </div>

    <template v-else>
      <p v-if="!locations.length" class="card">{{ t('resources.locations.empty') }}</p>
      <ul v-else class="link-list">
        <li v-for="location in locations" :key="location.id">
          <RouterLink class="card card--link" :to="{ name: 'location', params: { id: location.id } }">
            <span class="card__title">{{ location.name }}</span>
            <span class="card__body">{{ t(`resources.locations.types.${location.type}`) }}</span>
          </RouterLink>
        </li>
      </ul>

      <section v-if="adding" class="card" aria-labelledby="new-location-title">
        <h2 id="new-location-title" class="card__title">{{ t('resources.locations.add') }}</h2>
        <LocationForm @saved="open" @cancel="cancel" />
      </section>
      <button v-else ref="addButton" class="button" type="button" @click="adding = true">
        {{ t('resources.locations.add') }}
      </button>
    </template>
  </section>
</template>
