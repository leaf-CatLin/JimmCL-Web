<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, useId, watch } from 'vue'
import { mdiApple, mdiDownloadOutline, mdiLinux, mdiMicrosoftWindows, mdiOpenInNew } from '@mdi/js'
import {
  fetchDownloadInfo,
  DownloadInfoError,
  formatDownloadFormat,
  formatDownloadSize,
  platformToOs,
  type Architecture,
  type DownloadAsset,
  type DownloadFormat,
  type DownloadRelease,
  type Platform,
} from '../downloads'
import ProtocolLink from './ProtocolLink.vue'
import { likelySupportsJimmclProtocol, protocolLinks } from '@/protocol'
import { locale, t, type MessageKey } from '@/i18n'

const props = withDefaults(defineProps<{ initialPlatform?: Platform }>(), {
  initialPlatform: 'Windows',
})
const emit = defineEmits<{ change: [platform: Platform] }>()
const platform = ref(props.initialPlatform)
watch(() => props.initialPlatform, value => {
  if (value !== platform.value) platform.value = value
})

const group = useId()
const icons = { Windows: mdiMicrosoftWindows, macOS: mdiApple, Linux: mdiLinux }
const macChip = ref<Architecture>('arm64')
const linuxChip = ref<Architecture>('x64')
const linuxFormats = computed(() => (['appimage', 'deb', 'rpm', 'pkg.tar.zst', 'zip'] as DownloadFormat[])
  .map(value => ({ value, label: t(`download.format.${value}` as MessageKey) })))
const linuxFormat = ref<DownloadFormat>('appimage')
const protocolAvailable = likelySupportsJimmclProtocol()
const release = ref<DownloadRelease | null>(null)
const loading = ref(true)
const errorCode = ref<string | null>(null)
const error = computed(() => errorCode.value ? t(`download.error.${errorCode.value}` as MessageKey) : '')
const cacheHint = computed(() => {
  if (!release.value) return undefined
  const date = new Date(release.value.cachedAt)
  const time = Number.isNaN(date.getTime()) ? release.value.cachedAt
    : new Intl.DateTimeFormat(locale.value, { hour: '2-digit', minute: '2-digit' }).format(date)
  return t('download.cacheHint', { time, minutes: Math.round(release.value.ttlSeconds / 60) })
})
let controller: AbortController | undefined
let requestId = 0

const file = computed<DownloadAsset | null>(() => {
  const assets = release.value?.assets ?? []
  if (platform.value === 'Windows') return assets.find(item => item.format === 'exe') ?? assets.find(item => item.format === 'msi') ?? null
  if (platform.value === 'macOS') return assets.find(item => item.arch === macChip.value && item.format === 'zip') ?? assets.find(item => item.format === 'dmg') ?? null
  return assets.find(item => item.arch === linuxChip.value && item.format === linuxFormat.value) ?? null
})

async function load(target = platform.value) {
  const id = ++requestId
  controller?.abort()
  controller = new AbortController()
  release.value = null
  errorCode.value = null
  loading.value = true
  try {
    const result = await fetchDownloadInfo(platformToOs(target), { signal: controller.signal })
    if (id === requestId && target === platform.value) release.value = result
  } catch (reason) {
    if (id !== requestId || (reason && typeof reason === 'object' && 'name' in reason && reason.name === 'AbortError')) return
    errorCode.value = reason instanceof DownloadInfoError ? reason.code : 'server'
  } finally {
    if (id === requestId && target === platform.value) loading.value = false
  }
}

watch(platform, (value, previous) => {
  if (value === previous) return
  emit('change', value)
  void load(value)
})
onMounted(() => { void load(platform.value) })
onBeforeUnmount(() => {
  requestId++
  controller?.abort()
})
</script>

<template>
  <div class="download-options">
    <div class="platforms" role="radiogroup" :aria-label="t('download.platformsLabel')">
      <label v-for="(icon, name) in icons" :key="name">
        <input v-model="platform" type="radio" :name="group" :value="name">
        <span>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="icon" /></svg>
          {{ name }}
        </span>
      </label>
    </div>

      <label v-if="platform === 'macOS'" class="choice">
        {{ t('download.chip') }}
        <select v-model="macChip">
          <option value="arm64">{{ t('download.appleChip') }}</option>
          <option value="x64">{{ t('download.intelChip') }}</option>
      </select>
    </label>
    <template v-if="platform === 'Linux'">
      <label class="choice">
        {{ t('download.arch') }}
        <select v-model="linuxChip">
          <option value="x64">x64（x86_64）</option>
          <option value="arm64">ARM64（aarch64）</option>
        </select>
      </label>
      <label class="choice">
        {{ t('download.format') }}
        <select v-model="linuxFormat">
          <option v-for="item in linuxFormats" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
      </label>
    </template>

    <p class="requirements">
      <template v-if="platform === 'Windows'">{{ t('download.reqWindows') }}</template>
      <template v-else-if="platform === 'macOS'">{{ t('download.reqMac') }}</template>
      <template v-else-if="file?.format === 'appimage'">{{ t('download.reqAppImage') }}</template>
      <template v-else>{{ t('download.reqLinux') }}</template>
    </p>

    <a v-if="file && release" class="primary" :href="file.downloadUrl" :download="file.name" aria-live="polite">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiDownloadOutline" /></svg>
      {{ t('download.downloading', { format: formatDownloadFormat(file.format), size: formatDownloadSize(file.size) }) }}
    </a>
    <div v-else-if="loading" class="primary is-loading" role="status" aria-live="polite">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiDownloadOutline" /></svg>
      {{ t('download.loading') }}
    </div>
    <div v-else class="primary is-unavailable" aria-disabled="true">{{ t('download.unavailable') }}</div>
    <p v-if="error" class="download-error" role="alert">
      <span>{{ error }}</span>
      <button type="button" @click="load(platform)">{{ t('download.retry') }}</button>
    </p>
    <div v-if="platform === 'Windows' && protocolAvailable" class="protocol-card">
      <div class="protocol-copy">
        <strong>{{ t('download.protocolHeading') }}</strong>
        <span>{{ t('download.protocolCopy') }}</span>
        <small>{{ t('download.protocolSmall') }}</small>
      </div>
      <ProtocolLink class="download-protocol" :href="protocolLinks.wake"
                    :label="t('download.protocolLabel')" :aria-label="t('download.protocolAria')" :notify="false" />
    </div>
    <div class="links">
      <span :title="cacheHint">{{ release?.version ?? t('download.latestFallback') }}</span>
      <RouterLink :to="{ name: 'download-log' }">{{ t('meta.downloadLog') }}</RouterLink>
      <a v-if="file?.checksumUrl" :href="file.checksumUrl" target="_blank" rel="noopener">SHA-256</a>
      <a href="https://gitcode.com/J1mmyGu0/JimmCL/releases" target="_blank" rel="noopener">
        {{ t('download.gitcode') }}
        <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiOpenInNew" /></svg>
      </a>
    </div>
  </div>
</template>

<style scoped>
.download-options {
  container-type: inline-size;
  display: grid;
  gap: 14px;
  color: #182c50;
  font-size: 14px;
  line-height: 1.5;
  text-align: left;
}

svg {
  width: 1.35em;
  height: 1.35em;
  fill: currentColor;
  flex: none;
}

.platforms {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 4px;
  border-radius: 12px;
  background: #f0f3fa;
}

.platforms label {
  position: relative;
  cursor: pointer;
}

.platforms input {
  position: absolute;
  opacity: 0;
}

.platforms span,
.primary,
.links a {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.platforms span {
  width: 100%;
  min-height: 42px;
  color: #50617e;
  border-radius: 9px;
}

.platforms :checked + span {
  color: #2b4bad;
  background: white;
  box-shadow: 0 1px 4px #182c501a;
  font-weight: 600;
}

.platforms input:focus-visible + span,
select:focus-visible,
a:focus-visible {
  outline: 2px solid #2b4bad;
  outline-offset: 2px;
}

.choice {
  display: grid;
  grid-template-columns: 3em minmax(0, 1fr);
  align-items: center;
}

select {
  min-width: 0;
  min-height: 42px;
  padding: 0 10px;
  border: 1px solid #ced7e9;
  border-radius: 9px;
  color: inherit;
  background: white;
  font: inherit;
  cursor: pointer;
}

.requirements {
  margin: 0;
  color: #50617e;
}

a {
  text-decoration: none;
  color: #2b4bad;
  padding: 0;
}

.primary {
  min-height: 48px;
  border-radius: 10px;
  background: #2b4bad;
  color: white;
  font-size: 16px;
  font-weight: 600;
}

a.primary:hover {
  background: #233e94;
}

.primary span {
  margin-left: 5px;
  font-size: 13px;
  font-weight: 400;
}
.primary.is-loading { background: #7188c5; cursor: progress; }
.primary.is-loading svg { animation: download-wait 1.1s ease-in-out infinite; }
.primary.is-unavailable { background: #9ba8bd; cursor: not-allowed; }
.download-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 9px;
  color: #963f3f;
  background: #fff0f0;
  font-size: 12.5px;
}
.download-error button {
  flex: none;
  color: #2b4bad;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
@keyframes download-wait {
  0%, 100% { transform: translateY(-1px); opacity: .72; }
  50% { transform: translateY(3px); opacity: 1; }
}
.protocol-card {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px 14px;
  padding: 12px 13px 12px 15px;
  border: 1px solid #d9e4f8;
  border-radius: 12px;
  background: linear-gradient(135deg, #f7f9ff, #edf3ff);
}
.protocol-copy { min-width: 0; }
.protocol-copy strong { display: block; color: #203c80; font-size: 14px; }
.protocol-copy span, .protocol-copy small { display: block; color: #50617e; }
.protocol-copy span { margin-top: 1px; font-size: 13px; }
.protocol-copy small { margin-top: 3px; font-size: 11.5px; line-height: 1.45; }
.protocol-card :deep(.download-protocol) {
  --accent: #2b4bad;
  --ink: #203c80;
  --tint: #e7efff;
  --sheet: white;
  border-color: #c7d7f5;
  background: white;
  box-shadow: 0 3px 10px #1a3e7a12;
}

.links {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  color: #50617e;
  font-size: 13px;
}

.links a {
  gap: 4px;
  min-height: 28px;
}

.links a:hover {
  background: transparent;
  text-decoration: underline;
}

.links svg {
  width: 1.1em;
  height: 1.1em;
}

@container (max-width: 330px) {
  .platforms span {
    flex-direction: column;
    gap: 2px;
    min-height: 56px;
    font-size: 13px;
  }
}
@container (max-width: 390px) {
  .protocol-card { grid-template-columns: minmax(0, 1fr); }
  .protocol-card :deep(.download-protocol) { justify-self: start; }
}
@media (max-height: 540px) {
  .protocol-card { padding: 8px 11px; }
  .protocol-copy small { display: none; }
}
@media (max-height: 475px) {
  .download-options { gap: 8px; }
  .protocol-card { padding: 6px 10px; }
}
</style>
