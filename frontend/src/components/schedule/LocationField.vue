<script setup lang="ts">
import { computed, useId } from 'vue'

import type { Location } from '@/schedule/types'

const props = defineProps<{ label: string; emptyLabel: string; locations: Location[] }>()
const model = defineModel<number | null>({ required: true })

const id = useId()
const initial = model.value
// La ubicación actual puede estar archivada: se conserva, pero no se ofrece para otras actividades.
const options = computed(() =>
  props.locations.filter((location) => !location.is_archived || location.id === initial),
)
</script>

<template>
  <div v-if="options.length" class="form-field">
    <label :for="id">{{ label }}</label>
    <select :id="id" v-model="model">
      <option :value="null">{{ emptyLabel }}</option>
      <option v-for="location in options" :key="location.id" :value="location.id">
        {{ location.name }}
      </option>
    </select>
  </div>
</template>
