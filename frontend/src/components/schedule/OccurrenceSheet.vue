<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import ActivityBadges from '@/components/schedule/ActivityBadges.vue'
import BaseSheet from '@/components/schedule/BaseSheet.vue'
import { formatDay, formatDuration } from '@/schedule/dates'
import type { Occurrence } from '@/schedule/types'
import { occurrenceDate, occurrenceHours } from '@/schedule/week'

const props = defineProps<{ occurrence: Occurrence; locationName?: string; modified: boolean }>()
const emit = defineEmits<{ close: []; edit: []; modify: [] }>()

const { t, locale } = useI18n()
const hours = computed(() => occurrenceHours(props.occurrence))
const recurring = computed(() => props.occurrence.occurrence.recurring_activity !== null)
</script>

<template>
  <BaseSheet :title="t(`schedule.types.${occurrence.type}`)" @close="emit('close')">
    <p class="sheet__text">
      {{ formatDay(occurrenceDate(occurrence), locale) }} · {{ hours.start }}–{{ hours.end }} ·
      {{ formatDuration(occurrence.duration_s) }}
      <template v-if="locationName"> · {{ locationName }}</template>
    </p>
    <ActivityBadges
      :flexibility="occurrence.flexibility"
      :locked="occurrence.is_locked"
      :occasional="!recurring"
      :modified="modified"
    />
    <div class="sheet__options">
      <button v-if="recurring" class="button" type="button" @click="emit('modify')">
        {{ t('schedule.modifyOccurrence') }}
      </button>
      <button
        class="button"
        :class="{ 'button--secondary': recurring }"
        type="button"
        @click="emit('edit')"
      >
        {{ t(recurring ? 'schedule.editEveryWeek' : 'schedule.editActivity') }}
      </button>
    </div>
  </BaseSheet>
</template>
