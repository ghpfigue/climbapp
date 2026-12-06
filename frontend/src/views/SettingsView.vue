<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import LocaleSwitcher from '@/components/LocaleSwitcher.vue'

const { t } = useI18n()
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('settings.title') }}</h1>
    <p class="view__subtitle">{{ t('settings.subtitle') }}</p>

    <div class="card">
      <div class="card__row">
        <span class="card__label">{{ t('settings.language') }}</span>
        <LocaleSwitcher />
      </div>

      <div class="card__row">
        <span class="card__label">{{ t('settings.units') }}</span>
        <span class="card__value">{{ t('settings.unitsValue') }}</span>
      </div>

      <div class="card__row">
        <span class="card__label">{{ t('settings.timezone') }}</span>
        <span class="card__value">{{ t('settings.timezoneValue') }}</span>
      </div>
    </div>

    <div class="card">
      <p class="card__title">{{ t('settings.installation') }}</p>
      <p class="card__body">{{ t('settings.installationHint') }}</p>
    </div>
  </section>
</template>
