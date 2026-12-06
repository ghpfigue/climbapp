<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('climbing.title') }}</h1>
    <p class="view__subtitle">{{ t('climbing.subtitle') }}</p>

    <div class="card">
      <p class="card__body">{{ t('climbing.placeholder') }}</p>
    </div>
  </section>
</template>
