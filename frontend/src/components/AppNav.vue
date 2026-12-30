<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const items = [
  { to: '/', labelKey: 'nav.home', icon: 'M4 11 12 4l8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z' },
  { to: '/schedule', labelKey: 'nav.schedule', icon: 'M5 6h14a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1zM4 11h16M8 3v5M16 3v5' },
  { to: '/sessions', labelKey: 'nav.sessions', icon: 'M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01' },
  { to: '/climbing', labelKey: 'nav.climbing', icon: 'M3 20l7-12 4 7 2-3 5 8z' },
  {
    to: '/locations',
    labelKey: 'nav.locations',
    icon: 'M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11zM14.5 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0',
  },
  {
    to: '/settings',
    labelKey: 'nav.settings',
    icon: 'M4 7h8M16 7h4M4 12h3M11 12h9M4 17h9M17 17h3M14 7a2 2 0 1 1-4 0 2 2 0 0 1 4 0M9 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0M15 17a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
  },
]
</script>

<template>
  <nav class="app-nav" :aria-label="t('nav.label')">
    <ul class="app-nav__list">
      <li v-for="item in items" :key="item.to" class="app-nav__item">
        <RouterLink class="app-nav__link" :to="item.to" exact-active-class="is-active">
          <svg
            class="app-nav__icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="1.8"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path :d="item.icon" />
          </svg>
          <span class="app-nav__label">{{ t(item.labelKey) }}</span>
        </RouterLink>
      </li>
    </ul>
  </nav>
</template>
