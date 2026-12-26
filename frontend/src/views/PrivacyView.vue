<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import AccountDeletion from '@/components/AccountDeletion.vue'
import ConsentSettings from '@/components/ConsentSettings.vue'
import PersonalDataExport from '@/components/PersonalDataExport.vue'

const { t } = useI18n()
</script>

<template>
  <section class="view">
    <RouterLink class="back-link" to="/settings">{{ t('privacy.back') }}</RouterLink>
    <h1 class="view__title">{{ t('privacy.title') }}</h1>
    <p class="view__subtitle">{{ t('privacy.subtitle') }}</p>

    <ConsentSettings />
    <PersonalDataExport />
    <AccountDeletion />
  </section>
</template>
