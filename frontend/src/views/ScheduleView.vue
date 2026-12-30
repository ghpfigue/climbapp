<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import ConstraintSettings from '@/components/schedule/ConstraintSettings.vue'
import WeekSchedule from '@/components/schedule/WeekSchedule.vue'

const { t } = useI18n()
const route = useRoute()

const section = computed(() => (route.query.section === 'constraints' ? 'constraints' : 'week'))
const sections = [
  { name: 'week', to: { name: 'schedule' } },
  { name: 'constraints', to: { name: 'schedule', query: { section: 'constraints' } } },
] as const
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('schedule.title') }}</h1>
    <p class="view__subtitle">{{ t('schedule.subtitle') }}</p>

    <nav class="schedule-tabs" :aria-label="t('schedule.sectionsLabel')">
      <RouterLink
        v-for="item in sections"
        :key="item.name"
        :to="item.to"
        class="schedule-tabs__link"
        :class="{ 'is-selected': section === item.name }"
        :aria-current="section === item.name ? 'page' : undefined"
      >
        {{ t(`schedule.sections.${item.name}`) }}
      </RouterLink>
    </nav>

    <ConstraintSettings v-if="section === 'constraints'" />
    <WeekSchedule v-else />
  </section>
</template>
