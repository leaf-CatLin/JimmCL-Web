<script setup lang="ts">
import { mdiApple, mdiGithub, mdiLinux, mdiMicrosoftWindows, mdiUbuntu } from '@mdi/js'
const brands = {
  GitHub: mdiGithub, Windows: mdiMicrosoftWindows, macOS: mdiApple, Linux: mdiLinux,
  Ubuntu: mdiUbuntu,
}
// Original launcher paths from JimmCL desktop/Navigation/OriginalPaths.json
// (BtnTitleSelect0, BtnTitleSelect1, BtnTitleSelect4) and Social/FriendsHost.cs (FriendsGlyph).
const launcher = {
  // ItemLanguage, shared with ItemWorld in the desktop navigation.
  platforms: { viewBox: '0 0 24 24', d: 'M12,1 A11,11 0 1 0 12,23 A11,11 0 1 0 12,1 Z M12,3 A9,9 0 1 1 12,21 A9,9 0 1 1 12,3 Z M2,11 H22 V13 H2 Z M12,2 C5,6 5,18 12,22 L13,20 C8,16 8,8 13,4 Z M12,2 L11,4 C16,8 16,16 11,20 L12,22 C19,18 19,6 12,2 Z' },
  play: { viewBox: '27 25 150 150', d: 'M52.1,164.5c-1.4,0-3.1-0.5-4.2-1.3c-2.6-1.7-4-4.2-4-7V43.8c0-2.9,1.6-5.8,4.1-7c1.2-0.8,2.7-1.2,4.1-1.2c1.5,0,2.9,0.4,4.2,1.2L153.1,93c0,0,0.1,0,0.1,0.1c2.6,1.7,4,4.2,4,7c0,3-1.7,5.8-4.2,7.1l-96.8,56.2C55.1,164,53.5,164.5,52.1,164.5z M60.4,142.1l72.1-42.1L60.4,58.2V142.1z' },
  download: { viewBox: '0 0 1024 1024', d: 'M955 610h-59c-15 0-29 13-29 29v196c0 15-13 29-29 29h-649c-15 0-29-13-29-29v-196c0-15-13-29-29-29h-59c-15 0-29 13-29 29V905c0 43 35 78 78 78h787c43 0 78-35 78-78V640c0-15-13-29-29-29zM492 740c11 11 29 11 41 0l265-265c11-11 11-29 0-41l-41-41c-11-11-29-11-41 0l-110 110c-11 11-33 3-33-13V68C571 53 555 39 541 39h-59c-15 0-29 13-29 29v417c0 17-21 25-33 13l-110-110c-11-11-29-11-41 0L226 433c-11 11-11 29 0 41L492 740z' },
  cards: { viewBox: '-46 -46 1116 1116', d: 'M364 0h-273C40 0 0 40 0 91v273C0 414 40 455 91 455h273C414 455 455 414 455 364V91C455 40 414 0 364 0zM341 341H113V113h227v227zM933 0h-273C609 0 568 40 568 91v273c0 50 40 91 91 91h273C983 455 1024 414 1024 364V91c0-50-40-91-90-91zM910 341h-227V113h227v227zM364 568h-273C40 568 0 609 0 659v273c0 50 40 91 91 91h273C414 1024 455 983 455 932v-273C455 609 414 568 364 568zM341 910H113v-227h227v227zM933 568h-273c-50 0-91 40-91 91v273c0 50 40 91 91 91h273c50 0 90-40 90-91v-273c0-50-40-90-90-90zM910 910h-227v-227h227v227z' },
  users: { viewBox: '0 0 24 24', d: 'M9 2a5 5 0 1 0 0 10a5 5 0 1 0 0 -10Z M9 4.2a2.8 2.8 0 1 1 0 5.6a2.8 2.8 0 1 1 0 -5.6Z M1 21v-1a6 6 0 0 1 6 -6h4a6 6 0 0 1 6 6v1a1.1 1.1 0 0 1 -2.2 0v-1a3.8 3.8 0 0 0 -3.8 -3.8H7a3.8 3.8 0 0 0 -3.8 3.8v1a1.1 1.1 0 0 1 -2.2 0Z M16 3a1.1 1.1 0 0 0 -.2 2.2a2.6 2.6 0 0 1 0 5.1a1.1 1.1 0 0 0 .2 2.2A4.8 4.8 0 0 0 16 3Z M18.5 14.3a1.1 1.1 0 0 0 -.6 2.1a3.9 3.9 0 0 1 2.9 3.8v.8a1.1 1.1 0 0 0 2.2 0v-.8a6.1 6.1 0 0 0 -4.5 -5.9Z' },
}
const lines = {
  box: 'm12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5',
  heart: 'M20 5.5a5.5 5.5 0 0 0-8 .3 5.5 5.5 0 0 0-8-.3C-.5 10 5 15.5 12 21c7-5.5 12.5-11 8-15.5z',
  close: 'M5 5l14 14M19 5 5 19',
  next: 'm9 6 6 6-6 6',
  down: 'm5 9 7 7 7-7',
  external: 'M7 17 18 6M7 6h11v11',
  plus: 'M12 4v16M4 12h16',
  menu: 'M4 6h16M4 12h16M4 18h16',
  edit: 'm15 5 4 4M4 16 17 3q1-1 2 0l2 2q1 1 0 2L8 20l-5 1z',
  chat: 'M20 15a3 3 0 0 1-3 3h-6l-6 4v-4a3 3 0 0 1-2-3V7a3 3 0 0 1 3-3h11a3 3 0 0 1 3 3zM7 9h9M7 13h6',
  star: 'm12 2 3.1 6.4 7 1-5 5 1.2 7L12 18l-6.3 3.4 1.2-7-5-5 7-1z',
  up: 'M12 20V4m-7 7 7-7 7 7',
  check: 'm4 12 5 5L20 6',
  mouse: 'M4.5 9a7.5 7.5 0 0 1 15 0v6a7.5 7.5 0 0 1-15 0zM12 6v4',
}
defineProps<{name: keyof typeof launcher | keyof typeof lines | keyof typeof brands}>()
</script>

<template>
  <svg aria-hidden="true" class="icon" :viewBox="name in launcher ? launcher[name as keyof typeof launcher].viewBox : '0 0 24 24'">
    <path v-if="name in launcher" :d="launcher[name as keyof typeof launcher].d" fill="currentColor"
          :fill-rule="name === 'platforms' ? 'nonzero' : 'evenodd'" />
    <path v-else-if="name in brands" :d="brands[name as keyof typeof brands]" fill="currentColor" />
    <path v-else :d="lines[name as keyof typeof lines]" fill="none" stroke="currentColor"
          stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" />
  </svg>
</template>
