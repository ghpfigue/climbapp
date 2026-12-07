<script setup lang="ts">
import AppHeader from '@/components/AppHeader.vue'
import AppNav from '@/components/AppNav.vue'
</script>

<template>
  <div class="layout">
    <AppHeader class="layout__header" />
    <AppNav class="layout__nav" />
    <main class="layout__main" id="main-content">
      <RouterView />
    </main>
  </div>
</template>
