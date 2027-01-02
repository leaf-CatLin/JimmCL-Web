<script setup lang="ts">
import { computed } from 'vue'
import Icon from './Icon.vue'
import LanguageToggle from './LanguageToggle.vue'
import ThemeToggle from './ThemeToggle.vue'
import { locale, t } from '@/i18n'

const pages = computed(() => [
  { name: t('header.overview'), icon: 'play' },
  { name: t('header.platforms'), icon: 'platforms' },
  { name: t('header.cards'), icon: 'cards' },
  { name: t('header.resources'), icon: 'download' },
  { name: t('header.social'), icon: 'users' },
] as const)
defineProps<{ current: number }>()
const emit = defineEmits<{ navigate: [index: number], support: [] }>()

// JimmCL desktop/Navigation/TitleSnow.cs uses four 896 × 96 repeating layers.
// Rasterise each tile once, then let CSS move the layers independently.
let seed = 42
function random() {
  seed = (seed * 16807) % 2147483647
  return seed / 2147483647
}
function snow(count: number, radius: number, alpha: number, fall: number, drift: number, sway: number) {
  const dots = Array.from({ length: count }, () => {
    const r = radius * (.75 + random() * .5)
    const x = r + random() * (896 - 2 * r)
    const y = r + random() * (96 - 2 * r)
    return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(2)}"/>`
  })
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="896" height="96" fill="white">${dots.join('')}</svg>`
  return {
    backgroundImage: `url("data:image/svg+xml,${encodeURIComponent(svg)}")`,
    '--alpha': alpha / 255, '--fall': `${fall}s`, '--drift': `${drift}px`, '--sway': `${sway}s`,
  }
}
const layers = [
  snow(128, .55, 48, 15.9, 2.5, 3.8),
  snow(94, .72, 68, 10.2, -3.5, 2.7),
  snow(64, .92, 88, 7.4, 4, 3.2),
  snow(32, 1.2, 115, 5.3, 5.5, 2.3),
]
</script>

<template>
  <header class="topbar" :class="{ 'is-en': locale === 'en' }">
    <div aria-hidden="true" class="snow">
      <i v-for="(layer, i) in layers" :key="i" :style="layer" />
    </div>
    <button class="wordmark" :aria-label="t('header.homeLabel')" @click="emit('navigate', 0)">
      <span class="brand-art" aria-hidden="true">
        <img class="prefix" alt="" src="../assets/PCL-prefix.svg" />
        <img alt="JimmCL" src="../assets/JimmCL.svg" />
      </span>
    </button>
    <nav :aria-label="t('header.navLabel')">
      <button v-for="(page, index) in pages" :key="page.name" type="button" :aria-label="page.name"
              :aria-current="index === current ? 'location' : undefined"
              :class="{ active: index === current }"
              @click="emit('navigate', index)">
        <Icon :name="page.icon" /><span class="caption">{{ page.name }}</span>
      </button>
    </nav>
    <div class="actions">
      <a href="https://github.com/J1mmyGu0/JimmCL" aria-label="GitHub" target="_blank" rel="noopener">
        <Icon name="GitHub" /><span>GitHub</span>
      </a>
      <button :aria-label="t('header.sponsor')" @click="emit('support')"><Icon name="heart" /><span>{{ t('header.sponsor') }}</span></button>
      <LanguageToggle />
      <ThemeToggle />
    </div>
  </header>
</template>

<style scoped>
.topbar {
  --ease: cubic-bezier(.28, .05, .19, 1);
  position: fixed;
  inset: 0 0 auto;
  height: var(--bar);
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
  align-items: center;
  padding-inline: clamp(22px, 3.3vw, 68px);
  color: white;
  z-index: 5;
  background: #2848a4;
}
.snow { position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: -1; }
.snow i {
  position: absolute;
  inset: -96px -6px 0;
  opacity: var(--alpha);
  animation: fall var(--fall) linear infinite,
             sway var(--sway) ease-in-out calc(var(--sway) * -.5) infinite alternate,
             twinkle calc(var(--sway) * .7) ease-in-out infinite alternate;
}
.snow i:nth-child(even) { animation-direction: normal, alternate, alternate-reverse; }
@keyframes fall { to { transform: translateY(96px); } }
@keyframes sway { from { translate: calc(-1 * var(--drift)); } to { translate: var(--drift); } }
@keyframes twinkle {
  from { opacity: calc(var(--alpha) * .55); }
  to { opacity: calc(var(--alpha) * 1.25); }
}
/* Same 78 → 131 width ratio, left clip and staggered opacity as TitleBar.Brand. */
.wordmark {
  --word: clamp(102px, 8vw, 132px);
  --fit: 1;
  --open: 0;
  justify-self: start;
  display: flex;
  justify-content: flex-end;
  overflow: hidden;
  padding: 10px 0;
  width: calc(var(--word) * (1 + var(--open) * (131 / 78 * var(--fit) - 1)));
  transition: width .22s var(--ease);
}
.brand-art {
  flex: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: calc(var(--word) * 131 / 78);
  transform-origin: right center;
  transform: scale(calc(1 + var(--open) * (var(--fit) - 1)));
  transition: transform .22s var(--ease);
  pointer-events: none;
}
.brand-art img { display: block; width: var(--word); }
.brand-art .prefix {
  width: calc(var(--word) * 98 / 153);
  opacity: var(--open);
  transition: opacity .105s linear;
}
.wordmark:focus-visible { --open: 1; }
@media (hover: hover) {
  .wordmark:hover { --open: 1; }
}
.wordmark:is(:hover, :focus-visible), .wordmark:is(:hover, :focus-visible) .brand-art { transition-duration: .27s; }
.wordmark:is(:hover, :focus-visible) .prefix { transition: opacity .165s linear .04s; }
nav, .actions, nav button, .actions > * { display: flex; align-items: center; }
nav {
  --collapsed: 46px;
  --expanded: 92px;
  --gap: 6px;
  gap: var(--gap);
}
nav button {
  width: var(--collapsed);
  min-height: 38px;
  justify-content: center;
  gap: 0;
  border-radius: 24px;
  white-space: nowrap;
  font-weight: 500;
  color: #fff;
  transition:
    width .32s var(--ease),
    gap .32s var(--ease),
    color .3s ease,
    background-color .3s ease,
    box-shadow .3s ease;
}
nav button .caption {
  display: block;
  width: 0;
  overflow: hidden;
  opacity: 0;
  white-space: nowrap;
  pointer-events: none;
  transition:
    width .32s var(--ease),
    opacity .22s ease;
}
nav button.active { color: #2b4bad; background: white; }
.actions > * {
  --collapsed: 40px;
  --expanded: 40px;
  --label-width: 0px;
  width: var(--collapsed);
  min-height: 36px;
  padding: 0;
  justify-content: center;
  gap: 0;
  border-radius: 24px;
  font-weight: 500;
  color: inherit;
  transition:
    width .32s var(--ease),
    gap .32s var(--ease),
    background-color .3s ease;
}
.actions > a { --expanded: 98px; --label-width: 49px; }
.actions > button:not(.theme-toggle):not(.language-toggle) { --expanded: 78px; --label-width: 30px; }
/* English labels are wider than the two-character CJK captions. */
.topbar.is-en nav button:nth-child(1) { --caption-width: 66px; --expanded: 128px; }
.topbar.is-en nav button:nth-child(2) { --caption-width: 67px; --expanded: 129px; }
.topbar.is-en nav button:nth-child(3) { --caption-width: 40px; --expanded: 102px; }
.topbar.is-en nav button:nth-child(4) { --caption-width: 70px; --expanded: 132px; }
.topbar.is-en nav button:nth-child(5) { --caption-width: 42px; --expanded: 104px; }
.topbar.is-en .actions > button:not(.theme-toggle):not(.language-toggle) { --expanded: 100px; --label-width: 58px; }
.actions > * > span {
  display: block;
  width: 0;
  overflow: hidden;
  opacity: 0;
  white-space: nowrap;
  pointer-events: none;
  transition:
    width .32s var(--ease),
    opacity .22s ease;
}
.topbar .icon { font-size: 20px; }
.topbar :focus-visible { outline-color: white; }
nav button { position: relative; }
nav button .icon { transition: transform .3s var(--spring); }
nav button.active .icon { animation: nav-pop .42s var(--spring); }
@keyframes nav-pop {
  0% { transform: scale(.72) rotate(-14deg); opacity: .45; }
  62% { transform: scale(1.12) rotate(4deg); }
  100% { transform: scale(1) rotate(0); }
}

/* 默认只露出图标；悬停或键盘聚焦的那一项平滑展开为“图标 + 文字”。 */
@media (min-width: 701px) {
  nav button:is(:hover, :focus-visible) {
    width: var(--expanded);
    gap: 8px;
  }
  nav button:is(:hover, :focus-visible) .caption {
    width: var(--caption-width, 30px);
    opacity: 1;
  }
  nav button:is(:hover, :focus-visible) .icon { transform: scale(1.12) rotate(-5deg); }
}
.actions { justify-self: end; gap: 12px; margin-right: -10px; }
.actions a .icon { font-size: 21px; }
.actions a .icon, .actions > button:not(.theme-toggle):not(.language-toggle) > .icon { transition: transform .32s var(--spring), color .25s ease; }
.actions a:is(:hover, :focus-visible) .icon { transform: rotate(-10deg) scale(1.12); }
.actions > button:not(.theme-toggle):not(.language-toggle):is(:hover, :focus-visible) > .icon { color: #ffd1dc; animation: heart-beat .72s ease-in-out; }
@keyframes heart-beat {
  0%, 100% { transform: scale(1); }
  25% { transform: scale(1.24); }
  45% { transform: scale(.96); }
  65% { transform: scale(1.14); }
}
.theme-toggle { width: 40px; }
/* GitHub 与赞助同样默认只露出图标，悬停或键盘聚焦时才展开文字。 */
@media (min-width: 701px) {
  .actions > a:is(:hover, :focus-visible),
  .actions > button:not(.theme-toggle):not(.language-toggle):is(:hover, :focus-visible) {
    width: var(--expanded);
    gap: 8px;
  }
  .actions > a:is(:hover, :focus-visible) > span,
  .actions > button:not(.theme-toggle):not(.language-toggle):is(:hover, :focus-visible) > span {
    width: var(--label-width);
    opacity: 1;
  }
}
@media (hover: hover) {
  nav button:hover:not(.active), .actions > :hover { background: #f3f6fc32; }
}
nav button:active, .actions > :active { background: #f3f6fc78; }
@media (max-width: 1050px) {
  nav { --collapsed: 44px; --expanded: 88px; --gap: 4px; }
  .actions { gap: 0; }
}
@media (min-width: 701px) and (max-width: 835px) {
  .wordmark { --word: 92px; --fit: .69; }
}
@media (min-width: 701px) and (max-width: 1050px) {
  .topbar.is-en .actions { margin-right: -14px; }
}
@media (max-width: 700px) {
  .topbar { padding: 0 14px; }
  .wordmark { --word: 80px; }
  nav { --collapsed: 39px; --gap: 2px; }
  nav button:is(:hover, :focus-visible) { width: var(--collapsed); gap: 0; }
  nav button .caption { display: none; }
  .actions { margin-right: -4px; }
  .actions > * { padding: 0; width: 36px; }
  .actions span { display: none; }
}
@media (max-width: 520px) {
  .wordmark { --fit: .595; }
  .topbar { grid-template-columns: minmax(0,1fr) auto minmax(max-content,1fr); }
}
@media (max-width: 480px) {
  .topbar { padding-inline: 9px; }
  .actions > * { width: 32px; }
  nav { --collapsed: 37px; }
}
@media (max-width: 430px) {
  .actions > * { width: 29px; }
}
@media (max-width: 410px) {
  .wordmark { --word: 68px; }
  nav { --collapsed: 34px; }
  .actions > * { width: 28px; }
}
@media (max-width: 380px) {
  .topbar { padding-inline: 7px; }
  .wordmark { --word: 59px; }
  nav { --collapsed: 30px; --gap: 1px; }
  .actions > * { width: 28px; }
  .topbar .icon { font-size: 18px; }
}
@media (max-width: 338px) {
  .wordmark { --word: 54px; }
  nav { --collapsed: 28px; }
  .actions > * { width: 26px; }
}
</style>
