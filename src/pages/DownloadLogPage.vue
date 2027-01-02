<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { mdiGithub, mdiRefresh, mdiSourceBranch } from '@mdi/js'
import Icon from '@/components/Icon.vue'
import {
  ReleaseLogError,
  fetchReleaseLog,
  isReleaseChannel,
  localizeReleaseNotes,
  releaseChannels,
  type ReleaseChannel,
  type ReleaseEntry,
  type ReleaseLog,
  type ReleaseLogErrorCode,
} from '@/releases'
import { locale, t, type MessageKey } from '@/i18n'

const PAGE_SIZE = 8
const route = useRoute()
const router = useRouter()
const root = ref<HTMLElement>()
const channel = ref<ReleaseChannel>(isReleaseChannel(route.query.channel) ? route.query.channel : 'github')
const log = ref<ReleaseLog | null>(null)
const loading = ref(true)
const errorCode = ref<ReleaseLogErrorCode | null>(null)
const error = computed(() => errorCode.value ? t(`log.error.${errorCode.value}` as MessageKey) : '')
const visibleCount = ref(PAGE_SIZE)
const cache = new Map<ReleaseChannel, ReleaseLog>()
let controller: AbortController | undefined
let requestId = 0

const channelLabel = computed(() => releaseChannels.find(item => item.id === channel.value)?.label ?? 'GitHub')
const visibleReleases = computed(() => log.value?.releases.slice(0, visibleCount.value) ?? [])
const remaining = computed(() => Math.max(0, (log.value?.releases.length ?? 0) - visibleCount.value))
const latestTag = computed(() => log.value?.releases.find(release => !release.prerelease)?.tag)
const dateFormatter = computed(() => new Intl.DateTimeFormat(locale.value === 'en' ? 'en-US' : locale.value, { year: 'numeric', month: 'short', day: 'numeric' }))
const timeFormatter = computed(() => new Intl.DateTimeFormat(locale.value === 'en' ? 'en-US' : locale.value, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }))

function formatDate(value: string | null) {
  if (!value) return t('log.dateUnknown')
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : dateFormatter.value.format(date)
}

function formatFetched(value: string) {
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : timeFormatter.value.format(date)
}

function paragraphs(release: ReleaseEntry) {
  return localizeReleaseNotes(release.notes, locale.value).split(/\r?\n\s*\r?\n/).map(part => part.trim()).filter(Boolean)
}

function resetScroll() {
  const dialog = root.value?.closest('dialog')
  if (dialog) dialog.scrollTop = 0
}

async function load(target: ReleaseChannel) {
  const id = ++requestId
  controller?.abort()
  controller = new AbortController()
  const cached = cache.get(target)
  errorCode.value = null
  if (cached) {
    log.value = cached
    loading.value = false
  } else {
    log.value = null
    loading.value = true
  }
  try {
    const result = await fetchReleaseLog(target, { signal: controller.signal })
    if (id !== requestId) return
    cache.set(target, result)
    if (channel.value === target) log.value = result
  } catch (reason) {
    if (id !== requestId || (reason && typeof reason === 'object' && 'name' in reason && reason.name === 'AbortError')) return
    errorCode.value = reason instanceof ReleaseLogError ? reason.code : 'server'
  } finally {
    if (id === requestId) {
      loading.value = false
    }
  }
}

function selectChannel(next: ReleaseChannel) {
  if (next === channel.value) return
  channel.value = next
  if (route.query.channel !== next) void router.replace({ query: { ...route.query, channel: next } })
}

watch(() => route.query.channel, value => {
  if (isReleaseChannel(value) && value !== channel.value) channel.value = value
})

watch(channel, next => {
  visibleCount.value = PAGE_SIZE
  resetScroll()
  void load(next)
})

onMounted(() => {
  if (route.query.channel !== channel.value) void router.replace({ query: { ...route.query, channel: channel.value } })
  void load(channel.value)
})

onBeforeUnmount(() => {
  requestId++
  controller?.abort()
})
</script>

<template>
  <div ref="root" class="release-log" :class="`is-${channel}`">
    <header class="log-header">
      <div class="log-lead">
        <p class="eyebrow"><span></span>{{ t('log.eyebrow') }}</p>
        <h3>{{ t('log.headline') }}</h3>
        <p>{{ t('log.intro') }}</p>
      </div>
      <div class="channels" role="group" :aria-label="t('log.channelsLabel')" :style="{ '--channel': channel === 'github' ? 0 : 1 }">
        <button v-for="item in releaseChannels" :key="item.id" type="button" :aria-pressed="channel === item.id"
                @click="selectChannel(item.id)">
          <span class="channel-icon">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="item.id === 'github' ? mdiGithub : mdiSourceBranch" /></svg>
          </span>
          <span class="channel-copy">
            <strong>{{ item.label }}</strong>
            <small>{{ item.id === 'github' ? 'github.com' : 'gitcode.com' }}</small>
          </span>
        </button>
      </div>
    </header>

    <div v-if="loading" class="log-skeleton" role="status" aria-live="polite">
      <span class="sr-only">{{ t('log.loading', { channel: channelLabel }) }}</span>
      <div v-for="n in 3" :key="n" class="skeleton-card" aria-hidden="true">
        <span class="skeleton-line short"></span>
        <span class="skeleton-line"></span>
        <span class="skeleton-line"></span>
        <span class="skeleton-line medium"></span>
      </div>
    </div>

    <div v-else-if="error && !log" class="log-state is-error" role="alert">
      <span class="state-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiRefresh" /></svg></span>
      <h3>{{ t('log.errorTitle', { channel: channelLabel }) }}</h3>
      <p>{{ error }}</p>
      <button type="button" class="state-action" @click="load(channel)">{{ t('log.retry') }}</button>
    </div>

    <template v-else-if="log">
      <div class="log-toolbar">
        <div class="source-summary">
          <span class="source-pulse" aria-hidden="true"></span>
          <span>{{ t('log.summary', { label: log.label, count: log.releases.length }) }}</span>
          <span v-if="log.stale" class="stale-badge">{{ t('log.staleBadge') }}</span>
        </div>
        <div class="log-tools">
          <span class="fetched-at">{{ t('log.fetched', { time: formatFetched(log.fetchedAt) }) }}</span>
        </div>
      </div>

      <p v-if="error" class="log-inline-error" role="alert">{{ error }} <button type="button" @click="load(log.channel)">{{ t('log.retry') }}</button></p>
      <p v-if="log.stale" class="log-stale-note" role="status">{{ t('log.staleNote') }}</p>

      <ol v-if="visibleReleases.length" :key="log.channel" class="release-list">
        <li v-for="(release, index) in visibleReleases" :key="release.tag" class="release-item"
            :class="{ latest: release.tag === latestTag, prerelease: release.prerelease }" :style="{ '--index': index }">
          <article class="release-card">
            <header class="release-head">
              <div class="release-title-row">
                <h4>{{ release.tag }}</h4>
                <span v-if="release.tag === latestTag" class="badge is-latest">{{ t('log.latest') }}</span>
                <span v-if="release.prerelease" class="badge is-pre">{{ t('log.pre') }}</span>
              </div>
              <time v-if="release.publishedAt" :datetime="release.publishedAt">{{ formatDate(release.publishedAt) }}</time>
            </header>
            <p v-if="release.title && release.title !== release.tag" class="release-name">{{ release.title }}</p>
            <div v-if="paragraphs(release).length" class="release-notes">
              <p v-for="(paragraph, paragraphIndex) in paragraphs(release)" :key="paragraphIndex">{{ paragraph }}</p>
            </div>
            <p v-else class="release-notes-empty">{{ t('log.noNotes') }}</p>
            <footer class="release-footer">
              <a class="source-link" :href="release.url" target="_blank" rel="noopener">
                {{ t('log.viewOn', { label: log.label }) }} <Icon name="external" />
              </a>
            </footer>
          </article>
        </li>
      </ol>

      <div v-else class="log-state">
        <h3>{{ t('log.emptyTitle') }}</h3>
        <p>{{ t('log.emptyBody', { label: log.label }) }}</p>
      </div>

      <div v-if="remaining > 0" class="load-more">
        <button type="button" @click="visibleCount += PAGE_SIZE">
          {{ t('log.loadMore') }}
          <span>{{ t('log.remaining', { count: remaining }) }}</span>
        </button>
      </div>
      <footer class="log-footnote">
        <span>{{ t('log.footnoteOriginal') }}</span>
        <span>{{ t('log.footnoteTime') }}</span>
      </footer>
    </template>
  </div>
</template>

<style scoped>
:global(dialog:has(.release-log)) {
  width: min(940px, calc(100% - 32px));
  max-height: 88dvh;
}
.release-log { color: #293e60; }
.log-header { display: flex; align-items: flex-end; justify-content: space-between; gap: 24px; margin-bottom: 22px; }
.log-lead { min-width: 0; }
.eyebrow { display: flex; align-items: center; gap: 8px; color: #2b4bad; font-size: 11px; font-weight: 700; letter-spacing: .16em; }
.eyebrow span { width: 20px; height: 2px; border-radius: 2px; background: #2b4bad; }
.log-lead h3 { margin-top: 8px; color: #14264b; font-size: clamp(24px, 3vw, 32px); line-height: 1.22; letter-spacing: -.02em; }
.log-lead > p:last-child { margin-top: 8px; color: #60708c; font-size: 14px; }

.channels {
  --channel: 0;
  position: relative;
  display: grid;
  flex: none;
  grid-template-columns: repeat(2, 1fr);
  gap: 2px;
  padding: 4px;
  border: 1px solid #e0e8f6;
  border-radius: 15px;
  background: #eef3fb;
}
.channels::before {
  content: '';
  position: absolute;
  top: 4px;
  bottom: 4px;
  left: 4px;
  width: calc((100% - 8px - 2px) / 2);
  border-radius: 10px;
  background: white;
  box-shadow: 0 3px 10px #1a3d7a1a, 0 0 0 1px #ffffffcc inset;
  transform: translateX(calc(var(--channel) * (100% + 2px)));
  transition: transform .34s var(--spring);
}
.channels button {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 126px;
  padding: 7px 13px 7px 9px;
  border-radius: 10px;
  color: #60708c;
  text-align: left;
  transition: color .24s ease;
}
.channels button[aria-pressed=true] { color: #213f8f; }
.channel-icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 28px;
  height: 28px;
  border-radius: 9px;
  background: #e2eaf8;
  color: #5570a0;
  transition: transform .32s var(--spring), background-color .24s ease, color .24s ease;
}
.channel-icon svg { width: 18px; height: 18px; fill: currentColor; }
.channels button[aria-pressed=true] .channel-icon { background: #2b4bad; color: white; transform: rotate(-5deg) scale(1.04); }
.channel-copy { display: grid; line-height: 1.18; }
.channel-copy strong { font-size: 13.5px; font-weight: 650; }
.channel-copy small { margin-top: 2px; color: #8190a8; font-size: 10.5px; font-weight: 400; letter-spacing: .01em; }

.log-toolbar { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px 16px; padding-bottom: 13px; border-bottom: 1px solid #e6edf8; }
.source-summary { display: flex; align-items: center; flex-wrap: wrap; gap: 7px; color: #5d6e8b; font-size: 13px; }
.source-summary strong { color: #213f8f; font-weight: 650; }
.source-summary b { color: #1d335b; font-weight: 700; font-variant-numeric: tabular-nums; }
.source-pulse { width: 8px; height: 8px; border-radius: 50%; background: #28a97a; box-shadow: 0 0 0 4px #28a97a17; animation: source-breathe 2.4s ease-in-out infinite; }
.stale-badge { padding: 1px 8px; border-radius: 999px; color: #935d06; background: #fff1d5; font-size: 11px; font-weight: 600; }
.log-tools { display: flex; align-items: center; gap: 8px; }
.fetched-at { color: #7a8aa5; font-size: 12px; font-variant-numeric: tabular-nums; }
.log-inline-error, .log-stale-note { margin-top: 12px; padding: 9px 12px; border-radius: 9px; font-size: 12.5px; }
.log-inline-error { color: #9a3b3b; background: #fff0f0; }
.log-inline-error button { margin-left: 4px; color: #2b4bad; font-weight: 600; text-decoration: underline; }
.log-stale-note { color: #8b611a; background: #fff7e6; }

.release-list { display: grid; gap: 12px; margin: 16px 0 0; padding: 0; list-style: none; }
.release-item { animation: release-in .38s var(--spring) backwards; animation-delay: calc(var(--index) * 28ms); }
.release-card {
  position: relative;
  overflow: hidden;
  padding: 17px 20px 13px 23px;
  border: 1px solid #e0e9f6;
  border-radius: 14px;
  background: linear-gradient(180deg, #ffffff, #fbfdff);
  box-shadow: 0 2px 8px #1d3b6a06;
  transition: transform .3s var(--spring), border-color .28s ease, box-shadow .3s ease;
}
.release-card::before {
  content: '';
  position: absolute;
  top: 17px;
  bottom: 17px;
  left: 0;
  width: 3px;
  border-radius: 0 4px 4px 0;
  background: #cedcf2;
  transition: background-color .3s ease, top .3s ease, bottom .3s ease;
}
.release-item.prerelease .release-card::before { background: #e8b360; }
.release-item.latest .release-card { border-color: #b8cdf4; background: linear-gradient(135deg, #f8faff 0%, #eef4ff 100%); box-shadow: 0 9px 26px #2b4bad12; }
.release-item.latest .release-card::before { top: 0; bottom: 0; width: 4px; background: linear-gradient(180deg, #2b4bad, #6d9af1); }
.release-card:hover { transform: translateY(-2px); border-color: #bdd0f0; box-shadow: 0 10px 24px #1f41721c; }
.release-item.latest .release-card:hover { border-color: #9bb9ee; box-shadow: 0 13px 30px #2b4bad1e; }
.release-card:focus-within { border-color: #9bb9ee; }
.release-head { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px 14px; }
.release-title-row { display: flex; align-items: center; flex-wrap: wrap; gap: 7px; }
.release-title-row h4 { color: #172b52; font-size: 19px; font-weight: 700; line-height: 1.3; letter-spacing: .01em; }
.badge { display: inline-flex; align-items: center; height: 21px; padding: 0 9px; border-radius: 999px; font-size: 11px; font-weight: 650; line-height: 1; letter-spacing: .02em; }
.badge.is-latest { color: white; background: #2b4bad; box-shadow: 0 3px 8px #2b4bad30; }
.badge.is-pre { color: #915a08; background: #fff0d3; border: 1px solid #f3d69d; }
.release-head time { color: #75859e; font-size: 12.5px; white-space: nowrap; font-variant-numeric: tabular-nums; }
.release-name { margin-top: 3px; color: #405782; font-size: 13.5px; font-weight: 600; }
.release-notes { display: grid; gap: 8px; margin-top: 11px; padding-top: 11px; border-top: 1px solid #e5edf8; color: #425674; font-size: 13.5px; line-height: 1.72; overflow-wrap: anywhere; }
.release-notes p { white-space: pre-line; }
.release-notes p:first-child { color: #293f66; font-weight: 500; }
.release-notes-empty { margin-top: 10px; color: #8a98ad; font-size: 13px; font-style: italic; }
.release-footer { display: flex; justify-content: flex-end; margin-top: 10px; }
.source-link { display: inline-flex; align-items: center; gap: 4px; color: #2b4bad; font-size: 12.5px; font-weight: 600; transition: color .2s ease; }
.source-link .icon { width: 13px; height: 13px; font-size: 13px; transition: transform .28s var(--spring); }
.source-link:hover { color: #1b368d; }
.source-link:hover .icon { transform: translate(2px, -2px); }

.load-more { display: flex; justify-content: center; margin-top: 17px; }
.load-more button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 40px;
  padding: 7px 18px;
  border: 1px solid #d3def3;
  border-radius: 999px;
  color: #2b4bad;
  background: #f8faff;
  font-size: 13.5px;
  font-weight: 600;
  transition: transform .28s var(--spring), background-color .24s ease, box-shadow .28s ease, border-color .24s ease;
}
.load-more button span { color: #7485a0; font-size: 12px; font-weight: 400; }
.load-more button:hover { transform: translateY(-2px); border-color: #b9cdee; background: white; box-shadow: 0 7px 18px #2b4bad14; }
.load-more button:active { transform: translateY(0) scale(.975); }
.log-footnote { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 4px 14px; margin-top: 17px; padding-top: 12px; border-top: 1px solid #edf1f8; color: #8795aa; font-size: 11.5px; }

.log-state { display: grid; justify-items: center; gap: 8px; margin-top: 18px; padding: 38px 22px; border: 1px dashed #ccd8ed; border-radius: 15px; background: #fafcff; text-align: center; }
.log-state h3 { color: #223b6b; font-size: 18px; }
.log-state p { max-width: 390px; color: #667792; font-size: 13.5px; }
.state-icon { display: grid; place-items: center; width: 46px; height: 46px; margin-bottom: 3px; border-radius: 50%; color: #2b4bad; background: #eaf1ff; }
.state-icon svg { width: 23px; height: 23px; fill: currentColor; }
.state-action { margin-top: 8px; min-height: 38px; padding: 7px 20px; border-radius: 999px; color: white; background: #2b4bad; font-size: 13.5px; font-weight: 600; box-shadow: 0 6px 16px #2b4bad30; transition: transform .28s var(--spring), background-color .24s; }
.state-action:hover { transform: translateY(-2px); background: #203d99; }
.log-state.is-error { border-color: #f2d2d2; background: #fffafa; }
.log-state.is-error .state-icon { color: #b25555; background: #ffeded; }

.log-skeleton { display: grid; gap: 12px; margin-top: 16px; }
.skeleton-card { display: grid; gap: 9px; padding: 19px 21px; border: 1px solid #e7eef9; border-radius: 14px; background: #fafcff; }
.skeleton-line { display: block; width: 92%; height: 10px; border-radius: 999px; background: linear-gradient(90deg, #eaf0f9 25%, #f6f9ff 50%, #eaf0f9 75%); background-size: 200% 100%; animation: skeleton-sweep 1.45s ease-in-out infinite; }
.skeleton-line.short { width: 26%; height: 17px; margin-bottom: 4px; }
.skeleton-line.medium { width: 63%; }
.skeleton-card:nth-child(2) .skeleton-line:not(.short) { width: 78%; }
.skeleton-card:nth-child(3) .skeleton-line:not(.short) { width: 86%; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }

@keyframes source-breathe { 50% { box-shadow: 0 0 0 6px #28a97a0a; opacity: .72; } }
@keyframes release-in { from { opacity: 0; transform: translateY(12px) scale(.99); } }
@keyframes skeleton-sweep { from { background-position: 200% 0; } to { background-position: -200% 0; } }

@media (max-width: 700px) {
  .log-header { align-items: stretch; flex-direction: column; gap: 16px; margin-bottom: 18px; }
  .channels button { justify-content: center; min-width: 0; padding-inline: 9px; }
  .release-card { padding: 15px 15px 12px 19px; }
  .release-title-row h4 { font-size: 18px; }
}
@media (max-width: 420px) {
  .log-lead h3 { font-size: 24px; }
  .log-lead > p:last-child { font-size: 13px; }
  .log-toolbar { align-items: flex-start; flex-direction: column; gap: 6px; }
  .log-tools { align-self: stretch; justify-content: space-between; }
  .release-head { align-items: flex-start; flex-direction: column; gap: 3px; }
  .release-notes { font-size: 13px; line-height: 1.68; }
  .release-footer { justify-content: flex-start; }
  .log-state { padding: 28px 16px; }
  .log-footnote { flex-direction: column; }
}
</style>
