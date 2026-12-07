<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import LocaleSwitcher from '@/components/LocaleSwitcher.vue'

const { t } = useI18n()
</script>

<template>
  <header class="app-header">
    <RouterLink class="app-header__brand" to="/">
      <img class="app-header__logo" src="/icons/pwa-192x192.png" alt="" width="36" height="36" />
      <span class="app-header__text">
        <span class="app-header__name">{{ t('app.name') }}</span>
        <span class="app-header__tagline">{{ t('app.tagline') }}</span>
      </span>
    </RouterLink>

    <LocaleSwitcher />
  </header>
</template>
