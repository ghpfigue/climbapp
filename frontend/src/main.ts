import { createApp } from 'vue'

import { createPinia } from 'pinia'

import App from '@/App.vue'
import { i18n } from '@/i18n'
import { installAuthRouting, router } from '@/router'
import { useLocaleStore } from '@/stores/locale'

import '@/styles/main.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(i18n)
installAuthRouting(router)
app.use(router)

const localeStore = useLocaleStore(pinia)
localeStore.applyLocale(localeStore.locale)

app.mount('#app')
