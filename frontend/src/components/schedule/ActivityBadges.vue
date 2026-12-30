<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import type { Flexibility } from '@/schedule/types'

defineProps<{
  flexibility?: Flexibility
  locked?: boolean
  occasional?: boolean
  modified?: boolean
}>()

const { t } = useI18n()
</script>

<template>
  <span class="activity-badges">
    <span v-if="flexibility" class="activity-badge" :class="`activity-badge--${flexibility}`">
      {{ t(`schedule.flexibility.${flexibility}`) }}
    </span>
    <span v-if="locked" class="activity-badge activity-badge--locked">
      <svg viewBox="0 0 12 12" width="11" height="11" fill="currentColor" aria-hidden="true">
        <path d="M3 5V4a3 3 0 0 1 6 0v1h.5a.5.5 0 0 1 .5.5v5a.5.5 0 0 1-.5.5h-7a.5.5 0 0 1-.5-.5v-5a.5.5 0 0 1 .5-.5zm1.3 0h3.4V4a1.7 1.7 0 0 0-3.4 0z" />
      </svg>
      {{ t('schedule.locked') }}
    </span>
    <span v-if="occasional" class="activity-badge activity-badge--occasional">
      {{ t('schedule.occasional') }}
    </span>
    <span v-if="modified" class="activity-badge activity-badge--modified">
      {{ t('schedule.modified') }}
    </span>
  </span>
</template>
