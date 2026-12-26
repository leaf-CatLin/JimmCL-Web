<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import {
  mdiBookOpenPageVariantOutline,
  mdiDownloadOutline,
  mdiGithub,
  mdiHomeOutline,
  mdiInformationOutline,
  mdiThemeLightDark,
  mdiWeatherNight,
  mdiWeatherSunny,
} from '@mdi/js'

type ThemeMode = 'Auto' | 'Light' | 'Dark'

const props = defineProps<{
  themeMode: ThemeMode
}>()

const emit = defineEmits<{
  cycleTheme: []
}>()

const repoLinks = [
  {
    href: 'https://github.com/leaf-CatLin/JimmCL-Web',
    title: '网页仓库',
  },
  {
    href: 'https://github.com/J1mmyGu0/JimmCL',
    title: 'PCL-JimmCL仓库',
  },
]

const navLinks = [
  { to: '/', label: '首页', icon: mdiHomeOutline },
  { to: '/about', label: '关于', icon: mdiInformationOutline },
  { to: '/tutorial', label: '教程', icon: mdiBookOpenPageVariantOutline },
  { to: '/download', label: '下载', icon: mdiDownloadOutline },
]

const themeOptions = {
  Auto: { icon: mdiThemeLightDark, label: '跟随系统', nextLabel: '亮色' },
  Light: { icon: mdiWeatherSunny, label: '亮色', nextLabel: '暗色' },
  Dark: { icon: mdiWeatherNight, label: '暗色', nextLabel: '跟随系统' },
} as const satisfies Record<ThemeMode, { icon: string; label: string; nextLabel: string }>

const currentTheme = computed(() => themeOptions[props.themeMode])
</script>

<template>
  <header>
    <div class="header-inner">
      <div id="header-logo">
        <RouterLink id="header-logo-a" to="/" aria-label="JimmCL 首页">
          <img alt="" id="header-logo-PCL-prefix" src="../assets/PCL-prefix.svg">
          <img alt="JimmCL" id="header-logo-logo" src="../assets/JimmCL.svg">
        </RouterLink>
      </div>

      <nav id="header-menu" aria-label="主导航">
        <RouterLink
          v-for="link in navLinks"
          :key="link.to"
          class="header-nav-link"
          :to="link.to"
          :aria-label="link.label"
          :title="link.label"
        >
          <svg class="header-nav-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path :d="link.icon" fill="currentColor" />
          </svg>
          <span class="header-nav-label">
            <span class="header-nav-label-text">{{ link.label }}</span>
          </span>
        </RouterLink>
      </nav>

      <div id="header-tools-buttons">
        <a
          v-for="link in repoLinks"
          :key="link.href"
          class="header-tools-button"
          :href="link.href"
          :title="link.title"
          :aria-label="`${link.title}（在新标签页打开）`"
          target="_blank"
          rel="noopener noreferrer"
        >
          <svg class="header-tools-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path :d="mdiGithub" fill="currentColor" />
          </svg>
        </a>
        <button
          type="button"
          class="header-tools-button"
          :title="`主题：${currentTheme.label}（点击切换为${currentTheme.nextLabel}）`"
          :aria-label="`当前主题：${currentTheme.label}，点击切换为${currentTheme.nextLabel}`"
          @click="emit('cycleTheme')"
        >
          <svg class="header-tools-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path :d="currentTheme.icon" fill="currentColor" />
          </svg>
        </button>
      </div>
    </div>
  </header>
</template>

<style scoped>
header {
  position: sticky;
  display: flex;
  top: 0;
  z-index: 30;
  width: 100%;
  height: 72px;
  background-color: var(--color-header-background);
  background-image: linear-gradient(180deg, rgb(255 255 255 / 0.10), rgb(255 255 255 / 0.02));
  -webkit-backdrop-filter: blur(18px) saturate(135%);
  backdrop-filter: blur(18px) saturate(135%);
  box-shadow:
    inset 0 -1px 0 rgb(255 255 255 / 0.10),
    0 8px 24px rgb(8 15 45 / 0.18);
}

header::after {
  content: '';
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent,
    rgb(255 255 255 / 0.34) 22%,
    rgb(255 255 255 / 0.34) 78%,
    transparent
  );
  pointer-events: none;
}

.header-inner {
  width: 100%;
  max-width: 1280px;
  height: 100%;
  margin: 0 auto;
  padding: 0 32px;
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  column-gap: 16px;
}

/* 品牌区：默认显示 JimmCL，悬停后在左侧展开 PCL- 前缀 */
#header-logo {
  justify-self: start;
  display: flex;
  align-items: center;
  min-width: 240px;
  height: 30px;
  flex-shrink: 0;
}

#header-logo-a {
  display: inline-flex;
  align-items: center;
  height: 30px;
  padding: 0;
  border-radius: 8px;
  background: transparent !important;
}

#header-logo-logo {
  display: block;
  height: 100%;
  width: auto;
  flex-shrink: 0;
}

#header-logo-PCL-prefix {
  display: block;
  height: 100%;
  width: 89px;
  margin-right: -89px;
  opacity: 0;
  clip-path: inset(0 100% 0 0);
  flex-shrink: 0;
  transition:
    margin-right 0.42s cubic-bezier(0.22, 1, 0.36, 1),
    clip-path 0.42s cubic-bezier(0.22, 1, 0.36, 1),
    opacity 0.2s ease;
}

#header-logo:hover #header-logo-PCL-prefix,
#header-logo-a:focus-visible #header-logo-PCL-prefix {
  margin-right: 10px;
  opacity: 1;
  clip-path: inset(0 0 0 0);
}

#header-logo-a:focus-visible {
  outline: 2px solid rgb(255 255 255 / 0.85);
  outline-offset: 6px;
}

/* 居中导航：一个轻量的分段胶囊 */
#header-menu {
  justify-self: center;
  display: flex;
  align-items: center;
  gap: 6px;
  height: 60px;
  padding: 6px;
  border: 1px solid rgb(255 255 255 / 0);
  border-radius: 16px;
  background-color: rgb(255 255 255 / 0);
  box-shadow:
    inset 0 1px 0 rgb(255 255 255 / 0),
    0 4px 14px rgb(8 15 45 / 0);
  flex-shrink: 0;
}

.header-nav-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  height: 46px;
  padding: 0 15px;
  border-radius: 12px;
  color: rgb(255 255 255 / 0.76);
  font-size: 18px;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  transition:
    color 0.3s ease,
    background-color 0.3s ease,
    box-shadow 0.3s ease,
    gap 0.3s ease;
}

.header-nav-icon {
  display: block;
  width: 22px;
  height: 22px;
  flex-shrink: 0;
  transition: transform 0.3s ease;
}

.header-nav-label {
  display: grid;
  grid-template-columns: 0fr;
  align-items: center;
  opacity: 0;
  pointer-events: none;
  transition:
    grid-template-columns 0.3s ease,
    opacity 0.3s ease;
}

.header-nav-label-text {
  min-width: 0;
  overflow: hidden;
  white-space: nowrap;
}

.header-nav-link:hover {
  color: #fff;
  background-color: rgb(255 255 255 / 0.09);
}

.header-nav-link:hover,
.header-nav-link:focus-visible {
  gap: 8px;
}

.header-nav-link:hover .header-nav-label,
.header-nav-link:focus-visible .header-nav-label {
  grid-template-columns: 1fr;
  opacity: 1;
}

.header-nav-link:hover .header-nav-icon,
.header-nav-link.router-link-active .header-nav-icon {
  transform: scale(1.06);
}

.header-nav-link:focus-visible {
  color: #fff;
  background-color: rgb(255 255 255 / 0.09);
  outline: 2px solid rgb(255 255 255 / 0.85);
  outline-offset: 2px;
}

.header-nav-link.router-link-active {
  color: var(--color-header-background);
  background-color: rgb(255 255 255);
  box-shadow:
    inset 0 1px 0 rgb(255 255 255 / 0.12),
    0 2px 6px rgb(8 15 45 / 0.14);
}


/* 右侧工具区：与导航同一套圆角和半透明质感 */
#header-tools-buttons {
  justify-self: end;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.header-tools-button {
  width: 38px;
  height: 38px;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  cursor: pointer;
  color: rgb(255 255 255 / 0.78);
  background-color: rgb(255 255 255 / 0.07);
  border: 1px solid rgb(255 255 255 / 0.13);
  border-radius: 11px;
  box-shadow: inset 0 1px 0 rgb(255 255 255 / 0.06);
  transition:
    color 0.2s ease,
    background-color 0.2s ease,
    border-color 0.2s ease,
    box-shadow 0.2s ease,
    transform 0.2s ease;
}

.header-tools-button:hover {
  color: #fff;
  background-color: rgb(255 255 255 / 0.16);
  border-color: rgb(255 255 255 / 0.28);
  box-shadow:
    inset 0 1px 0 rgb(255 255 255 / 0.10),
    0 6px 16px rgb(8 15 45 / 0.22);
  transform: translateY(-1px);
}

.header-tools-button:active {
  transform: translateY(0) scale(0.95);
}

.header-tools-button:focus-visible {
  outline: 2px solid rgb(255 255 255 / 0.9);
  outline-offset: 2px;
  background-color: rgb(255 255 255 / 0.16);
}

.header-tools-icon {
  display: block;
  width: 20px;
  height: 20px;
  transition: transform 0.2s ease;
}

.header-tools-button:hover .header-tools-icon {
  transform: scale(1.08);
}

/* 平板：取消桌面三栏居中，导航在 Logo 与工具之间自动居中 */
@media (max-width: 899px) {
  header {
    height: 68px;
  }

  .header-inner {
    display: flex;
    align-items: center;
    column-gap: 0;
  }

  #header-logo {
    justify-self: auto;
    min-width: 0;
    height: 28px;
  }

  #header-logo-a {
    height: 28px;
  }

  #header-logo-PCL-prefix {
    display: none;
  }

  #header-menu {
    justify-self: auto;
    margin-inline: auto;
  }

  #header-tools-buttons {
    justify-self: auto;
    gap: 6px;
  }

  .header-tools-button {
    width: 34px;
    height: 34px;
    border-radius: 10px;
  }

  .header-tools-icon {
    width: 19px;
    height: 19px;
  }
}

/* 手机：保留导航图标，隐藏文字但保留 title / aria-label */
@media (max-width: 620px) {
  header {
    height: 64px;
  }

  .header-inner {
    padding: 0 16px;
  }

  #header-logo {
    height: 26px;
  }

  #header-logo-a {
    height: 26px;
  }

  .header-nav-label {
    display: none;
  }

  #header-menu {
    height: 40px;
    padding: 3px;
    gap: 2px;
    border-radius: 13px;
  }

  .header-nav-link {
    width: 32px;
    height: 32px;
    padding: 0;
    gap: 0;
    border-radius: 10px;
    font-size: 14px;
  }

  .header-nav-icon {
    width: 19px;
    height: 19px;
  }

  .header-tools-button {
    width: 32px;
    height: 32px;
  }

  .header-tools-icon {
    width: 18px;
    height: 18px;
  }
}

@media (max-width: 420px) {
  #header-logo {
    height: 24px;
  }

  #header-logo-a {
    height: 24px;
  }

  #header-menu {
    height: 38px;
    border-radius: 12px;
  }

  .header-nav-link {
    width: 30px;
    height: 30px;
    border-radius: 9px;
  }

  .header-nav-icon {
    width: 18px;
    height: 18px;
  }

  #header-tools-buttons {
    gap: 6px;
  }

  .header-tools-button {
    width: 30px;
    height: 30px;
    border-radius: 9px;
  }

  .header-tools-icon {
    width: 17px;
    height: 17px;
  }
}

@media (max-width: 390px) {
  header {
    height: 60px;
  }

  .header-inner {
    padding: 0 10px;
  }

  #header-logo {
    height: 22px;
  }

  #header-logo-a {
    height: 22px;
  }

  #header-menu {
    height: 36px;
    border-radius: 11px;
  }

  .header-nav-link {
    width: 28px;
    height: 28px;
    border-radius: 9px;
  }

  .header-nav-icon {
    width: 17px;
    height: 17px;
  }

  #header-tools-buttons {
    gap: 5px;
  }

  .header-tools-button {
    width: 27px;
    height: 27px;
    border-radius: 9px;
  }

  .header-tools-icon {
    width: 16px;
    height: 16px;
  }
}

@media (max-width: 360px) {
  .header-inner {
    padding: 0 8px;
  }

  #header-logo {
    height: 20px;
  }

  #header-logo-a {
    height: 20px;
  }

  #header-menu {
    height: 35px;
    gap: 1px;
    border-radius: 11px;
  }

  .header-nav-link {
    width: 27px;
    height: 27px;
    border-radius: 8px;
  }

  #header-tools-buttons {
    gap: 4px;
  }

  .header-tools-button {
    width: 25px;
    height: 25px;
    border-radius: 8px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .header-tools-button,
  .header-tools-icon {
    transition: none;
  }
}
</style>
