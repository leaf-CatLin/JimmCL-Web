<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import type { CSSProperties } from 'vue'

interface Snowflake {
  id: number
  left: string
  size: string
  opacity: string
  duration: number
  slowDuration: number
  delay: number
}

const SNOWFLAKE_COUNT = 32
const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)')
const prefersReducedMotion = ref(motionPreference.matches)

function randomBetween(min: number, max: number) {
  return min + Math.random() * (max - min)
}

function createSnowflakes(count: number): Snowflake[] {
  return Array.from({ length: count }, (_, index) => {
    const size = randomBetween(3, 8)
    const duration = randomBetween(10, 22)
    const slowDuration = randomBetween(24, 44)
    const delay = -randomBetween(0, duration)

    return {
      id: index,
      left: `${(((index + Math.random()) / count) * 100).toFixed(2)}%`,
      size: `${size.toFixed(2)}px`,
      opacity: randomBetween(0.62, 1).toFixed(2),
      duration: Number(duration.toFixed(2)),
      slowDuration: Number(slowDuration.toFixed(2)),
      delay: Number(delay.toFixed(2)),
    }
  })
}

const snowflakes = createSnowflakes(SNOWFLAKE_COUNT)

function snowflakeStyle(flake: Snowflake): CSSProperties {
  return {
    left: flake.left,
    width: flake.size,
    height: flake.size,
    opacity: flake.opacity,
    animationDuration: `${prefersReducedMotion.value ? flake.slowDuration : flake.duration}s`,
    animationDelay: `${flake.delay}s`,
  }
}

function handleMotionPreferenceChange(event: MediaQueryListEvent) {
  prefersReducedMotion.value = event.matches
}

onMounted(() => {
  prefersReducedMotion.value = motionPreference.matches
  motionPreference.addEventListener('change', handleMotionPreferenceChange)
})

onBeforeUnmount(() => {
  motionPreference.removeEventListener('change', handleMotionPreferenceChange)
})
</script>

<template>
  <div class="snowfall" aria-hidden="true">
    <div
      v-for="flake in snowflakes"
      :key="flake.id"
      class="snowflake"
      :style="snowflakeStyle(flake)"
    ></div>
  </div>
</template>

<style scoped>
.snowfall {
  position: fixed;
  inset: 0;
  z-index: 10;
  overflow: hidden;
  pointer-events: none;
  user-select: none;
  contain: strict;
}

.snowflake {
  position: absolute;
  top: 0;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgb(255 255 255 / 1) 0%,
    rgb(255 255 255 / 0.9) 25%,
    rgb(255 255 255 / 0.38) 60%,
    rgb(255 255 255 / 0) 100%
  );
  will-change: transform;
  animation-name: snow-fall;
  animation-timing-function: linear;
  animation-iteration-count: infinite;
}

@keyframes snow-fall {
  0% {
    transform: translate3d(0, -10vh, 0);
  }

  25% {
    transform: translate3d(16px, 20vh, 0);
  }

  50% {
    transform: translate3d(-14px, 50vh, 0);
  }

  75% {
    transform: translate3d(12px, 80vh, 0);
  }

  100% {
    transform: translate3d(-8px, 110vh, 0);
  }
}
</style>
