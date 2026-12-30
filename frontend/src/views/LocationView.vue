<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import { apiClient } from '@/api'
import ConfirmDelete from '@/components/resources/ConfirmDelete.vue'
import EquipmentInventory from '@/components/resources/EquipmentInventory.vue'
import LocationForm from '@/components/resources/LocationForm.vue'
import ResourceAvailability from '@/components/resources/ResourceAvailability.vue'
import { send } from '@/resources/requests'
import type { Location } from '@/resources/types'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const id = computed(() => Number(route.params.id))
const location = ref<Location | null>(null)
const status = ref<'loading' | 'ready' | 'missing' | 'error'>('loading')
const editing = ref(false)
const saved = ref(false)
const editButton = ref<HTMLButtonElement | null>(null)

async function load(): Promise<void> {
  const requested = id.value
  status.value = 'loading'
  editing.value = false
  saved.value = false

  try {
    const { data, response } = await apiClient.GET('/api/locations/{id}', {
      params: { path: { id: requested } },
    })
    if (requested !== id.value) {
      return
    }
    location.value = data ?? null
    if (data) {
      status.value = data.is_archived ? 'missing' : 'ready'
    } else {
      status.value = response.status === 404 ? 'missing' : 'error'
    }
  } catch {
    status.value = 'error'
  }
}

function startEditing(): void {
  editing.value = true
  saved.value = false
}

async function stopEditing(): Promise<void> {
  editing.value = false
  await nextTick()
  editButton.value?.focus()
}

async function onSaved(updated: Location): Promise<void> {
  location.value = updated
  saved.value = true
  await stopEditing()
}

async function remove(): Promise<boolean> {
  const { ok } = await send((headers) =>
    apiClient.DELETE('/api/locations/{id}', { headers, params: { path: { id: id.value } } }),
  )
  if (ok) {
    await router.replace({ name: 'locations' })
  }
  return ok
}

// Al salir de la pantalla la ruta deja de tener identificador y no hay nada que cargar.
watch(id, (next) => {
  if (Number.isInteger(next)) {
    void load()
  }
}, { immediate: true })
</script>

<template>
  <section class="view">
    <RouterLink class="back-link" to="/locations">{{ t('resources.locations.back') }}</RouterLink>

    <template v-if="status !== 'ready' || !location">
      <h1 class="view__title">{{ t('resources.locations.detailTitle') }}</h1>
      <p v-if="status === 'loading'" class="card" role="status">{{ t('resources.locations.loadingOne') }}</p>
      <p v-else-if="status === 'missing'" class="card" role="alert">{{ t('resources.locations.missing') }}</p>
      <div v-else class="card">
        <p class="form-error" role="alert">{{ t('resources.locations.loadOneError') }}</p>
        <button class="button" type="button" @click="load">{{ t('resources.retry') }}</button>
      </div>
    </template>

    <template v-else>
      <h1 class="view__title">{{ location.name }}</h1>
      <p class="view__subtitle">{{ t(`resources.locations.types.${location.type}`) }}</p>
      <p role="status" :class="{ 'form-notice': saved }">{{ saved ? t('resources.feedback.saved') : '' }}</p>

      <div v-if="editing" class="card">
        <LocationForm :location="location" @saved="onSaved" @cancel="stopEditing" />
      </div>
      <div v-else class="form-actions">
        <button
          ref="editButton"
          class="button button--secondary"
          type="button"
          :aria-label="t('resources.form.editFor', { name: location.name })"
          @click="startEditing"
        >
          {{ t('resources.form.edit') }}
        </button>
        <ConfirmDelete
          :name="location.name"
          :warning="t('resources.locations.deleteWarning')"
          :action="remove"
        />
      </div>

      <EquipmentInventory :key="`equipment-${location.id}`" :location-id="location.id" />

      <section class="card" aria-labelledby="location-availability-title">
        <h2 id="location-availability-title" class="editable-list__title">
          {{ t('resources.availability.title') }}
        </h2>
        <ResourceAvailability
          :key="`availability-${location.id}`"
          :resource="{ location: location.id }"
          :level="3"
        />
      </section>
    </template>
  </section>
</template>
