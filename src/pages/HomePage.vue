<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import TopBar from '@/components/header.vue'
import HeroBackground from '@/components/HeroBackground.vue'
import Icon from '@/components/Icon.vue'
import Panel from '@/components/Panel.vue'
import ProtocolLink from '@/components/ProtocolLink.vue'
import Platforms from '@/components/Platforms.vue'
import Cards from '@/components/Cards.vue'
import Resources from '@/components/Resources.vue'
import Social from '@/components/Social.vue'
import { detectPlatform, releaseTag } from '@/downloads'
import { likelySupportsJimmclProtocol, protocolLinks } from '@/protocol'
import { t } from '@/i18n'

const systems = ['Windows', 'macOS', 'Linux'] as const
const downloadOs = detectPlatform()
const protocolAvailable = likelySupportsJimmclProtocol()
const support = ref(false)
const current = ref(0)
const returning = ref(false)
const main = ref<HTMLElement>()
const platforms = ref<InstanceType<typeof Platforms>>()
const cards = ref<InstanceType<typeof Cards>>()
const resources = ref<InstanceType<typeof Resources>>()
let sections: HTMLElement[] = []
let observer: IntersectionObserver | undefined
let frame = 0
const PAGE_TURN_MS = 640
const PAGE_LOCK_MS = 720
let pageScrollFrame = 0

function syncScroll() {
  frame = 0
  if (returning.value) return
  const midpoint = (window.innerHeight + main.value!.offsetTop) / 2
  const active = sections.filter(el => el.getBoundingClientRect().top <= midpoint).length - 1
  current.value = Math.max(0, active)
}
function sequence(page = current.value) {
  if (page === 1) return platforms.value
  if (page === 2) return cards.value
  if (page === 3) return resources.value
}
let shortcut: string | undefined
watch(current, (page, previous) => {
  sequence(page)?.enter(previous > page)
  if (page === 3 && shortcut) resources.value?.select(shortcut)
  shortcut = undefined
})
function schedule() {
  if (!frame) frame = requestAnimationFrame(syncScroll)
}

function onLastPage() {
  return current.value === sections.length - 1
}

function stopPageScroll() {
  if (pageScrollFrame) {
    cancelAnimationFrame(pageScrollFrame)
    pageScrollFrame = 0
  }
  document.documentElement.style.scrollSnapType = ''
}

// Drive the page turn ourselves so it stays animated even when the browser
// shortens native smooth scrolling under the OS "reduce motion" preference.
function turnPage(destination: number) {
  stopPageScroll()
  const start = window.scrollY
  const delta = destination - start
  if (Math.abs(delta) < 1) {
    window.scrollTo({ top: destination, behavior: 'instant' })
    return
  }

  // Scroll snapping would fight intermediate animation positions.
  document.documentElement.style.scrollSnapType = 'none'
  const started = performance.now()
  const tick = (now: number) => {
    const progress = Math.min(1, (now - started) / PAGE_TURN_MS)
    const eased = progress < .5
      ? 4 * progress * progress * progress
      : 1 - Math.pow(-2 * progress + 2, 3) / 2
    window.scrollTo({ top: start + delta * eased, behavior: 'instant' })
    if (progress < 1) {
      pageScrollFrame = requestAnimationFrame(tick)
    } else {
      pageScrollFrame = 0
      window.scrollTo({ top: destination, behavior: 'instant' })
      document.documentElement.style.scrollSnapType = ''
    }
  }
  pageScrollFrame = requestAnimationFrame(tick)
}

function go(index: number) {
  const target = sections[index]
  if (!target || returning.value) return
  if (index === 0 && onLastPage()) {
    stopPageScroll()
    // Keep the outgoing chapter on screen while resetting the real scroll
    // position. No other chapter should come into view or reset its slides.
    returning.value = true
    current.value = 0
    window.scrollTo({ top: 0, behavior: 'instant' })
    if (sections.at(-1)?.contains(document.activeElement)) {
      target.querySelector<HTMLElement>('.primary-action')?.focus({ preventScroll: true })
    }
    return
  }
  const barHeight = document.querySelector<HTMLElement>('.topbar')?.offsetHeight ?? 0
  turnPage(window.scrollY + target.getBoundingClientRect().top - barHeight)
}

// Keep the extra height of an expanded card list accessible before changing pages.
function canPage(direction: number) {
  const bounds = sections[current.value]?.getBoundingClientRect()
  if (!bounds) return false
  return direction > 0 ? bounds.bottom <= innerHeight + 36 : bounds.top >= main.value!.offsetTop - 36
}

let lastWheel = 0
let lockedUntil = 0
let distance = 0
let paging = false
function step(direction: number) {
  if (sequence()?.step(direction)) return true
  go(direction > 0 && onLastPage() ? 0 : current.value + direction)
  return false
}
function wheel(event: WheelEvent) {
  if (event.ctrlKey || event.metaKey || event.shiftKey || !event.cancelable ||
      Math.abs(event.deltaX) >= Math.abs(event.deltaY) || document.querySelector('dialog[open]')) return

  const now = performance.now()
  const direction = Math.sign(event.deltaY)
  // Trackpads deliver a long tail of small inertial events after one swipe.
  const gap = now - lastWheel
  const detent = event.deltaMode !== 0 || [100, 120].includes(Math.abs(event.deltaY))
  if (gap > 155 || (detent && gap >= 65 && sequence()?.hasStep(direction))) {
    paging = false
    distance = 0
  }
  lastWheel = now
  if (returning.value || paging || now < lockedUntil) {
    event.preventDefault()
    return
  }
  if (!canPage(direction)) return
  if (current.value + direction < 0) return
  event.preventDefault()
  if (Math.sign(distance) !== direction) distance = 0
  const unit = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? innerHeight : 1
  distance += event.deltaY * unit
  if (Math.abs(distance) < 28) return
  paging = true
  if (step(direction)) {
    lockedUntil = now + (detent ? 65 : 145)
  } else {
    lockedUntil = now + PAGE_LOCK_MS
  }
}

function keyboard(event: KeyboardEvent) {
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey ||
      document.querySelector('dialog[open]')) return
  if (event.key === ' ' && (event.target as Element)?.closest('button,a,input,select,textarea')) return
  if (sequence() && (event.key === 'ArrowLeft' || event.key === 'ArrowRight')) {
    event.preventDefault()
    if (!event.repeat) sequence()?.step(event.key === 'ArrowRight' ? 1 : -1)
    return
  }
  const direction = event.key === ' ' ? (event.shiftKey ? -1 : 1) :
                    ['ArrowDown', 'PageDown'].includes(event.key) ? 1 :
                    ['ArrowUp', 'PageUp'].includes(event.key) ? -1 : 0
  if (!direction || !canPage(direction) || current.value + direction < 0) return
  event.preventDefault()
  if (!event.repeat && !returning.value) step(direction)
}

// Consume only a swipe within a sequence or a new swipe at the very end.
// Leave pinch zoom, dialogs and tall content to the browser.
let start: Touch | undefined
let swipe = 0
function startSwipe(event: TouchEvent) {
  swipe = 0
  start = (sequence() || (onLastPage() && canPage(1))) && event.touches.length === 1 &&
    !document.querySelector('dialog[open]') ? event.touches[0] : undefined
}
function moveSwipe(event: TouchEvent) {
  if (returning.value && event.touches.length === 1 && event.cancelable) {
    event.preventDefault()
    return
  }
  if (!start || event.touches.length !== 1 || !event.cancelable) return
  if (swipe) { event.preventDefault(); return }
  const point = event.touches[0]!
  const dy = start.clientY - point.clientY
  const direction = Math.sign(dy)
  if (Math.abs(dy) <= Math.abs(start.clientX - point.clientX)) return
  const wrap = direction > 0 && onLastPage()
  if (!canPage(direction) || (!wrap && !sequence()?.hasStep(direction))) return
  event.preventDefault()
  if (Math.abs(dy) >= 32) swipe = direction
}
function finishSwipe(event: TouchEvent) {
  // Keep the original touch target mounted through the full gesture. Replacing
  // a screenshot or removing a card mid-swipe can let native scrolling resume.
  if (event.type === 'touchend' && swipe && !event.touches.length && !document.querySelector('dialog[open]')) {
    step(swipe)
  }
  swipe = 0
  start = undefined
}
function seeResource(id: string) {
  shortcut = id
  go(3)
}

onMounted(() => {
  sections = Array.from(main.value!.querySelectorAll(':scope > section'))
  observer = new IntersectionObserver(items => {
    for (const entry of items) {
      entry.target.classList.toggle('in-view', entry.isIntersecting)
    }
  }, { rootMargin: '-65px 0px -20px 0px' })
  sections.forEach(section => observer!.observe(section))
  syncScroll()
  window.addEventListener('scroll', schedule, { passive: true })
  window.addEventListener('resize', schedule)
  window.addEventListener('wheel', wheel, { passive: false })
  window.addEventListener('keydown', keyboard)
  window.addEventListener('touchstart', startSwipe, { passive: true })
  window.addEventListener('touchmove', moveSwipe, { passive: false })
  window.addEventListener('touchend', finishSwipe, { passive: true })
  window.addEventListener('touchcancel', finishSwipe, { passive: true })
})
onBeforeUnmount(() => {
  observer?.disconnect()
  cancelAnimationFrame(frame)
  stopPageScroll()
  window.removeEventListener('scroll', schedule)
  window.removeEventListener('resize', schedule)
  window.removeEventListener('wheel', wheel)
  window.removeEventListener('keydown', keyboard)
  window.removeEventListener('touchstart', startSwipe)
  window.removeEventListener('touchmove', moveSwipe)
  window.removeEventListener('touchend', finishSwipe)
  window.removeEventListener('touchcancel', finishSwipe)
})
</script>

<template>
  <TopBar :current="current" @navigate="go" @support="support = true" />

  <aside class="rail" :class="{ open: current >= 2 }" :inert="current < 2" :aria-label="t('rail.label')">
    <div class="identity">
      <img src="../assets/logo.png" alt="" />
      <strong>JimmCL</strong>
      <a :href="'https://github.com/J1mmyGu0/JimmCL/releases/tag/' + releaseTag" target="_blank" rel="noopener">{{ releaseTag }}</a>
    </div>
    <div class="platform-links">
      <RouterLink v-for="system in systems" :key="system" :aria-label="t('rail.downloadFor', { system })"
                  :to="{ name: 'download', query: { os: system } }">
        <Icon :name="system" />{{ system }}<Icon name="download" />
      </RouterLink>
    </div>
    <div class="info-links">
      <RouterLink to="/tutorial">{{ t('rail.tutorial') }}</RouterLink>
      <RouterLink to="/about">{{ t('rail.about') }}</RouterLink>
    </div>
  </aside>

  <main ref="main" :class="{ returning }">
    <section class="hero" aria-labelledby="hero-name">
      <HeroBackground :active="current === 0 && !support && $route.name === 'home'" />
      <div class="intro">
        <h1 id="hero-name" class="enter">
          <img src="../assets/logo.png" alt="" />
          <span>JimmCL</span>
        </h1>
        <p class="enter">{{ t('hero.tagline') }}</p>
        <div class="hero-action enter">
          <RouterLink class="primary-action" :to="{ name: 'download', query: { os: downloadOs } }"><Icon name="download" />{{ t('hero.downloadNow') }}</RouterLink>
          <ProtocolLink v-if="protocolAvailable" class="hero-protocol" :href="protocolLinks.home"
                        :label="t('hero.openApp')" :aria-label="t('hero.openAppAria')" />
        </div>
        <div class="compatibility enter">
          <RouterLink v-for="system in systems" :key="system" :to="{ name: 'download', query: { os: system } }">
            <Icon :name="system" />{{ system }}
          </RouterLink>
        </div>
      </div>
      <button class="explore" @click="go(1)">
        <Icon name="mouse" /><span>{{ t('hero.scrollDown') }}</span><Icon name="down" />
      </button>
    </section>

    <section class="platforms" :aria-label="t('platforms.sectionLabel')">
      <Platforms ref="platforms" />
    </section>
    <section class="chapter" aria-labelledby="cards-title">
      <Cards ref="cards" @resource="seeResource" />
    </section>
    <section class="chapter" aria-labelledby="resources-title">
      <Resources ref="resources" />
    </section>
    <section class="chapter" aria-labelledby="social-title"
             @animationend.self="returning = false" @animationcancel.self="returning = false">
      <Social />
      <div class="end-links">
        <RouterLink to="/about">{{ t('meta.about') }}</RouterLink>
        <RouterLink to="/tutorial">{{ t('rail.tutorial') }}</RouterLink>
        <button @click="go(0)">{{ t('home.backTop') }} <Icon name="up" /></button>
      </div>
    </section>
  </main>
  <Panel v-if="support" :title="t('header.supportTitle')" @close="support = false">
    <div class="menu-list">
      <a href="https://github.com/J1mmyGu0/JimmCL" target="_blank" rel="noopener">
        <Icon name="star" />{{ t('header.supportStar') }}<Icon name="external" />
      </a>
      <a href="https://github.com/J1mmyGu0/JimmCL/issues" target="_blank" rel="noopener">
        <Icon name="users" />{{ t('header.supportContribute') }}<Icon name="external" />
      </a>
    </div>
  </Panel>
</template>
