<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRegisterSW } from 'virtual:pwa-register/vue'

const { t } = useI18n()
const { needRefresh, updateServiceWorker } = useRegisterSW({ immediate: true })
const isOnline = ref(navigator.onLine)

function syncOnlineStatus() {
  isOnline.value = navigator.onLine
}

async function refreshApp() {
  await updateServiceWorker()
}

window.addEventListener('online', syncOnlineStatus)
window.addEventListener('offline', syncOnlineStatus)

onBeforeUnmount(() => {
  window.removeEventListener('online', syncOnlineStatus)
  window.removeEventListener('offline', syncOnlineStatus)
})
</script>

<template>
  <div class="pwa-status">
    <div v-if="!isOnline" class="pwa-status__notice" role="status">
      {{ t('pwa.offline') }}
    </div>

    <div
      v-if="needRefresh"
      class="pwa-status__notice pwa-status__notice--update"
      role="status"
    >
      <span>{{ t('pwa.updateAvailable') }}</span>
      <button class="pwa-status__button" type="button" @click="refreshApp">
        {{ t('pwa.update') }}
      </button>
    </div>
  </div>
</template>
