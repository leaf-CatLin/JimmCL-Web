<script setup lang="ts">
import { t } from '@/i18n'
</script>

<template>
  <div class="about">
    <p>{{ t('about.introA') }}<a href="https://github.com/Meloong-Git/PCL">Plain Craft Launcher</a>{{ t('about.introB') }}</p>
    <p v-html="t('about.credits')"></p>
    <div class="link-line">
      <a href="https://github.com/J1mmyGu0/JimmCL">{{ t('about.launcherSource') }}</a>
      <a href="https://github.com/leaf-CatLin/JimmCL-Web">{{ t('about.websiteSource') }}</a>
      <a href="https://github.com/J1mmyGu0/JimmCL/issues">{{ t('about.feedback') }}</a>
    </div>
    <details>
      <summary>{{ t('about.wallpapers') }}</summary>
      <p>{{ t('about.wallpapersIntro') }}</p>
      <p v-html="t('about.wallpapersNote')"></p>
    </details>
  </div>
</template>

<style scoped>
summary { cursor: pointer; font-weight: 600; }
details p { font-size: 13px; margin-top: 8px; }
</style>
