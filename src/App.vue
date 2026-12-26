<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterView } from 'vue-router'
import HeadBody from './components/header.vue'
import Snowfall from './components/Snowfall.vue'

type ThemeMode = 'Auto' | 'Light' | 'Dark'

const THEME_STORAGE_KEY = 'jimmcl-web-theme'
const themeMode = ref<ThemeMode>('Auto')
const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)')

function readStoredTheme(): ThemeMode {
  try {
    const storedTheme = window.localStorage.getItem(THEME_STORAGE_KEY)
    if (storedTheme === 'Auto' || storedTheme === 'Light' || storedTheme === 'Dark') {
      return storedTheme
    }
  } catch {
    // Storage can be unavailable when the browser blocks site data.
  }
  return 'Auto'
}

function ChangeInDark() {
  const cssVars: Record<string, string> = {
    '--color-background': '#202c5f',
    '--color-text': 'rgb(255 255 255)',
    '--color-text-a': 'rgb(233 255 239)',
    '--color-header-background': 'rgb(75 105 197 / 0.7)',
  }

  Object.entries(cssVars).forEach(([key, val]) => {
    document.documentElement.style.setProperty(key, val)
  })
}

function ChangeInLight() {
  const cssVars: Record<string, string> = {
    '--color-background': '#94a7e5',
    '--color-text': '#ffffff',
    '--color-text-a': '#77bad7',
    '--color-header-background': 'rgb(43 60 120 / 0.7)',
  }

  Object.entries(cssVars).forEach(([key, val]) => {
    document.documentElement.style.setProperty(key, val)
  })
}

function AutoChange() {
  if (themeMode.value !== 'Auto') return

  if (systemPrefersDark.matches) {
    ChangeInDark()
  } else {
    ChangeInLight()
  }
}

function applyTheme() {
  if (themeMode.value === 'Dark') {
    ChangeInDark()
  } else if (themeMode.value === 'Light') {
    ChangeInLight()
  } else {
    AutoChange()
  }

  document.documentElement.dataset.theme = themeMode.value.toLowerCase()
  document.documentElement.style.colorScheme =
    themeMode.value === 'Auto' ? 'light dark' : themeMode.value.toLowerCase()
}

function cycleTheme() {
  themeMode.value =
    themeMode.value === 'Auto' ? 'Light' : themeMode.value === 'Light' ? 'Dark' : 'Auto'
}

function handleSystemThemeChange() {
  AutoChange()
}

themeMode.value = readStoredTheme()

watch(
  themeMode,
  (mode) => {
    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, mode)
    } catch {
      // The selected theme still applies for this visit if storage is unavailable.
    }
    applyTheme()
  },
  { immediate: true },
)

onMounted(() => {
  systemPrefersDark.addEventListener('change', handleSystemThemeChange)
})

onBeforeUnmount(() => {
  systemPrefersDark.removeEventListener('change', handleSystemThemeChange)
})
</script>

<template>
  <HeadBody :theme-mode="themeMode" @cycle-theme="cycleTheme" />
  <main>
    <RouterView />
  </main>
  <Snowfall />
</template>
