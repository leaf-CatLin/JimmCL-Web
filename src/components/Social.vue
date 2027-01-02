<script setup lang="ts">
import { computed, ref } from 'vue'
import Photo from './Photo.vue'
import ProtocolLink from './ProtocolLink.vue'
import { likelySupportsJimmclProtocol, protocolLinks } from '@/protocol'
import { t, type MessageKey } from '@/i18n'
import group from '@/assets/launcher/group.png'
import members from '@/assets/launcher/buddies.png'
import chat from '@/assets/launcher/chat.png'

const view = ref<'private' | 'friends'>('private')
const protocolAvailable = likelySupportsJimmclProtocol()
const views = computed(() => [
  { id: 'private' as const, label: t('social.view.private') },
  { id: 'friends' as const, label: t('social.view.friends') },
])
const viewLabel = computed(() => t(`social.view.${view.value}` as MessageKey))
</script>

<template>
  <div class="content social">
    <div class="headline enter">
      <h2 id="social-title">{{ t('social.title') }}</h2>
      <p>{{ t('social.subtitle') }}</p>
    </div>
    <div class="examples">
      <Photo class="group enter" :src="group" :alt="t('social.groupAlt')" />
      <Photo class="chat enter" :key="view" :src="view === 'private' ? chat : members" :alt="'JimmCL ' + viewLabel" />
    </div>
    <div class="social-footer enter">
      <a href="https://www.radmin-lan.cn/" class="service" target="_blank" rel="noopener">
        <img alt="" src="../assets/radmin.png">
        <span>{{ t('social.serviceName') }} <small>{{ t('social.serviceHint') }}</small></span>
      </a>
      <div class="social-controls">
        <ProtocolLink v-if="protocolAvailable" class="social-protocol" :href="protocolLinks.friends"
                      :label="t('social.openLabel')" :aria-label="t('social.openAria')" />
        <div class="views" role="group" :aria-label="t('social.viewsLabel')">
          <button v-for="item in views" :key="item.id" :aria-pressed="view === item.id" @click="view = item.id">
            {{ item.label }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.social { max-width: clamp(530px, calc(178dvh - 600px), 920px); }
.examples { position: relative; padding-bottom: 4.5%; }
.examples .photo {
  display: block; box-shadow: 0 12px 32px #08193224; border-radius: 8px;
  transition: transform .38s var(--spring), box-shadow .38s ease;
}
@media (hover: hover) {
  .examples .photo:hover { transform: translateY(-5px) rotate(-.6deg); box-shadow: 0 20px 42px #08193238; }
  .examples .chat:hover { transform: translateY(-5px) rotate(1deg); box-shadow: 0 20px 44px #10244548; }
}
.group { width: 79%; --slide-x: -35px; --slide-y: 8px; --order: 1; }
.chat { position: absolute; width: 32%; right: 0; bottom: 0; --slide-x: 34px; --slide-y: 22px; }
.examples .chat { --order: 4; box-shadow: 0 10px 36px #10244536; }
.social-footer, .service, .views { display: flex; align-items: center; gap: 12px; }
.social-footer { justify-content: space-between; margin-top: 25px; flex-wrap: wrap; --order: 6; }
.social-controls { display: flex; align-items: center; justify-content: flex-end; flex-wrap: wrap; gap: 8px; max-width: 100%; }
.social-controls :deep(.social-protocol) { flex: none; padding-right: 11px; }
.social-controls :deep(.social-protocol .protocol-arrow) { display: none; }
.service { color: var(--ink); font-weight: 600; transition: color .25s ease; }
.service:hover { color: var(--accent); }
.service img { width: 35px; transition: transform .35s var(--spring); }
.service:hover img { transform: rotate(-9deg) scale(1.12); }
.service small { display: block; margin-top: 2px; font-weight: 400; font-size: 13px; color: var(--muted); }
.views { gap: 3px; background: var(--sheet); border: 1px solid var(--line); padding: 3px; border-radius: 10px; }
.views button {
  font-size: 14px; border-radius: 7px; padding: 6px 13px; color: var(--muted);
  transition: color .25s ease, background-color .25s ease, transform .22s var(--spring);
}
.views button:not([aria-pressed=true]):hover { color: var(--ink); background: var(--tint); }
.views button:active { transform: scale(.94); }
.views button[aria-pressed=true] { color: var(--accent); background: var(--tint); font-weight: 600; animation: view-pick .32s var(--spring); }
@keyframes view-pick {
  from { transform: scale(.9); opacity: .55; }
}
@media (max-width: 550px) {
  .examples { padding-bottom: 19%; }
  .group { width: 94%; }
  .chat { width: 41%; }
  .social-footer { flex-direction: column-reverse; gap: 23px; margin-top: 18px; }
  .service { font-size: 14px; }
  .service img { width: 30px; }
}
@media (max-width: 550px) and (max-height: 715px) {
  .examples { padding-bottom: 9%; }
  .group { width: 83%; }
  .chat { width: 36%; }
  .social-footer { gap: 12px; margin-top: 10px; }
}
</style>
