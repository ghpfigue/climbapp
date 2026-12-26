<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { components } from '@/api'
import { useSessionStore } from '@/stores/session'

type PersonalExport = components['schemas']['PersonalExport']
type ExportFeedback = 'ready' | 'failed' | 'unavailable'

const POLL_INTERVAL_MS = 1000

const { t } = useI18n()
const session = useSessionStore()
const job = ref<PersonalExport | null>(null)
const working = ref(false)
const feedback = ref<ExportFeedback | null>(null)
let pollTimer: number | undefined
let disposed = false

function stopPolling(): void {
  if (pollTimer !== undefined) {
    window.clearTimeout(pollTimer)
    pollTimer = undefined
  }
}

async function pollExport(exportId: string): Promise<void> {
  pollTimer = undefined
  if (disposed) {
    return
  }

  try {
    const { data } = await apiClient.GET('/api/privacy/exports/{export_id}', {
      params: { path: { export_id: exportId } },
    })
    if (disposed) {
      return
    }
    if (!data) {
      working.value = false
      feedback.value = 'unavailable'
      return
    }

    job.value = data
    if (data.status === 'pending') {
      pollTimer = window.setTimeout(() => void pollExport(exportId), POLL_INTERVAL_MS)
      return
    }

    working.value = false
    feedback.value = data.status === 'ready' ? 'ready' : 'failed'
  } catch {
    if (!disposed) {
      working.value = false
      feedback.value = 'unavailable'
    }
  }
}

async function requestExport(): Promise<void> {
  if (working.value) {
    return
  }

  stopPolling()
  working.value = true
  feedback.value = null
  job.value = null

  try {
    const csrfToken = await session.getCsrfToken()
    if (!csrfToken) {
      working.value = false
      feedback.value = 'unavailable'
      return
    }

    const { data } = await apiClient.POST('/api/privacy/exports', {
      params: { header: { 'X-CSRFToken': csrfToken } },
    })
    if (disposed) {
      return
    }
    if (!data) {
      working.value = false
      feedback.value = 'unavailable'
      return
    }

    job.value = data
    if (data.status === 'pending') {
      pollTimer = window.setTimeout(() => void pollExport(data.id), POLL_INTERVAL_MS)
    } else {
      working.value = false
      feedback.value = data.status === 'ready' ? 'ready' : 'failed'
    }
  } catch {
    if (!disposed) {
      working.value = false
      feedback.value = 'unavailable'
    }
  }
}

onBeforeUnmount(() => {
  disposed = true
  stopPolling()
})
</script>

<template>
  <section class="card" aria-labelledby="export-title">
    <h2 id="export-title" class="card__title">{{ t('privacy.export.title') }}</h2>
    <p class="card__body">{{ t('privacy.export.description') }}</p>

    <button class="button" type="button" :disabled="working" @click="requestExport">
      {{ working ? t('privacy.export.requesting') : t('privacy.export.action') }}
    </button>

    <div v-if="job" class="export-status" role="status">
      <strong>{{ t(`privacy.export.status.${job.status}`) }}</strong>
      <p v-if="job.status === 'pending'">{{ t('privacy.export.preparing') }}</p>
    </div>

    <p v-if="feedback === 'ready'" class="form-notice">{{ t('privacy.export.ready') }}</p>
    <p v-else-if="feedback === 'failed'" class="form-error" role="alert">
      {{ t('privacy.export.failed') }}
    </p>
    <p v-else-if="feedback === 'unavailable'" class="form-error" role="alert">
      {{ t('privacy.export.unavailable') }}
    </p>

    <a
      v-if="job?.status === 'ready' && job.download_url"
      class="button"
      :href="job.download_url"
      download="climbapp-personal-data.json"
    >
      {{ t('privacy.export.download') }}
    </a>
  </section>
</template>
