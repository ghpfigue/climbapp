<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { apiClient } from '@/api'
import type { components } from '@/api'
import { useSessionStore } from '@/stores/session'

type ConsentState = components['schemas']['ConsentState']
type ConsentType = components['schemas']['TypeEnum']
type ConsentAction = 'grant' | 'revoke'
type ActionFeedback = 'granted' | 'revoked' | 'versionChanged' | 'error'

const { t } = useI18n()
const session = useSessionStore()
const consents = ref<ConsentState[]>([])
const loading = ref(true)
const loadError = ref(false)
const busyType = ref<ConsentType | null>(null)
const busyAction = ref<ConsentAction | null>(null)
const feedback = ref<ActionFeedback | null>(null)

async function loadConsents(): Promise<void> {
  loading.value = true
  loadError.value = false

  try {
    const { data } = await apiClient.GET('/api/consents')
    if (data) {
      consents.value = data
    } else {
      loadError.value = true
    }
  } catch {
    loadError.value = true
  } finally {
    loading.value = false
  }
}

function replaceConsent(next: ConsentState): void {
  const index = consents.value.findIndex((consent) => consent.type === next.type)
  if (index >= 0) {
    consents.value[index] = next
  } else {
    consents.value.push(next)
  }
}

async function grantConsent(consent: ConsentState): Promise<void> {
  if (busyType.value) {
    return
  }

  busyType.value = consent.type
  busyAction.value = 'grant'
  feedback.value = null

  try {
    const csrfToken = await session.getCsrfToken()
    if (!csrfToken) {
      feedback.value = 'error'
      return
    }

    const { data, response } = await apiClient.POST('/api/consents/grant', {
      params: { header: { 'X-CSRFToken': csrfToken } },
      body: { type: consent.type, version: consent.current_version },
    })

    if (data) {
      replaceConsent(data)
      feedback.value = 'granted'
    } else if (response.status === 409) {
      await loadConsents()
      feedback.value = 'versionChanged'
    } else {
      feedback.value = 'error'
    }
  } catch {
    feedback.value = 'error'
  } finally {
    busyType.value = null
    busyAction.value = null
  }
}

async function revokeConsent(consent: ConsentState): Promise<void> {
  if (busyType.value) {
    return
  }

  busyType.value = consent.type
  busyAction.value = 'revoke'
  feedback.value = null

  try {
    const csrfToken = await session.getCsrfToken()
    if (!csrfToken) {
      feedback.value = 'error'
      return
    }

    const { data } = await apiClient.POST('/api/consents/revoke', {
      params: { header: { 'X-CSRFToken': csrfToken } },
      body: { type: consent.type },
    })

    if (data) {
      replaceConsent(data)
      feedback.value = 'revoked'
    } else {
      feedback.value = 'error'
    }
  } catch {
    feedback.value = 'error'
  } finally {
    busyType.value = null
    busyAction.value = null
  }
}

onMounted(loadConsents)
</script>

<template>
  <section class="card" aria-labelledby="consents-title">
    <h2 id="consents-title" class="card__title">{{ t('privacy.consents.title') }}</h2>
    <p class="card__body">{{ t('privacy.consents.subtitle') }}</p>

    <p v-if="loading" role="status">{{ t('privacy.consents.loading') }}</p>
    <template v-else-if="loadError">
      <p class="form-error" role="alert">{{ t('privacy.consents.loadError') }}</p>
      <button class="button" type="button" @click="loadConsents">
        {{ t('privacy.consents.retry') }}
      </button>
    </template>

    <div v-else class="consent-list">
      <p
        v-if="feedback"
        :class="feedback === 'error' ? 'form-error' : 'form-notice'"
        :role="feedback === 'error' ? 'alert' : 'status'"
      >
        {{ t(`privacy.consents.feedback.${feedback}`) }}
      </p>

      <article
        v-for="consent in consents"
        :key="consent.type"
        class="consent-card"
        :data-consent-type="consent.type"
      >
        <div class="consent-card__header">
          <h3 class="consent-card__title">
            {{ t(`privacy.consents.purposes.${consent.type}.label`) }}
          </h3>
          <span class="status-badge" :class="`status-badge--${consent.status}`">
            {{ t(`privacy.consents.statuses.${consent.status}`) }}
          </span>
        </div>

        <p class="consent-card__description">
          {{ t(`privacy.consents.purposes.${consent.type}.description`) }}
        </p>
        <p class="consent-card__text">{{ consent.text }}</p>
        <p class="consent-card__meta">
          {{ t('privacy.consents.version', { version: consent.current_version }) }}
          <template v-if="consent.granted_version !== null">
            · {{ t('privacy.consents.grantedVersion', { version: consent.granted_version }) }}
          </template>
        </p>

        <div v-if="consent.status !== 'granted'" class="consent-card__limitations">
          <strong>{{ t('privacy.consents.limitationsTitle') }}</strong>
          <p>{{ t(`privacy.consents.limitations.${consent.type}`) }}</p>
        </div>

        <div class="form-actions">
          <button
            v-if="consent.status !== 'granted'"
            class="button"
            type="button"
            :disabled="busyType !== null"
            :aria-label="t('privacy.consents.grantFor', { purpose: t(`privacy.consents.purposes.${consent.type}.label`) })"
            @click="grantConsent(consent)"
          >
            {{
              busyType === consent.type && busyAction === 'grant'
                ? t('privacy.consents.granting')
                : consent.status === 'outdated'
                  ? t('privacy.consents.grantAgain')
                  : t('privacy.consents.grant')
            }}
          </button>
          <button
            v-else
            class="button button--secondary"
            type="button"
            :disabled="busyType !== null"
            :aria-label="t('privacy.consents.revokeFor', { purpose: t(`privacy.consents.purposes.${consent.type}.label`) })"
            @click="revokeConsent(consent)"
          >
            {{
              busyType === consent.type && busyAction === 'revoke'
                ? t('privacy.consents.revoking')
                : t('privacy.consents.revoke')
            }}
          </button>
        </div>
      </article>
    </div>
  </section>
</template>
