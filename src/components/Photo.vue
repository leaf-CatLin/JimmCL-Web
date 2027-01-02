<script setup lang="ts">
import { ref } from 'vue'
import Panel from './Panel.vue'
import { t } from '@/i18n'
defineProps<{ src: string; alt: string; label?: string }>()
const open = ref(false)
</script>

<template>
  <button class="photo" type="button" :aria-label="t('photo.zoom') + alt" @click="open = true">
    <span v-if="label">{{ label }}</span>
    <img v-else :src="src" :alt="alt" draggable="false" />
    <Panel v-if="open" :title="alt" @close="open = false">
      <img class="original" :src="src" :alt="alt">
    </Panel>
  </button>
</template>

<style scoped>
.photo { cursor: zoom-in; color: var(--accent); }
.photo span { white-space: nowrap; font-size: 14px; }
.photo span:hover { text-decoration: underline; }
.photo img { display: block; width: 100%; }
.original { display: block; max-width: 100%; max-height: 74dvh; margin: auto; }
:global(dialog:has(.original)) { width: fit-content; max-width: 96vw; max-height: 96dvh; padding: 16px; }
:global(dialog:has(.original) .dialog-title) { margin-bottom: 10px; }
:global(dialog:has(.original) h2) { font-size: 16px; }
</style>
