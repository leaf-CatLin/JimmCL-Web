<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { mdiMoonWaningCrescent, mdiWeatherSunny } from '@mdi/js'
import { t } from '@/i18n'

const key = 'jimmcl-web-theme-v2'
const system = window.matchMedia('(prefers-color-scheme: dark)')
const dark = ref(false)
function followSystem() { dark.value = system.matches }

// Keep a previously saved system preference until the first manual switch.
try {
  const saved = localStorage.getItem(key)
  if (saved === 'Auto') {
    followSystem()
    system.addEventListener('change', followSystem)
  } else {
    dark.value = saved === 'Dark'
  }
} catch { /* Use the default light theme when storage is unavailable. */ }
onBeforeUnmount(() => system.removeEventListener('change', followSystem))
watch(dark, value => {
  document.documentElement.dataset.theme = value ? 'Dark' : 'Light'
}, { immediate: true })

const label = computed(() => dark.value ? t('theme.toLight') : t('theme.toDark'))
function toggle() {
  system.removeEventListener('change', followSystem)
  dark.value = !dark.value
  try { localStorage.setItem(key, dark.value ? 'Dark' : 'Light') } catch { /* This visit only. */ }
}
</script>

<template>
  <button class="theme-toggle" type="button" :aria-label="label" :title="label" @click="toggle">
    <svg aria-hidden="true" class="icon" viewBox="0 0 24 24" fill="currentColor">
      <path :d="mdiMoonWaningCrescent" :class="{ hidden: dark }" />
      <path :d="mdiWeatherSunny" :class="{ hidden: !dark }" />
    </svg>
  </button>
</template>

<style scoped>
.icon { font-size: 20px; }
path {
  transform-origin: center;
  transition: opacity .17s, transform .32s var(--easing);
}
path:first-child { transform: rotate(-32deg); }
path.hidden { opacity: 0; transform: rotate(75deg) scale(.45); }
</style>
