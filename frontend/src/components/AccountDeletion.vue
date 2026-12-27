<script setup lang="ts">
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import { apiClient } from '@/api'
import { useSessionStore } from '@/stores/session'

type DeletionError = 'password' | 'unavailable'

const { t } = useI18n()
const router = useRouter()
const session = useSessionStore()
const showConfirmation = ref(false)
const confirmed = ref(false)
const password = ref('')
const submitting = ref(false)
const error = ref<DeletionError | null>(null)

function openConfirmation(): void {
  showConfirmation.value = true
  error.value = null
}

function cancel(): void {
  showConfirmation.value = false
  confirmed.value = false
  password.value = ''
  error.value = null
}

async function deleteAccount(): Promise<void> {
  if (submitting.value || !confirmed.value || !password.value) {
    return
  }

  submitting.value = true
  error.value = null

  try {
    const csrfToken = await session.getCsrfToken()
    if (!csrfToken) {
      error.value = 'unavailable'
      return
    }

    const { response } = await apiClient.POST('/api/auth/delete-account', {
      params: { header: { 'X-CSRFToken': csrfToken } },
      body: { password: password.value },
    })

    if (response.status === 204) {
      session.expire()
      await router.replace({ name: 'login', query: { reason: 'deleted' } })
      return
    }

    error.value = response.status === 400 ? 'password' : 'unavailable'
  } catch {
    error.value = 'unavailable'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <section class="card danger-zone" aria-labelledby="delete-account-title">
    <h2 id="delete-account-title" class="card__title">{{ t('privacy.delete.title') }}</h2>
    <p class="card__body">{{ t('privacy.delete.description') }}</p>

    <button
      v-if="!showConfirmation"
      class="button button--danger"
      type="button"
      @click="openConfirmation"
    >
      {{ t('privacy.delete.action') }}
    </button>

    <form v-else class="delete-account-form" @submit.prevent="deleteAccount">
      <h3 class="delete-account-form__title">{{ t('privacy.delete.confirmationTitle') }}</h3>
      <p class="delete-account-form__warning">{{ t('privacy.delete.warning') }}</p>

      <p
        v-if="error"
        id="delete-account-error"
        class="form-error"
        role="alert"
      >
        {{ t(`privacy.delete.errors.${error}`) }}
      </p>

      <label class="checkbox-field" for="delete-account-confirmation">
        <input
          id="delete-account-confirmation"
          v-model="confirmed"
          type="checkbox"
          required
          :disabled="submitting"
        />
        <span>{{ t('privacy.delete.confirm') }}</span>
      </label>

      <div class="form-field">
        <label for="delete-account-password">{{ t('privacy.delete.password') }}</label>
        <input
          id="delete-account-password"
          v-model="password"
          type="password"
          autocomplete="current-password"
          required
          :disabled="submitting"
          :aria-describedby="error ? 'delete-account-error' : undefined"
        />
      </div>

      <div class="form-actions">
        <button
          class="button button--danger"
          type="submit"
          :disabled="submitting || !confirmed || !password"
        >
          {{ submitting ? t('privacy.delete.submitting') : t('privacy.delete.submit') }}
        </button>
        <button class="button button--secondary" type="button" :disabled="submitting" @click="cancel">
          {{ t('privacy.delete.cancel') }}
        </button>
      </div>
    </form>
  </section>
</template>
