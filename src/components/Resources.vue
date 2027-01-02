<script setup lang="ts">
import { computed } from 'vue'
import { useSlides } from '@/useSlides'
import Photo from './Photo.vue'
import ProtocolLink from './ProtocolLink.vue'
import { likelySupportsJimmclProtocol, resourceProtocolUri, type ResourceProtocolKey } from '@/protocol'
import { t, type MessageKey } from '@/i18n'
import mods from '@/assets/launcher/mods.png'
import wardrobe from '@/assets/launcher/wardrobe.png'
import game from '@/assets/launcher/install.png'
import pack from '@/assets/launcher/pack.png'
import texture from '@/assets/launcher/resourcepack.png'
import shader from '@/assets/launcher/shader.png'
import world from '@/assets/launcher/world.png'
import data from '@/assets/launcher/datapack.png'
import plugin from '@/assets/launcher/plugin.png'

const categories: { key: ResourceProtocolKey; image: string; title: string; source: string; info: string }[] = [
  { key: 'game', image: game, title: '游戏本体', source: 'Minecraft', info: '选好版本后搭配 Fabric 或 NeoForge' },
  { key: 'mod', image: mods, title: 'Mod', source: 'Modrinth · CurseForge · 构筑者', info: '按游戏版本和加载器筛选模组' },
  { key: 'pack', image: pack, title: '整合包', source: 'Modrinth · CurseForge', info: '把一整套模组和配置装进独立的游戏版本' },
  { key: 'texture', image: texture, title: '资源包', source: 'Modrinth · CurseForge', info: '换上喜欢的方块纹理和界面图标' },
  { key: 'shader', image: shader, title: '光影包', source: 'Modrinth · CurseForge', info: '为水面和天空挑选新的光影效果' },
  { key: 'world', image: world, title: '世界', source: 'CurseForge', info: '在玩家分享的地图里开始冒险' },
  { key: 'data', image: data, title: '数据包', source: 'Modrinth · CurseForge', info: '给世界加入新的配方和玩法' },
  { key: 'plugin', image: plugin, title: '服务端插件', source: 'Modrinth · CurseForge', info: '为自己的服务器挑选适配的插件' },
  { key: 'skin', image: wardrobe, title: '皮肤', source: 'LittleSkin', info: '把喜欢的造型放进自己的衣柜' },
]
const { active, forward, enter, choose, step, hasStep } = useSlides(categories.length)
const localizedCategories = computed(() => categories.map(item => ({
  ...item,
  source: item.key === 'mod' ? t('resources.source.mod') : item.source,
  title: t(`resources.cat.${item.key}` as MessageKey),
  info: t(`resources.cat.${item.key}Info` as MessageKey),
})))
const chosen = computed(() => localizedCategories.value[active.value]!)
const protocolAvailable = likelySupportsJimmclProtocol()
const protocolHref = computed(() => resourceProtocolUri(chosen.value.key))
function select(key: string) {
  choose(categories.findIndex(item => item.key === key))
}
defineExpose({ select, enter, step, hasStep })
</script>

<template>
  <div class="content resource-content" :class="{ reverse: !forward }">
    <div class="headline enter">
      <h2 id="resources-title">{{ t('resources.title') }}</h2>
      <p>{{ t('resources.subtitle') }}</p>
    </div>
    <div class="showroom enter">
      <div class="catalog" role="group" :aria-label="t('resources.catalogLabel')" :style="{ '--index': active, '--count': categories.length }">
        <button v-for="(item, i) in localizedCategories" :key="item.key" :aria-pressed="active === i" @click="choose(i)">
          {{ item.title }}
        </button>
      </div>
      <div class="browser-shot">
        <Photo :key="chosen.key" :src="chosen.image" :alt="'JimmCL ' + chosen.title"
               :class="{ framed: chosen.image === mods || chosen.image === wardrobe }" />
      </div>
    </div>
    <div class="source enter" aria-live="polite">
      <div class="source-copy" :key="chosen.key">
        <span class="sr">{{ chosen.title }}</span>
        <strong>{{ chosen.source }}</strong>
        <p>{{ chosen.info }}</p>
      </div>
      <ProtocolLink v-if="protocolAvailable" class="resource-protocol" :href="protocolHref"
                    :aria-label="t('resources.openAria', { title: chosen.title })" />
    </div>
  </div>
</template>

<style scoped>
.resource-content { max-width: min(100%, clamp(510px, calc(139dvh - 330px), 945px)); }
.showroom { display: flex; flex-direction: row-reverse; align-items: center; gap: clamp(16px, 3vw, 40px); }
.browser-shot { width: 100%; min-width: 0; aspect-ratio: 900 / 596; }
.reverse { --entry: -14px; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
@keyframes show-resource {
  from { opacity: .25; transform: translateY(var(--entry, 14px)) scale(.985); }
}
.browser-shot .photo {
  display: block; width: 100%; border-radius: 8px; overflow: hidden;
  box-shadow: 0 9px 25px #0819321a; animation: show-resource .32s var(--easing);
  transition: box-shadow .35s ease;
}
.browser-shot .photo :deep(img) { transition: transform .55s var(--easing), filter .45s ease; }
.browser-shot .photo:is(:hover, :focus-visible) :deep(img) { transform: scale(1.028); filter: saturate(1.06); }
.browser-shot .photo:is(:hover, :focus-visible) { box-shadow: 0 16px 34px #0819322e; }
.browser-shot .framed :deep(img) { width: 102.37%; margin: -1.185%; }
.catalog { display: grid; flex: none; gap: var(--gap); --gap: clamp(2px, .48vh, 6px); position: relative; }
.catalog button {
  padding: .4em .9em; text-align: left; border-radius: 7px; color: var(--muted);
  font-size: clamp(14px, 1.1vw, 17px); transition: color .2s, background .2s, transform .22s var(--easing);
}
.catalog button:hover { color: var(--ink); }
.catalog button:not([aria-pressed=true]):hover { transform: translateX(3px); }
.catalog button[aria-pressed=true] { color: var(--accent); background: var(--tint); font-weight: 600; }
@media (min-width: 1051px) {
  .catalog::before {
    content: ''; position: absolute; inset: 0 0 auto; pointer-events: none;
    height: calc((100% + var(--gap)) / var(--count) - var(--gap));
    background: var(--tint); border-radius: 7px;
    transform: translateY(calc(var(--index) * (100% + var(--gap))));
    transition: transform .32s var(--easing);
  }
  .catalog button { position: relative; }
  .catalog button[aria-pressed=true] { background: transparent; }
}
.catalog button:focus-visible { outline-offset: -3px; outline-width: 2px; }
.source { display: flex; align-items: center; justify-content: space-between; gap: 18px; margin-top: clamp(14px, 2vh, 28px); min-height: 62px; padding-left: 6px; }
.source-copy { min-width: 0; animation: show-resource .35s var(--easing); }
.source :deep(.resource-protocol) { flex: none; }
.source strong { color: var(--accent); font-size: 17px; }
.source p { color: var(--muted); margin-top: 4px; }
@media (max-width: 1050px) {
  .showroom { flex-direction: column-reverse; gap: 12px; }
  .catalog { display: flex; justify-content: center; flex-wrap: wrap; gap: 4px; }
  .catalog button { padding: 5px 10px; }
  .browser-shot { max-width: max(43vw, min(68dvh, 640px)); }
  .resource-content { max-width: min(100%, 680px); }
}
@media (min-width: 761px) and (max-height: 700px) {
  .catalog { --gap: 1px; }
  .catalog button { padding-block: 4px; }
  .source { min-height: 50px; }
}
@media (max-width: 760px) {
  .browser-shot { max-width: 100%; }
  .source { margin-top: 16px; font-size: 14px; }
  .catalog { display: grid; grid-template-columns: repeat(3, 1fr); width: 100%; }
  .catalog button { text-align: center; font-size: 13px; padding: 5px 2px; }
  .source strong { font-size: 15px; }
}
@media (max-width: 760px) and (max-height: 715px) {
  .source { min-height: 52px; margin-top: 8px; font-size: 13px; }
  .catalog button { padding-block: 3px; }
  .catalog { gap: 1px; }
}
</style>
