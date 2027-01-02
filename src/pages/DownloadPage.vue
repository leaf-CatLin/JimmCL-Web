<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import DownloadOptions from '@/components/DownloadOptions.vue'
import { detectPlatform, parsePlatform, type Platform } from '@/downloads'

const route = useRoute()
const router = useRouter()
const platform = ref<Platform>(parsePlatform(route.query.os) ?? detectPlatform())

function syncQuery(value: Platform) {
  if (route.query.os !== value) void router.replace({ name: 'download', query: { ...route.query, os: value } })
}

// /download is canonical only with an explicit, valid os parameter.
syncQuery(platform.value)
watch(() => route.query.os, value => {
  const parsed = parsePlatform(value)
  if (parsed && parsed !== platform.value) platform.value = parsed
  else if (!parsed && parsePlatform(value) !== platform.value) syncQuery(platform.value)
})
watch(platform, syncQuery)

function changePlatform(value: Platform) {
  platform.value = value
}
</script>

<template>
  <DownloadOptions :initial-platform="platform" @change="changePlatform" />
</template>
