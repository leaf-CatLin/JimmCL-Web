<script setup lang="ts">
import { detectPlatform } from '@/downloads'
import { t } from '@/i18n'

const downloadOs = detectPlatform()
</script>

<template>
  <div class="about">
    <p>{{ t('tutorial.choosePrefix') }}<RouterLink :to="{ name: 'download', query: { os: downloadOs } }">{{ t('tutorial.chooseLink') }}</RouterLink>{{ t('tutorial.chooseSuffix') }}</p>
    <p v-html="t('tutorial.open')"></p>
    <p v-html="t('tutorial.cards')"></p>
    <p v-html="t('tutorial.protocol')"></p>
    <a href="https://github.com/J1mmyGu0/JimmCL/blob/main/README.zh-CN.md" target="_blank" rel="noopener">{{ t('tutorial.help') }}</a>
  </div>
</template>
