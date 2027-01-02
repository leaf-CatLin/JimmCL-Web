<script setup lang="ts">
import Icon from './Icon.vue'
import ThemeToggle from './ThemeToggle.vue'

const pages = [
  { name: '概览', icon: 'play' },
  { name: '平台', icon: 'platforms' },
  { name: '卡片', icon: 'cards' },
  { name: '资源', icon: 'download' },
  { name: '社交', icon: 'users' },
] as const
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
  <header class="topbar">
    <div aria-hidden="true" class="snow">
      <i v-for="(layer, i) in layers" :key="i" :style="layer" />
    </div>
    <button class="wordmark" aria-label="JimmCL 首页" @click="emit('navigate', 0)">
      <span class="brand-art" aria-hidden="true">
        <img class="prefix" alt="" src="../assets/PCL-prefix.svg" />
        <img alt="JimmCL" src="../assets/JimmCL.svg" />
      </span>
    </button>
    <nav aria-label="页面导航" :style="{ '--current': current }">
      <button v-for="(page, index) in pages" :key="page.name" :aria-label="page.name"
              :aria-current="index === current ? 'location' : undefined"
              @click="emit('navigate', index)">
        <Icon :name="page.icon" /><span class="caption">{{ page.name }}</span>
      </button>
      <!-- The moving mask switches both glyph and label colour under the pill. -->
      <div class="selection" aria-hidden="true">
        <div v-for="page in pages" :key="page.name">
          <Icon :name="page.icon" /><span class="caption">{{ page.name }}</span>
        </div>
      </div>
    </nav>
    <div class="actions">
      <a href="https://github.com/J1mmyGu0/JimmCL" aria-label="GitHub" target="_blank" rel="noopener">
        <Icon name="GitHub" /><span>GitHub</span>
      </a>
      <button aria-label="赞助" @click="emit('support')"><Icon name="heart" /><span>赞助</span></button>
      <ThemeToggle />
    </div>
  </header>
</template>

<style scoped>
.topbar {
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
  --ease: cubic-bezier(.28, .05, .19, 1);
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
nav, .actions, nav button, .selection, .selection > div, .actions > * { display: flex; align-items: center; }
nav {
  position: relative;
  --width: 92px;
  --gap: 8px;
  --left: calc(var(--current) * (var(--width) + var(--gap)));
}
nav, .selection { gap: var(--gap); }
nav button, .selection > div { width: var(--width); }
.selection {
  pointer-events: none;
  position: absolute;
  inset: 0;
  background: white;
  color: #2b4bad;
  clip-path: inset(0 calc(100% - var(--left) - var(--width)) 0 var(--left) round 24px);
  transition: clip-path .45s cubic-bezier(.24,.82,.26,1.13);
}
nav button, .selection > div, .actions > * {
  justify-content: center;
  gap: 8px;
  min-height: 36px;
  border-radius: 24px;
  font-weight: 500;
  color: inherit;
  transition: background-color .15s;
}
.selection > div { font-weight: 600; }
.topbar .icon { font-size: 20px; }
.topbar :focus-visible { outline-color: white; }
nav button { position: relative; }
nav button:focus { outline: none; }
nav button:focus-visible::after {
  content: '';
  position: absolute;
  bottom: -5px;
  width: 22px;
  height: 2px;
  border-radius: 2px;
  background: white;
}
.actions { justify-self: end; gap: 12px; margin-right: -10px; }
.actions > * { padding-inline: 10px; }
.actions a .icon { font-size: 21px; }
.theme-toggle { width: 40px; }
@media (hover: hover) {
  nav button:hover, .actions > :hover { background: #f3f6fc32; transition-duration: .09s; }
}
nav button:active, .actions > :active { background: #f3f6fc78; transition-duration: .06s; }
@media (max-width: 1050px) {
  nav { --gap: 2px; --width: 82px; }
  .actions { gap: 0; }
  .actions span { display: none; }
}
@media (min-width: 701px) and (max-width: 835px) {
  .wordmark { --word: 92px; --fit: .69; }
}
@media (max-width: 700px) {
  .topbar { padding: 0 14px; }
  .wordmark { --word: 80px; }
  nav { --width: 39px; }
  nav .caption { display: none; }
  .actions { margin-right: -4px; }
  .actions > * { padding: 0; width: 36px; }
}
@media (max-width: 520px) {
  .wordmark { --fit: .595; }
  .topbar { grid-template-columns: minmax(0,1fr) auto minmax(max-content,1fr); }
}
@media (max-width: 448px) {
  .topbar { padding-inline: 9px; }
  .actions > * { width: 32px; }
  nav { --width: 37px; }
}
@media (max-width: 410px) {
  .wordmark { --word: 68px; }
  nav { --width: 34px; }
  .actions > * { width: 31px; }
}
@media (max-width: 360px) {
  .topbar { padding-inline: 7px; }
  .wordmark { --word: 59px; }
  nav { --width: 30px; --gap: 1px; }
  .actions > * { width: 28px; }
  .topbar .icon { font-size: 18px; }
}
</style>
