<script setup lang="ts">
import { computed, ref, useId, watch } from 'vue'
import { mdiApple, mdiDownloadOutline, mdiLinux, mdiMicrosoftWindows, mdiOpenInNew } from '@mdi/js'
import { linux, macOS, releaseTag, windows, type Architecture, type Platform } from '../downloads'
import ProtocolLink from './ProtocolLink.vue'
import { likelySupportsJimmclProtocol, protocolLinks } from '@/protocol'

const props = withDefaults(defineProps<{ initialPlatform?: Platform }>(), {
  initialPlatform: 'Windows',
})
const platform = ref(props.initialPlatform)
watch(() => props.initialPlatform, value => { platform.value = value })

const group = useId()
const icons = { Windows: mdiMicrosoftWindows, macOS: mdiApple, Linux: mdiLinux }
const macChip = ref<Architecture>('arm64')
const linuxChip = ref<Architecture>('x64')
const linuxFormat = ref<keyof typeof linux>('单文件 · AppImage')
const protocolAvailable = likelySupportsJimmclProtocol()

const file = computed(() => {
  if (platform.value === 'macOS') return macOS[macChip.value]
  if (platform.value === 'Linux') return linux[linuxFormat.value][linuxChip.value]
  return windows
})
</script>

<template>
  <div class="download-options">
    <div class="platforms" role="radiogroup" aria-label="操作系统">
      <label v-for="(icon, name) in icons" :key="name">
        <input v-model="platform" type="radio" :name="group" :value="name">
        <span>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="icon" /></svg>
          {{ name }}
        </span>
      </label>
    </div>

    <label v-if="platform === 'macOS'" class="choice">
      芯片
      <select v-model="macChip">
        <option value="arm64">Apple 芯片</option>
        <option value="x64">Intel 处理器</option>
      </select>
    </label>
    <template v-if="platform === 'Linux'">
      <label class="choice">
        架构
        <select v-model="linuxChip">
          <option value="x64">x64（x86_64）</option>
          <option value="arm64">ARM64（aarch64）</option>
        </select>
      </label>
      <label class="choice">
        格式
        <select v-model="linuxFormat">
          <option v-for="(_, label) in linux" :key="label" :value="label">{{ label }}</option>
        </select>
      </label>
    </template>

    <p class="requirements">
      <template v-if="platform === 'Windows'">Windows x64 · 需要 .NET 10</template>
      <template v-else-if="platform === 'macOS'">应用尚未通过 Apple 公证</template>
      <template v-else-if="file.format === 'AppImage'">运行前请在文件属性里允许执行</template>
      <template v-else>已包含 .NET 10 运行时</template>
    </p>

    <a class="primary" :href="file.url" aria-live="polite">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiDownloadOutline" /></svg>
      下载 {{ file.format }}
      <span>{{ file.size }}</span>
    </a>
    <div v-if="platform === 'Windows' && protocolAvailable" class="protocol-card">
      <div class="protocol-copy">
        <strong>已经安装过了？</strong>
        <span>无需重新下载，直接唤醒已安装的 JimmCL。</span>
        <small>需先正常运行过一次 Windows 版；若浏览器询问，请允许打开。</small>
      </div>
      <ProtocolLink class="download-protocol" :href="protocolLinks.wake"
                    label="打开 JimmCL" aria-label="打开已安装的 Windows 版 JimmCL" :notify="false" />
    </div>
    <div class="links">
      <span>{{ releaseTag }}</span>
      <a :href="file.checksumUrl" target="_blank" rel="noopener">SHA-256</a>
      <a href="https://gitcode.com/J1mmyGu0/JimmCL/releases" target="_blank" rel="noopener">
        GitCode 下载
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

.primary:hover {
  background: #233e94;
}

.primary span {
  margin-left: 5px;
  font-size: 13px;
  font-weight: 400;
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
