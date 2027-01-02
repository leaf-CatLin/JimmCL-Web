<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { mdiCheck, mdiWeb } from '@mdi/js'
import { locale, locales, setLocale, t, type Locale } from '@/i18n'

const open = ref(false)
const root = ref<HTMLElement>()
const trigger = ref<HTMLButtonElement>()
const menu = ref<HTMLElement>()

async function show() {
  open.value = true
  await nextTick()
  const current = menu.value?.querySelector<HTMLButtonElement>('[aria-checked="true"]') ?? menu.value?.querySelector('button')
  current?.focus()
}

function close(restoreFocus = false) {
  open.value = false
  if (restoreFocus) void nextTick(() => trigger.value?.focus())
}

function toggle() {
  if (open.value) close()
  else void show()
}

function choose(value: Locale) {
  setLocale(value)
  close(true)
}

function outside(event: PointerEvent) {
  if (open.value && root.value && !root.value.contains(event.target as Node)) close()
}

function move(event: KeyboardEvent, direction: number) {
  const buttons = Array.from(menu.value?.querySelectorAll<HTMLButtonElement>('[role="menuitemradio"]') ?? [])
  const index = buttons.indexOf(document.activeElement as HTMLButtonElement)
  if (!buttons.length) return
  event.preventDefault()
  event.stopPropagation()
  buttons[(index + direction + buttons.length) % buttons.length]?.focus()
}

function onKeydown(event: KeyboardEvent) {
  if (!open.value) return
  if (event.key === 'Escape') {
    event.preventDefault()
    event.stopPropagation()
    close(true)
  } else if (event.key === 'ArrowDown') {
    move(event, 1)
  } else if (event.key === 'ArrowUp') {
    move(event, -1)
  }
}

onMounted(() => document.addEventListener('pointerdown', outside))
onBeforeUnmount(() => document.removeEventListener('pointerdown', outside))
</script>

<template>
  <div ref="root" class="language-picker" @keydown="onKeydown">
    <button ref="trigger" type="button" class="language-trigger" :aria-label="t('header.language')"
            :title="t('header.language')" aria-haspopup="menu" :aria-expanded="open"
            :aria-controls="'site-language-menu'" @click="toggle">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiWeb" /></svg>
    </button>
    <Transition name="language-menu">
      <div v-if="open" id="site-language-menu" ref="menu" class="language-menu" role="menu"
           :aria-label="t('header.language')">
        <button v-for="item in locales" :key="item.id" type="button" role="menuitemradio"
                :lang="item.id" :aria-checked="locale === item.id" :class="{ active: locale === item.id }"
                @click="choose(item.id)">
          <span>{{ item.label }}</span>
          <svg v-if="locale === item.id" viewBox="0 0 24 24" aria-hidden="true"><path :d="mdiCheck" /></svg>
        </button>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.language-picker { position: relative; width: 40px; }
.language-trigger { display: grid; place-items: center; width: 100%; height: 100%; border-radius: inherit; color: inherit; }
.language-trigger svg { width: 21px; height: 21px; fill: currentColor; transition: transform .35s var(--spring); }
.language-picker:hover .language-trigger svg, .language-trigger[aria-expanded=true] svg { transform: rotate(24deg) scale(1.06); }
.language-menu {
  position: absolute;
  z-index: 20;
  top: calc(100% + 13px);
  right: -8px;
  display: grid;
  gap: 2px;
  width: 172px;
  padding: 6px;
  border: 1px solid #dfe7f5;
  border-radius: 14px;
  color: #2f466e;
  background: #fff;
  box-shadow: 0 16px 38px #10255736, 0 2px 8px #10255714;
  transform-origin: top right;
}
.language-menu::before {
  content: '';
  position: absolute;
  top: -5px;
  right: 19px;
  width: 10px;
  height: 10px;
  border-top: 1px solid #dfe7f5;
  border-left: 1px solid #dfe7f5;
  background: #fff;
  transform: rotate(45deg);
}
.language-menu button {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  min-height: 38px;
  padding: 7px 10px;
  border-radius: 9px;
  color: #40557a;
  font-size: 13.5px;
  font-weight: 550;
  text-align: left;
  white-space: nowrap;
  transition: color .2s ease, background-color .2s ease;
}
.language-menu button:hover, .language-menu button:focus-visible { color: #213f8f; background: #edf3ff; }
.language-menu button:focus-visible { outline-offset: -2px; }
.language-menu button.active { color: #2b4bad; background: #f3f7ff; font-weight: 650; }
.language-menu button svg { width: 17px; height: 17px; fill: currentColor; flex: none; }
.language-menu-enter-active, .language-menu-leave-active { transition: opacity .2s ease, transform .28s var(--spring); }
.language-menu-enter-from, .language-menu-leave-to { opacity: 0; transform: translateY(-7px) scale(.95); }
</style>
