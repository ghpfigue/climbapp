<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import { send } from '@/resources/requests'
import type { UnitSystem } from '@/resources/schemaForm'
import type { EquipmentItem, EquipmentType } from '@/resources/types'

import EditableList from './EditableList.vue'
import EquipmentItemForm from './EquipmentItemForm.vue'
import EquipmentItemSummary from './EquipmentItemSummary.vue'

const props = defineProps<{ locationId: number }>()

const { t } = useI18n()
const items = ref<EquipmentItem[]>([])
const types = ref<EquipmentType[]>([])
const unitSystem = ref<UnitSystem>('metric')
const loading = ref(true)
const loadError = ref(false)

async function loadUnitSystem(): Promise<void> {
  try {
    const { data } = await apiClient.GET('/api/profile/preferences')
    unitSystem.value = data?.unit_system ?? 'metric'
  } catch {
    // Cada magnitud muestra su unidad, así que el inventario se puede usar sin la preferencia.
  }
}

async function load(): Promise<void> {
  loading.value = true
  loadError.value = false

  try {
    const [itemList, typeList] = await Promise.all([
      apiClient.GET('/api/equipment-items', { params: { query: { location: props.locationId } } }),
      apiClient.GET('/api/equipment-types'),
      loadUnitSystem(),
    ])
    if (itemList.data && typeList.data) {
      items.value = itemList.data
      types.value = typeList.data
    } else {
      loadError.value = true
    }
  } catch {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

function typeOf(item: EquipmentItem): EquipmentType | undefined {
  return types.value.find((type) => type.id === item.equipment_type)
}

function nameOf(item: EquipmentItem): string {
  return item.name || typeOf(item)?.name || t('resources.equipment.unnamed')
}

async function remove(id: number): Promise<boolean> {
  return (await send((headers) =>
    apiClient.DELETE('/api/equipment-items/{id}', { headers, params: { path: { id } } }),
  )).ok
}

onMounted(load)
</script>

<template>
  <div class="card">
    <p v-if="loading" role="status">{{ t('resources.equipment.loading') }}</p>
    <template v-else-if="loadError">
      <p class="form-error" role="alert">{{ t('resources.equipment.loadError') }}</p>
      <button class="button" type="button" @click="load">{{ t('resources.retry') }}</button>
    </template>
    <EditableList
      v-else
      v-model="items"
      :title="t('resources.equipment.title')"
      :level="2"
      :add-label="t('resources.equipment.add')"
      :empty-text="t('resources.equipment.empty')"
      :name-of="nameOf"
      :remove="remove"
    >
      <template #entry="{ entry }">
        <EquipmentItemSummary
          :item="entry"
          :type="typeOf(entry)"
          :name="nameOf(entry)"
          :unit-system="unitSystem"
        />
      </template>
      <template #form="{ entry, saved, cancel }">
        <h3 class="editable-list__name">
          {{ entry ? t('resources.form.editFor', { name: nameOf(entry) }) : t('resources.equipment.add') }}
        </h3>
        <EquipmentItemForm
          :location-id="locationId"
          :types="types"
          :unit-system="unitSystem"
          :item="entry"
          @saved="saved"
          @cancel="cancel"
        />
      </template>
    </EditableList>
  </div>
</template>
