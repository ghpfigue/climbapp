<script setup lang="ts">
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import LocaleSwitcher from '@/components/LocaleSwitcher.vue'
import { useSessionStore } from '@/stores/session'
import type { LoginError } from '@/stores/session'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const session = useSessionStore()

const username = ref('')
const password = ref('')
const submitting = ref(false)
const error = ref<LoginError | null>(null)

function destination(): string {
  const redirect = route.query.redirect
  if (
    typeof redirect !== 'string' ||
    !redirect.startsWith('/') ||
    redirect.startsWith('//') ||
    redirect.includes('\\') ||
    router.resolve(redirect).name === 'login'
  ) {
    return '/'
  }
  return redirect
}

async function submit(): Promise<void> {
  if (submitting.value) {
    return
  }

  submitting.value = true
  error.value = null

  const result = await session.login(username.value, password.value)
  submitting.value = false

  if (result.ok) {
    await router.replace(destination())
    return
  }

  error.value = result.error
}
</script>

<template>
  <main id="main-content" class="login">
    <div class="login__language">
      <LocaleSwitcher />
    </div>

    <section class="card login__card" aria-labelledby="login-title">
      <div class="login__brand">
        <img src="/icons/pwa-192x192.png" alt="" width="48" height="48" />
        <span>{{ t('app.name') }}</span>
      </div>

      <div>
        <h1 id="login-title" class="view__title">{{ t('login.title') }}</h1>
        <p class="view__subtitle">{{ t('login.subtitle') }}</p>
      </div>

      <p v-if="route.query.reason === 'expired'" class="form-notice" role="status">
        {{ t('login.sessionExpired') }}
      </p>
      <p v-else-if="route.query.reason === 'deleted'" class="form-notice" role="status">
        {{ t('login.accountDeleted') }}
      </p>

      <form class="login__form" @submit.prevent="submit">
        <p v-if="error" id="login-error" class="form-error" role="alert">
          {{ t(`login.errors.${error}`) }}
        </p>

        <div class="form-field">
          <label for="login-username">{{ t('login.username') }}</label>
          <input
            id="login-username"
            v-model="username"
            name="username"
            type="text"
            autocomplete="username"
            required
            :aria-describedby="error ? 'login-error' : undefined"
          />
        </div>

        <div class="form-field">
          <label for="login-password">{{ t('login.password') }}</label>
          <input
            id="login-password"
            v-model="password"
            name="password"
            type="password"
            autocomplete="current-password"
            required
            :aria-describedby="error ? 'login-error' : undefined"
          />
        </div>

        <button class="button login__submit" type="submit" :disabled="submitting">
          {{ submitting ? t('login.submitting') : t('login.submit') }}
        </button>
      </form>
    </section>
  </main>
</template>
