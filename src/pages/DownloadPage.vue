<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import DownloadOptions from '@/components/DownloadOptions.vue'
import type { Platform } from '@/downloads'

const route = useRoute()
const platform = computed<Platform>(() => {
  const os = route.query.os
  if (os === 'macOS' || os === 'Linux' || os === 'Windows') return os
  if (/Mac/i.test(navigator.platform)) return 'macOS'
  if (/Linux/i.test(navigator.platform) && !/Android/i.test(navigator.userAgent)) return 'Linux'
  return 'Windows'
})
</script>

<template>
  <DownloadOptions :initial-platform="platform" />
</template>
