<script setup lang="ts">
import { useI18n } from 'vue-i18n'

import { SUPPORTED_LOCALES } from '@/i18n'
import type { Locale } from '@/i18n'
import { useLocaleStore } from '@/stores/locale'

const { t } = useI18n()
const localeStore = useLocaleStore()

function onChange(event: Event): void {
  const value = (event.target as HTMLSelectElement).value
  localeStore.setLocale(value as Locale)
}
</script>

<template>
  <div class="locale-switcher">
    <label class="locale-switcher__label" for="locale-select">{{ t('language.label') }}</label>
    <select
      id="locale-select"
      class="locale-switcher__select"
      :value="localeStore.locale"
      :aria-label="t('language.label')"
      @change="onChange"
    >
      <option v-for="code in SUPPORTED_LOCALES" :key="code" :value="code">{{ t(`language.${code}`) }}</option>
    </select>
  </div>
</template>
