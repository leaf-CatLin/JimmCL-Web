<script setup lang="ts">
import { useSlides } from '@/useSlides'
import Icon from './Icon.vue'
import Photo from './Photo.vue'
import { t } from '@/i18n'
import home from '@/assets/launcher/home.png'
import windows from '@/assets/desktops/windows.jpg'
import macos from '@/assets/desktops/macos.jpg'
import ubuntu from '@/assets/desktops/ubuntu.png'
import linux from '@/assets/desktops/adwaita-l.jpg'

const systems = [
  { name: 'Windows', image: windows, wallpaper: 'Windows 11' },
  { name: 'macOS', image: macos, wallpaper: 'macOS Big Sur' },
  { name: 'Ubuntu', image: ubuntu, wallpaper: 'Ubuntu 22.04' },
  { name: 'Linux', image: linux, wallpaper: 'Linux · GNOME 45' },
] as const

const { active, forward, turning, enter, choose, step, hasStep } = useSlides(systems.length)
defineExpose({ enter, step, hasStep })
</script>

<template>
  <div class="desktop" :data-platform="systems[active]!.name">
    <div class="walls" :class="{ turning, forward }" aria-hidden="true">
      <div v-for="(item, i) in systems" :key="item.name" class="wall" :data-os="item.name"
           :class="{ past: i < active, future: i > active }">
        <div class="paper">
          <img :src="item.image" alt="" draggable="false" decoding="async" fetchpriority="low">
        </div>
      </div>
    </div>

    <div class="window">
      <Photo class="capture enter" :src="home" :alt="t('platforms.homeAlt')" />
    </div>
    <div class="chooser">
      <div class="systems enter" role="group" :aria-label="t('platforms.switchLabel')"
           :style="{ '--active': active, '--count': systems.length }">
        <button v-for="(item, i) in systems" type="button" :key="item.name" :aria-pressed="i === active"
                :title="item.wallpaper" @click="choose(i)">
          <Icon :name="item.name" />{{ item.name }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.desktop {
  position: relative;
  height: var(--screen);
  isolation: isolate;
  overflow: hidden;
  background: #172644;
}
.walls, .wall, .paper { position: absolute; inset: 0; }
.walls { perspective: 170vw; pointer-events: none; }
.wall {
  overflow: hidden;
  transform-origin: right center;
  backface-visibility: hidden;
}
.wall.past, .wall.future { visibility: hidden; }
.wall.past { transform: translateX(calc(-100% + 1px)) rotateY(32deg); }
.wall.future { transform: translateX(calc(100% - 1px)) rotateY(-32deg); }
.walls.forward .wall:not(.past), .walls .wall.future { transform-origin: left center; }
.walls.turning .wall {
  transition: transform .64s cubic-bezier(.65,0,.24,1), visibility .64s;
}
.paper img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.wall[data-os="Ubuntu"] .paper { left: -34%; }
.window {
  position: absolute;
  top: 48%;
  left: 50%;
  transform: translate(-50%, -50%);
  transition: transform .55s var(--spring);
  width: min(53vw, calc(var(--screen) * .92), 960px);
}
.capture {
  display: block;
  width: 100%;
  aspect-ratio: 1245 / 903;
  overflow: hidden;
  border-radius: clamp(5px, .45vw, 9px);
  box-shadow: 0 2px 6px #07112736, 0 24px 64px -12px #07112770;
}
/* The original 1275 × 933 capture includes a 15 px transparent resize margin. */
.capture :deep(img) { width: 102.41%; margin: -1.205%; }
.chooser {
  position: absolute;
  inset-inline: 0;
  bottom: max(calc(5% + var(--safe)), 20px);
  display: flex;
  justify-content: center;
}
.systems {
  --order: 2;
  position: relative;
  display: grid;
  grid-template-columns: repeat(var(--count), 1fr);
  width: min(92%, 548px);
  padding: 5px;
  background: rgb(13 24 45 / 65%);
  backdrop-filter: blur(18px);
  box-shadow: inset 0 0 0 1px #ffffff35, 0 3px 16px #0e182b20;
  border-radius: 40px;
}
.systems::before {
  content: '';
  position: absolute;
  inset: 5px auto 5px 5px;
  width: calc((100% - 10px) / var(--count));
  transform: translateX(calc(var(--active) * 100%));
  transition: transform .42s var(--easing);
  border-radius: inherit;
  background: white;
}
.systems button {
  position: relative;
  font-size: 15px;
  font-weight: 550;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 43px;
  border-radius: inherit;
  transition: color .18s, background .2s;
}
.systems button[aria-pressed=true] { color: #1c2c4d; transition-delay: .1s; }
.systems button:focus-visible { outline-color: white; }
.systems .icon { font-size: 20px; transition: transform .3s var(--spring); }
.systems button[aria-pressed=true] .icon { animation: platform-icon-pop .38s var(--spring); }
.systems button[aria-pressed=false]:hover .icon { transform: scale(1.14) rotate(-8deg); }
@keyframes platform-icon-pop {
  0% { transform: scale(.72) rotate(-14deg); }
  62% { transform: scale(1.14) rotate(4deg); }
  100% { transform: scale(1) rotate(0); }
}
@media (hover: hover) {
  .window:hover { transform: translate(-50%, -50%) scale(1.015); }
  .systems button[aria-pressed=false]:hover { background: #ffffff1c; }
}
@media (max-aspect-ratio: 6/5) {
  .window { width: min(78vw, calc(var(--screen) * .88)); }
  .wall[data-os="Ubuntu"] .paper { left: 0; top: -53%; }
}
@media (max-aspect-ratio: 4/5) {
  .window { width: 92vw; }
  .wall[data-os="Ubuntu"] .paper img { object-position: 38% center; }
}
@media (max-width: 580px) {
  .systems { width: min(95%, 405px); border-radius: 24px; }
  .systems button { flex-direction: column; gap: 3px; height: 54px; font-size: 12px; }
}
@media (max-height: 600px) {
  .window { top: 44%; width: min(91vw, calc(var(--screen) * .82)); }
  .chooser { bottom: calc(4% + var(--safe)); }
  .systems { width: min(95%, 470px); }
  .systems button { height: 36px; flex-direction: row; font-size: 13px; gap: 5px; }
  .systems .icon { font-size: 16px; }
}
@media (max-height: 600px) and (max-width: 410px) {
  .systems .icon { display: none; }
  .systems button { font-size: 12px; }
}
</style>
