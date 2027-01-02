<script setup lang="ts">
import { onBeforeUnmount, ref, useAttrs } from 'vue'
import Icon from './Icon.vue'
import { t } from '@/i18n'

defineOptions({ inheritAttrs: false })
const attrs = useAttrs()
const props = withDefaults(defineProps<{
  href: string
  label?: string
  ariaLabel?: string
  notify?: boolean
}>(), {
  notify: true,
})

const requested = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined

function announce() {
  if (!props.notify) return
  requested.value = true
  clearTimeout(timer)
  timer = setTimeout(dismiss, 4800)
}

function dismiss() {
  requested.value = false
  clearTimeout(timer)
  timer = undefined
}

onBeforeUnmount(() => clearTimeout(timer))
</script>

<template>
  <a v-bind="attrs" class="protocol-link" :href="href" :aria-label="ariaLabel ?? label ?? t('protocol.defaultLabel')" @click="announce">
    <span class="protocol-mark"><Icon name="play" /></span>
    <span><slot>{{ label ?? t('protocol.defaultLabel') }}</slot></span>
    <Icon name="external" class="protocol-arrow" />
  </a>
  <Teleport to="body">
    <Transition name="protocol-toast">
      <div v-if="requested" class="protocol-toast" role="status" aria-live="polite">
        <span class="protocol-toast-mark"><Icon name="check" /></span>
        <span>
          <strong>{{ t('protocol.toastTitle') }}</strong>
          <small>{{ t('protocol.toastBody') }}</small>
        </span>
        <button type="button" :aria-label="t('protocol.toastClose')" @click="dismiss"><Icon name="close" /></button>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.protocol-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 40px;
  padding: 4px 13px 4px 8px;
  border: 1px solid color-mix(in srgb, var(--accent) 22%, transparent);
  border-radius: 999px;
  background: color-mix(in srgb, var(--sheet) 90%, transparent);
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
  box-shadow: 0 3px 10px #1a3e7a0c;
  transition: transform .28s var(--spring), box-shadow .3s ease, border-color .25s ease, background-color .25s ease;
}
.protocol-mark {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--tint);
  color: var(--accent);
  transition: transform .32s var(--spring), background-color .25s ease, color .25s ease;
}
.protocol-mark .icon { width: 13px; height: 13px; font-size: 13px; }
.protocol-arrow { width: 14px; height: 14px; font-size: 14px; opacity: .55; transition: transform .28s var(--spring), opacity .22s; }
.protocol-link:hover {
  transform: translateY(-2px);
  border-color: color-mix(in srgb, var(--accent) 48%, transparent);
  background: var(--sheet);
  box-shadow: 0 8px 20px #1a3e7a1e;
}
.protocol-link:active { transform: translateY(0) scale(.975); }
.protocol-link:hover .protocol-mark { transform: scale(1.08) rotate(-4deg); background: var(--accent); color: var(--sheet); }
.protocol-link:hover .protocol-arrow { transform: translate(2px, -2px); opacity: .9; }

.protocol-toast {
  position: fixed;
  z-index: 100;
  left: 50%;
  bottom: max(24px, calc(env(safe-area-inset-bottom, 0px) + 18px));
  display: flex;
  align-items: center;
  gap: 12px;
  width: min(430px, calc(100vw - 28px));
  padding: 12px 12px 12px 14px;
  border: 1px solid #ffffff1c;
  border-radius: 16px;
  color: #eef4ff;
  background: #18294bf5;
  box-shadow: 0 18px 46px #0b1a334d;
  font-size: 13.5px;
  line-height: 1.45;
  transform: translateX(-50%);
}
.protocol-toast-mark {
  display: grid;
  place-items: center;
  flex: none;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  color: #cfe0ff;
  background: #ffffff1a;
  font-size: 18px;
}
.protocol-toast strong { display: block; color: #fff; font-size: 14px; }
.protocol-toast small { display: block; margin-top: 2px; color: #c5d4ef; font-size: 12.5px; }
.protocol-toast button {
  display: grid;
  place-items: center;
  flex: none;
  width: 28px;
  height: 28px;
  margin-left: auto;
  border-radius: 50%;
  color: #dce8ff;
  font-size: 16px;
  transition: transform .3s var(--spring), background-color .22s ease;
}
.protocol-toast button:hover { transform: rotate(90deg); background: #ffffff1c; }
.protocol-toast-enter-active, .protocol-toast-leave-active { transition: opacity .24s ease, transform .34s var(--spring); }
.protocol-toast-enter-from, .protocol-toast-leave-to { opacity: 0; transform: translate(-50%, 18px) scale(.96); }
</style>
