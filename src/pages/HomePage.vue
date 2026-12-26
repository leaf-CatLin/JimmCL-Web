<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

interface PageItem {
  title: string
  message: string
  imgUrl: string
}


const PageList: Record<number, PageItem> = {
  1: {
    title: 'JimmCL',
    message: `<p style='color: var(--color-text)'>把自己想用的小功能塞进 PCL，慢慢改成顺手的样子喵</p>
<br>
<p class='Home-Page-Message'>
   <a href='/download'>本站下载</a><br>
   <a href="https://gitcode.com/J1mmyGu0/JimmCL/releases">GitCode 下载</a><br>
   <a href="https://github.com/J1mmyGu0/JimmCL/releases/latest">GitHub 下载</a><br>
   <a href="https://github.com/J1mmyGu0/JimmCL/issues">反馈问题</a>
</p>`,
    imgUrl: new URL('../assets/logo.png', import.meta.url).href,
  },
  2: {
    title: '想捏个新造型？',
    message: `<p style='color: var(--color-text)'>去衣柜转一圈吧</p>`,
    imgUrl: new URL('../assets/image/skin.png', import.meta.url).href,
  },
}

const currentPageNumber = ref(1)

const pageTitle = computed(() => PageList[currentPageNumber.value]?.title ?? '')
const pageMessage = computed(() => PageList[currentPageNumber.value]?.message ?? '')
const imgUrl = computed(() => PageList[currentPageNumber.value]?.imgUrl ?? '')

/* ---------- 悬浮提示 ---------- */
const toastVisible = ref(false)
const toastMessage = ref('')
let toastTimer: number | undefined

function showToast(message: string) {
  toastMessage.value = message
  toastVisible.value = true
  if (toastTimer !== undefined) window.clearTimeout(toastTimer)
  toastTimer = window.setTimeout(() => {
    toastVisible.value = false
    toastTimer = undefined
  }, 2200)
}

/* ---------- 翻页 ---------- */
function nextPage() {
  const next = currentPageNumber.value + 1
  if (!PageList[next]) {
    showToast('已经是最后一页了')
    return
  }
  currentPageNumber.value = next
}

function prevPage() {
  const prev = currentPageNumber.value - 1
  if (!PageList[prev]) {
    showToast('已经是第一页了')
    return
  }
  currentPageNumber.value = prev
}

/*
 * 滚轮每收到一次有效的纵向滚动就立即翻页，不再累积 deltaY。
 * 锁定只用于忽略同一次手势后续的惯性事件，避免一次滚动连翻多页。
 */
const WHEEL_LOCK_MS = 650
let wheelLocked = false
let wheelLockTimer: number | undefined

function handleWheel(event: WheelEvent) {
  if (event.ctrlKey || wheelLocked) return
  if (event.deltaY === 0 || Math.abs(event.deltaY) < Math.abs(event.deltaX)) return

  wheelLocked = true
  wheelLockTimer = window.setTimeout(() => {
    wheelLocked = false
    wheelLockTimer = undefined
  }, WHEEL_LOCK_MS)

  if (event.deltaY > 0) nextPage()
  else prevPage()
}

/* ---------- 键盘：↑ ↓ / PageUp PageDown 切换 ---------- */
function handleKeydown(event: KeyboardEvent) {
  if (event.defaultPrevented || event.repeat || event.altKey || event.ctrlKey || event.metaKey) {
    return
  }

  const target = event.target instanceof Element ? event.target : null
  if (target?.closest('input, textarea, select, [contenteditable="true"]')) return

  if (event.key === 'ArrowDown' || event.key === 'PageDown') {
    event.preventDefault()
    nextPage()
  } else if (event.key === 'ArrowUp' || event.key === 'PageUp') {
    event.preventDefault()
    prevPage()
  }
}

/* 预载每一页的原图，切换到新图片时浏览器能立即读到真实尺寸，避免淡入期间布局跳动 */
const preloadedImages: HTMLImageElement[] = []

onMounted(() => {
  for (const page of Object.values(PageList)) {
    const image = new Image()
    image.src = page.imgUrl
    preloadedImages.push(image)
  }

  window.addEventListener('wheel', handleWheel, { passive: true })
  window.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  window.removeEventListener('wheel', handleWheel)
  window.removeEventListener('keydown', handleKeydown)
  if (toastTimer !== undefined) window.clearTimeout(toastTimer)
  if (wheelLockTimer !== undefined) window.clearTimeout(wheelLockTimer)
})
</script>

<template>
  <div id="page" class="page">
    <div id="Home-Page-text">
      <Transition name="home-title" mode="out-in" appear>
        <h1 :key="currentPageNumber">{{ pageTitle }}</h1>
      </Transition>
      <Transition name="home-message" mode="out-in" appear>
        <div :key="currentPageNumber" v-html="pageMessage"></div>
      </Transition>
    </div>
    <div id="Home-Page-img">
      <Transition name="home-image" appear>
        <img :key="currentPageNumber" :src="imgUrl" alt="">
      </Transition>
    </div>
  </div>

  <Teleport to="body">
    <Transition name="home-toast">
      <div v-if="toastVisible" class="home-toast" role="status" aria-live="polite">
        {{ toastMessage }}
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
#page{
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
}
#Home-Page-text {
  width: 38.2%;
  height: inherit;
}
#Home-Page-img {
  width: 61.8%;
  display: flex;
  justify-content: flex-end;
}
#Home-Page-img img{
  width: auto;
  height: auto;
  max-width: 100%;
}
#Home-Page-img img{
  width: inherit;
  border-radius: 8px;
}

/* ---------- 以下仅为切换动画与悬浮提示，原布局样式保持不变 ---------- */

/* 仅作为离场图片的定位参照，不参与常态布局 */
#Home-Page-img {
  position: relative;
}

/* 文字：旧内容快速淡出，新内容从下向上浮现 */
.home-title-enter-active,
.home-message-enter-active {
  transition:
    opacity 0.28s ease,
    transform 0.32s cubic-bezier(0.22, 1, 0.36, 1);
}

.home-title-leave-active,
.home-message-leave-active {
  transition:
    opacity 0.14s ease,
    transform 0.16s ease;
}

.home-title-enter-from,
.home-message-enter-from {
  opacity: 0;
  transform: translateY(22px);
}

.home-title-leave-to,
.home-message-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* 图片：新图淡入的同时旧图淡出 */
.home-image-enter-active {
  transition: opacity 0.42s ease;
}

.home-image-leave-active {
  position: absolute;
  top: 0;
  right: 0;
  pointer-events: none;
  transition: opacity 0.28s ease;
}

.home-image-enter-from,
.home-image-leave-to {
  opacity: 0;
}

/* 已经是第一页 / 最后一页时的悬浮消息框 */
.home-toast {
  position: fixed;
  top: 96px;
  left: 50%;
  z-index: 40;
  max-width: calc(100vw - 32px);
  padding: 10px 18px;
  border: 1px solid rgb(255 255 255 / 0.2);
  border-radius: 10px;
  color: #fff;
  background-color: rgb(20 31 76 / 0.92);
  box-shadow: 0 8px 24px rgb(8 15 45 / 0.3);
  font-size: 15px;
  line-height: 1.5;
  text-align: center;
  white-space: nowrap;
  pointer-events: none;
  transform: translateX(-50%);
}

.home-toast-enter-active,
.home-toast-leave-active {
  transition:
    opacity 0.22s ease,
    transform 0.26s cubic-bezier(0.22, 1, 0.36, 1);
}

.home-toast-enter-from,
.home-toast-leave-to {
  opacity: 0;
  transform: translate(-50%, -10px);
}
</style>
