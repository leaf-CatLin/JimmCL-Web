<script setup lang="ts">
import Panel from './components/Panel.vue'
import HomePage from './pages/HomePage.vue'
import { useRoute, useRouter } from 'vue-router'
import { t, type MessageKey } from './i18n'

const route = useRoute()
const router = useRouter()
</script>

<template>
  <HomePage />
  <Panel v-if="route.meta.headingKey" :title="t(route.meta.headingKey as MessageKey)" @close="router.replace('/')">
    <RouterView />
  </Panel>
</template>
