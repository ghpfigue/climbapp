<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<template>
  <section class="view">
    <h1 class="view__title">{{ t('common.notFound') }}</h1>
    <p class="view__subtitle">{{ t('common.notFoundHint') }}</p>

    <RouterLink class="button" to="/">{{ t('common.backHome') }}</RouterLink>
  </section>
</template>
