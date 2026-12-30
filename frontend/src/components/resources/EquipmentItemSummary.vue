<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { schemaFields, type UnitSystem } from '@/resources/schemaForm'
import type { EquipmentItem, EquipmentType } from '@/resources/types'
import { useSchemaText } from '@/resources/useSchemaText'

import ResourceAvailability from './ResourceAvailability.vue'

const props = defineProps<{
  item: EquipmentItem
  type?: EquipmentType
  name: string
  unitSystem: UnitSystem
}>()

const { t } = useI18n()
const { fieldLabel, valueText } = useSchemaText()
/** La disponibilidad de cada pieza se consulta recién al abrirla por primera vez. */
const opened = ref(false)

const isCommon = computed(() => props.type?.owner === null)

// Se usa el esquema con el que se registró la pieza, que puede ser anterior al vigente.
const properties = computed(() => {
  const values = new Map(Object.entries(props.item.properties ?? {}))
  return schemaFields(props.item.properties_schema, props.unitSystem).flatMap((field) => {
    const value = values.get(field.name)
    return value === undefined || (Array.isArray(value) && !value.length)
      ? []
      : [{ name: field.name, label: fieldLabel(field, isCommon.value), text: valueText(field, value, isCommon.value) }]
  })
})

function onToggle(event: Event): void {
  opened.value ||= (event.target as HTMLDetailsElement).open
}
</script>

<template>
  <h3 class="editable-list__name">{{ name }}</h3>
  <p v-if="type && type.name !== name" class="card__body">{{ type.name }}</p>
  <dl v-if="properties.length" class="property-list">
    <div v-for="property in properties" :key="property.name" class="card__row">
      <dt class="card__label">{{ property.label }}</dt>
      <dd class="card__value">{{ property.text }}</dd>
    </div>
  </dl>
  <details class="item-availability" @toggle="onToggle">
    <summary>
      {{ t('resources.availability.title') }}<span class="visually-hidden">: {{ name }}</span>
    </summary>
    <div v-if="opened" class="item-availability__content">
      <ResourceAvailability :resource="{ equipment_item: item.id }" :level="4" />
    </div>
  </details>
</template>
