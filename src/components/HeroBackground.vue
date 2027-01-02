<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import film from '@/assets/jimmcl-hero-1080p.mp4'
import poster from '@/assets/jimmcl-hero-poster.webp'

const props = defineProps<{ active: boolean }>()
const video = ref<HTMLVideoElement>()
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')
const orientation = window.matchMedia('(orientation: landscape)')
const landscape = ref(orientation.matches)

function syncOrientation() {
  if (!orientation.matches) video.value?.pause()
  landscape.value = orientation.matches
}

function syncPlayback() {
  const player = video.value
  if (!player) return
  if (!props.active || document.hidden || reduced.matches) {
    player.pause()
    return
  }
  // A browser may block autoplay or interrupt play() when the visitor scrolls away.
  player.muted = true
  player.play().catch(() => {})
}

watch([landscape, () => props.active], syncPlayback, { flush: 'post' })
onMounted(() => {
  document.addEventListener('visibilitychange', syncPlayback)
  reduced.addEventListener('change', syncPlayback)
  orientation.addEventListener('change', syncOrientation)
  syncPlayback()
})
onBeforeUnmount(() => {
  document.removeEventListener('visibilitychange', syncPlayback)
  reduced.removeEventListener('change', syncPlayback)
  orientation.removeEventListener('change', syncOrientation)
  video.value?.pause()
})
</script>

<template>
  <video v-if="landscape" ref="video" class="hero-film" aria-hidden="true" tabindex="-1"
         :src="film" :poster="poster" muted loop playsinline preload="none"
         disablepictureinpicture disableremoteplayback />
</template>

<style scoped>
.hero-film {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  pointer-events: none;
  user-select: none;
  opacity: .58;
  /* Keep the original wordmark, download links and scroll cue legible. */
  mask-image: radial-gradient(ellipse 50% 65% at 50% 47%, #0001 34%, #000b 66%, #000 90%),
              linear-gradient(to top, #0001 0%, #000 19%);
  mask-composite: intersect;
}
:root[data-theme="Dark"] .hero-film {
  opacity: .24;
}
</style>
