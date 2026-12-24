<script setup lang="ts">
import { computed } from 'vue'
import {
  mdiGithub,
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

const themeOptions = {
  Auto: { icon: mdiThemeLightDark, label: '跟随系统', nextLabel: '亮色' },
  Light: { icon: mdiWeatherSunny, label: '亮色', nextLabel: '暗色' },
  Dark: { icon: mdiWeatherNight, label: '暗色', nextLabel: '跟随系统' },
} as const satisfies Record<ThemeMode, { icon: string; label: string; nextLabel: string }>

const currentTheme = computed(() => themeOptions[props.themeMode])
</script>

<template>
  <header theme-mode="">
    <div id="header-logo">
      <img alt="PCL-prefix" id="header-logo-PCL-prefix" src="../assets/PCL-prefix.svg">
      <img alt="logo" id="header-logo-logo" src="../assets/JimmCL.svg">
    </div>

    <div id="header-menu">
      <div class="header-menu backgruond-Change">
        <a href="/about">
          关于
        </a>
      </div>
      <div class="header-menu backgruond-Change">
        <a href="/tutorial">
          教程
        </a>
      </div>
    </div>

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
  </header>
</template>

<style scoped>
header {
  width: 100%;
  height: 70px;
  background: var(--color-header-background);
  display: flex;
  align-items: center;
}

#header-logo {
  margin: 20px;
  height: 30px;
  display: flex;
  min-width: 260px;
}

#header-logo:hover{
  #header-logo-PCL-prefix{
    width: 80px;
  }
}

#header-logo-logo{
  height: inherit;
  margin-right: 20px;
}

#header-logo-PCL-prefix{
  height: inherit;
  margin-left: 20px;
  width: 0;
  transition: all 0.3s ease;
}

#header-menu{
  display: flex;
}

.header-menu{
  margin-top: 0;
}

.header-menu a{
  font-size: 40px;
  margin-left: 10px;
}
.header-menu a:hover{
  background: transparent;
  border-bottom: 1px solid #203981;
}

#header-tools-buttons {
  height: 100%;
  margin-left: auto;
  padding: 0 24px 0 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.header-tools-button {
  width: 40px;
  height: 40px;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  cursor: pointer;
  color: rgb(255 255 255 / 0.86);
  background-color: rgb(255 255 255 / 0.09);
  border: 1px solid rgb(255 255 255 / 0.16);
  border-radius: 12px;
  box-shadow: 0 2px 8px rgb(10 20 50 / 0.14);
  transition:
    color 0.2s ease,
    background-color 0.2s ease,
    border-color 0.2s ease,
    box-shadow 0.2s ease,
    transform 0.2s ease;
}

.header-tools-button:hover {
  color: #fff;
  background-color: rgb(255 255 255 / 0.2);
  border-color: rgb(255 255 255 / 0.36);
  box-shadow: 0 4px 12px rgb(10 20 50 / 0.24);
  transform: translateY(-1px);
}

.header-tools-button:active {
  transform: translateY(0) scale(0.95);
}

.header-tools-button:focus-visible {
  outline: 2px solid #fff;
  outline-offset: 3px;
  background-color: rgb(255 255 255 / 0.2);
}

.header-tools-icon {
  display: block;
  width: 22px;
  height: 22px;
  transition: transform 0.2s ease;
}

.header-tools-button:hover .header-tools-icon {
  transform: scale(1.08);
}

@media (max-width: 700px) {
  #header-logo {
    min-width: 0;
    height: 28px;
    margin: 0 0 0 16px;
  }

  #header-logo-PCL-prefix {
    display: none;
  }

  #header-logo-logo {
    margin-right: 0;
  }

  .header-menu a {
    font-size: 18px;
    line-height: 1;
    margin-left: 0;
    padding: 6px 5px;
    white-space: nowrap;
  }

  #header-tools-buttons {
    gap: 4px;
    padding: 0 10px 0 6px;
  }

  .header-tools-button {
    width: 32px;
    height: 32px;
    border-radius: 9px;
  }

  .header-tools-icon {
    width: 18px;
    height: 18px;
  }
}

@media (max-width: 360px) {
  #header-logo {
    height: 26px;
    margin-left: 12px;
  }

  .header-menu a {
    font-size: 18px;
    padding: 6px;
  }

  #header-tools-buttons {
    gap: 4px;
    padding: 0 8px 0 5px;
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

@media (max-width: 350px) {
  #header-logo {
    height: 24px;
    margin-left: 10px;
  }

  .header-menu a {
    font-size: 16px;
    padding: 4px 5px;
  }

  #header-tools-buttons {
    padding: 0 8px 0 5px;
  }

  .header-tools-button {
    width: 28px;
    height: 28px;
    border-radius: 8px;
  }

  .header-tools-icon {
    width: 16px;
    height: 16px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .header-tools-button,
  .header-tools-icon {
    transition: none;
  }
}
</style>
