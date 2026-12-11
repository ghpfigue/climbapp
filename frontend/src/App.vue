<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { watchEffect } from 'vue'

import PwaStatus from '@/components/PwaStatus.vue'

const { t } = useI18n()
const route = useRoute()

watchEffect(() => {
  const titleKey = route.meta.titleKey
  const pageTitle = typeof titleKey === 'string' ? t(titleKey) : ''
  document.title = pageTitle ? `${pageTitle} · ${t('app.name')}` : t('app.name')
})
</script>

<template>
  <a class="skip-link" href="#main-content">{{ t('common.skipToContent') }}</a>
  <RouterView />
  <PwaStatus />
</template>
