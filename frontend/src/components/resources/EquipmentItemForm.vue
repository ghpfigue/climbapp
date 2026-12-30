<script setup lang="ts">
import { computed, ref, shallowRef, useId } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { FieldErrors } from '@/resources/errors'
import { openSchemaForm, readSchemaForm, schemaFields, type UnitSystem } from '@/resources/schemaForm'
import type { EquipmentItem, EquipmentType } from '@/resources/types'
import { propertyKey, useResourceForm } from '@/resources/useResourceForm'
import { useSchemaText } from '@/resources/useSchemaText'

import FormErrorSummary from './FormErrorSummary.vue'
import FormField from './FormField.vue'
import FormFooter from './FormFooter.vue'
import SchemaFields from './SchemaFields.vue'

const props = defineProps<{
  locationId: number
  types: EquipmentType[]
  unitSystem: UnitSystem
  item?: EquipmentItem
}>()
const emit = defineEmits<{ saved: [item: EquipmentItem]; cancel: [] }>()

const { t, locale } = useI18n()
const { fieldLabelWithUnit } = useSchemaText()
const id = useId()
// Los números se escriben con el formato que tenía el idioma al abrir el formulario.
const numberLocale = locale.value

const typeId = ref<number | ''>(props.item?.equipment_type ?? '')
const name = ref(props.item?.name ?? '')

const type = computed(() => props.types.find((candidate) => candidate.id === typeId.value))
const isCommon = computed(() => type.value?.owner === null)
// La API valida contra el esquema vigente del tipo, también al modificar una pieza anterior.
const properties = computed(() => schemaFields(type.value?.properties_schema, props.unitSystem))

const form = shallowRef(openSchemaForm(properties.value, props.item?.properties ?? {}, numberLocale))
const values = ref(form.value.values)

function changeType(event: Event): void {
  typeId.value = Number((event.target as HTMLSelectElement).value)
  form.value = openSchemaForm(properties.value, {}, numberLocale)
  values.value = form.value.values
  errors.value = new Map()
  failure.value = null
}

const fields = computed(() => [
  { key: 'equipment_type', id: `${id}-type`, label: t('resources.equipment.type') },
  { key: 'name', id: `${id}-name`, label: t('resources.equipment.name') },
  ...properties.value.map((field, index) => ({
    key: propertyKey(field.name),
    id: `${id}-property-${index}`,
    label: fieldLabelWithUnit(field, isCommon.value),
  })),
])

function readProperties() {
  return readSchemaForm(properties.value, values.value, form.value.stored, numberLocale)
}

const { saving, errors, failure, submit } = useResourceForm<EquipmentItem>({
  fields: () => fields.value.map(({ key }) => key),
  validate: () => {
    if (!type.value) {
      return new Map([['equipment_type', { code: 'required' }]])
    }
    const found: FieldErrors = new Map()
    for (const [property, error] of readProperties().errors) {
      found.set(propertyKey(property), error)
    }
    return found
  },
  request: (headers) => {
    const body = { name: name.value.trim(), properties: readProperties().properties }
    return props.item
      ? apiClient.PATCH('/api/equipment-items/{id}', {
          headers,
          params: { path: { id: props.item.id } },
          body,
        })
      : apiClient.POST('/api/equipment-items', {
          headers,
          body: { ...body, location: props.locationId, equipment_type: type.value?.id } as EquipmentItem,
        })
  },
  saved: (item) => emit('saved', item),
})
</script>

<template>
  <form class="resource-form" novalidate @submit.prevent="submit">
    <FormErrorSummary :errors="errors" :fields="fields" />
    <FormField
      v-if="!item"
      :id="`${id}-type`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.equipment.type')"
      :hint="type?.description"
      :error="errors.get('equipment_type')"
      required
    >
      <select
        :id="`${id}-type`"
        :value="typeId"
        required
        :aria-invalid="invalid"
        :aria-describedby="describedby"
        @change="changeType"
      >
        <option value="" disabled>{{ t('resources.form.choose') }}</option>
        <option v-for="option in types" :key="option.id" :value="option.id">{{ option.name }}</option>
      </select>
    </FormField>
    <FormField
      :id="`${id}-name`"
      v-slot="{ describedby, invalid }"
      :label="t('resources.equipment.name')"
      :hint="t('resources.equipment.nameHint')"
      :error="errors.get('name')"
    >
      <input
        :id="`${id}-name`"
        v-model="name"
        maxlength="120"
        autocomplete="off"
        :aria-invalid="invalid"
        :aria-describedby="describedby"
      />
    </FormField>
    <SchemaFields
      :key="typeId"
      v-model="values"
      :id-prefix="`${id}-property`"
      :fields="properties"
      :errors="errors"
      :is-common="isCommon"
    />
    <FormFooter :saving="saving" :failure="failure" @cancel="emit('cancel')" />
  </form>
</template>
