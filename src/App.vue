<script setup lang="ts">
import Panel from './components/Panel.vue'
import HomePage from './pages/HomePage.vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
</script>

<template>
  <HomePage />
  <Panel v-if="route.meta.heading" :title="String(route.meta.heading)" @close="router.replace('/')">
    <RouterView />
  </Panel>
</template>
