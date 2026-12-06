<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('sessions.title') }}</h1>
    <p class="view__subtitle">{{ t('sessions.subtitle') }}</p>

    <div class="card">
      <p class="card__body">{{ t('sessions.placeholder') }}</p>
    </div>
  </section>
</template>
