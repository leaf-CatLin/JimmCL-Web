<script setup lang="ts">
import { computed, ref } from 'vue'
import Panel from './Panel.vue'
import Photo from './Photo.vue'
import home from '@/assets/launcher/home.png'
import picker from '@/assets/launcher/cards-wide.png'
import editor from '@/assets/launcher/editor.png'
import friends from '@/assets/launcher/home-plus.png'
import grass from '@/assets/launcher/Grass.png'
import neo from '@/assets/launcher/NeoForge.png'

defineEmits<{ resource: [id: string] }>()

// These viewports show the original desktop pixels. The coordinates are measured
// on the 1275 × 933 home capture and the 3× compact capture, respectively.
const items = {
  version: { label: '当前版本', y: 125, h: 135 },
  shortcuts: { label: '快捷入口', y: 283, h: 176 },
  note: { label: '树屋小队的备忘', y: 481, h: 120 },
  online: { label: '在线好友', y: 307, h: 159 },
  custom: { label: '自定义卡片', y: 481, h: 120 },
}
type Card = keyof typeof items
const cards = ref<Card[]>(['version', 'shortcuts', 'note'])
const available = computed(() => (Object.keys(items) as Card[]).filter(key => !cards.value.includes(key)))
const shortcuts = { game: '下载游戏', mod: '下载 Mod', pack: '整合包', world: '世界' }
const versions = ['Fabric 26.3', '原版 26.3', 'NeoForge 1.21.1']
const version = ref(versions[0])
const note = ref('在出生点集合，记得带上梯子、火把和一组云杉木板。')
const edited = ref(false)
const custom = ref('把自己的想法写在这里')
const input = ref('')
const selected = ref<Card>('version')
const drag = ref<Card>()
const titles = { add: '添加卡片', version: '选择版本', edit: '编辑卡片', rearrange: '调整卡片' }
const panel = ref<keyof typeof titles>()
const shown = ref(1)
const complete = computed(() => shown.value >= cards.value.length)
const visible = computed(() => cards.value.slice(0, shown.value))

function enter(back: boolean) {
  shown.value = back ? cards.value.length : Math.min(1, cards.value.length)
}
function hasStep(direction: number) {
  return direction > 0 ? !complete.value : shown.value > 1
}
function step(direction: number) {
  if (!hasStep(direction)) return false
  shown.value += direction
  return true
}
function pinLeavingCard(el: Element) {
  // A departing grid item otherwise jumps on top of the first card as it fades.
  if (el instanceof HTMLElement) el.style.top = el.offsetTop + 'px'
}
defineExpose({ step, enter, hasStep })

function edit(id: Card) {
  selected.value = id
  input.value = id === 'custom' ? custom.value : note.value
  panel.value = 'edit'
}
function hide() {
  cards.value = cards.value.filter(key => key !== selected.value)
  shown.value = Math.min(shown.value, cards.value.length)
  panel.value = undefined
}
function move(id: Card, to: number) {
  const from = cards.value.indexOf(id)
  if (from < 0 || to >= shown.value) return
  cards.value.splice(from, 1)
  cards.value.splice(to, 0, id)
  panel.value = undefined
}
function save() {
  if (!input.value.trim()) return
  if (selected.value === 'note') {
    note.value = input.value.trim()
    edited.value = true
  } else custom.value = input.value.trim()
  if (!cards.value.includes(selected.value)) {
    cards.value.push(selected.value)
    shown.value = cards.value.length
  }
  panel.value = undefined
}
function add(id: Card) {
  if (id === 'custom') return edit(id)
  cards.value.push(id)
  shown.value = cards.value.length
  panel.value = undefined
}
</script>

<template>
  <div class="content card-content">
    <div class="headline enter">
      <h2 id="cards-title">把常用的放在手边</h2>
      <div class="card-caption">
        <p aria-live="polite">
          <template v-if="!complete">向下滚动查看下一张卡片</template>
          <template v-else>拖动卡片排序，点开备忘就能改</template>
        </p>
        <Photo :src="home" alt="JimmCL 主页" label="查看实机图" />
      </div>
    </div>
    <div class="stack">
      <TransitionGroup name="sort" tag="div" class="cards" @before-leave="pinLeavingCard">
        <article v-for="(id, index) in visible" :key="id" class="real-card"
                 :aria-label="items[id].label" :data-card="id"
                 @dragover.prevent @drop.prevent="drag && move(drag, index)">
          <div class="crop" :style="{aspectRatio: (id === 'online' ? 742 : 719) + '/' + items[id].h}">
            <img class="capture" :src="id === 'online' ? friends : home" :alt="items[id].label"
                 :style="{top: -100 * items[id].y / items[id].h + '%'}" draggable="false" />
            <button class="handle" draggable="true" :aria-label="'调整' + items[id].label" title="拖动排序或点击调整"
                    @dragstart="drag = id" @dragend="drag = undefined"
                    @click="selected = id; panel = 'rearrange'" />
            <template v-if="id === 'version'">
              <div v-if="version !== versions[0]" class="override">
                <img :src="version === versions[1] ? grass : neo" alt="">{{ version }}
              </div>
              <button class="choose" aria-label="选择版本" @click="panel = 'version'" />
            </template>
            <div v-else-if="id === 'shortcuts'" class="quick">
              <button v-for="(label, key) in shortcuts" :key="key" :aria-label="label" @click="$emit('resource', key)" />
            </div>
            <button v-else-if="id === 'note' || id === 'custom'" class="edit" aria-label="编辑内容" @click="edit(id)">
              <span v-if="id === 'custom'" class="custom-title">自定义卡片</span>
              <span v-if="id === 'custom' || edited" class="override">{{ id === 'note' ? note : custom }}</span>
            </button>
            <Photo v-else :src="friends" alt="在线好友" label="查看好友" />
          </div>
        </article>
      </TransitionGroup>
      <div class="stage-footer">
        <button v-if="!complete" class="advance" aria-label="显示下一张卡片" @click="step(1)">
          <span v-for="i in cards.length" :key="i" :class="{ on: i <= shown }" />
          <small>{{ shown }} / {{ cards.length }}</small>
        </button>
        <button v-else-if="available.length" class="add" @click="panel = 'add'">＋ 添加卡片</button>
      </div>
    </div>
    <Panel v-if="panel" :title="titles[panel]" @close="panel = undefined">
      <div v-if="panel === 'add'" class="menu-list">
        <Photo :src="picker" alt="启动器添加卡片窗口" />
        <button v-for="key in available" :key="key" @click="add(key)">{{ items[key].label }}<span>＋</span></button>
      </div>
      <div v-else-if="panel === 'rearrange'" class="menu-list">
        <button v-if="cards.indexOf(selected) > 0" @click="move(selected, cards.indexOf(selected) - 1)">上移</button>
        <button v-if="cards.indexOf(selected) < shown - 1" @click="move(selected, cards.indexOf(selected) + 1)">下移</button>
        <button @click="hide">移除卡片</button>
      </div>
      <div v-else-if="panel === 'version'" class="menu-list">
        <button v-for="name in versions" :key="name" @click="version = name; panel = undefined">
          {{ name }}<span v-if="name === version">当前</span>
        </button>
      </div>
      <form v-else @submit.prevent="save">
        <textarea v-model="input" aria-label="卡片内容" maxlength="46" rows="3" autofocus />
        <div class="form-actions"><Photo :src="editor" alt="JimmCL 自定义卡片" label="查看编辑器实机图" />
          <button type="submit" :disabled="!input.trim()">保存</button>
        </div>
      </form>
    </Panel>
  </div>
</template>

<style scoped>
.card-content { container-type: inline-size; max-width: clamp(460px, calc(147dvh - 508px), 738px); }
.stack { min-height: calc(60cqw + clamp(33px, 5.7vh, 63px) + clamp(42px, 6.8vh, 64px)); }
.in-view .stack { animation: arrive .51s .11s var(--spring) backwards; }
.card-caption, .form-actions { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
.cards { display: grid; position: relative; gap: clamp(11px, 1.9vh, 21px); }
.real-card { container-type: inline-size; }
.crop {
  position: relative; overflow: hidden; border-radius: 1.05cqw;
  box-shadow: 0 0 0 1px var(--line), 0 2px 10px #081f480c; background: white; color: #303541;
  transition: transform .34s var(--spring), box-shadow .34s ease;
}
@media (hover: hover) {
  .real-card:hover .crop {
    transform: translateY(-4px) scale(1.006);
    box-shadow: 0 0 0 1px var(--edge), 0 15px 32px #163b7824;
  }
}
.real-card:focus-within .crop { box-shadow: 0 0 0 1px var(--edge), 0 10px 26px #163b781c; }
.capture { position: absolute; width: 177.3296%; left: -69.9583%; pointer-events: none; }
[data-card=online] .capture { width: 116.442%; left: -13.073%; }
.crop button { position: absolute; border-radius: 5px; transition: background-color .22s ease; }
.crop button:hover, .crop button:focus-visible { background-color: #2b4bad0d; outline-offset: -3px; }
.handle { right: 1.7%; top: 1.5cqw; width: 6.6%; height: 6cqw; z-index: 1; cursor: grab; }
.choose { right: 2.3%; bottom: 16%; height: 38%; width: 19%; }
.quick { display: flex; position: absolute; inset: 32% 3% 5%; }
.quick button { position: static; flex: 1; }
.edit { inset: 0; text-align: left; }
.override, .custom-title {
  position: absolute; left: 2%; right: 2%; bottom: 5%; height: 50%; background: white;
  display: flex; align-items: center; padding-inline: 1%; font-size: 2.65cqw;
  overflow-wrap: anywhere; white-space: pre-wrap;
}
.override img { width: 7cqw; margin-right: 2cqw; }
[data-card=version] .override { right: 27%; height: 58%; }
.custom-title { left: 8%; right: 24%; top: 5%; font-weight: 600; }
.crop .photo { inset: auto 2% 8% auto; opacity: 0; width: 16%; height: 17%; }
.stage-footer { margin-top: clamp(11px, 1.9vh, 21px); display: flex; justify-content: center; }
.advance, .add { height: clamp(42px, 6.8vh, 64px); display: flex; align-items: center; justify-content: center; gap: 8px; color: var(--accent); }
.advance span { width: 24px; height: 4px; border-radius: 4px; background: var(--edge); transition: background-color .3s ease, box-shadow .3s ease; }
.advance .on { background: var(--accent); }
.advance:hover .on { box-shadow: 0 0 10px color-mix(in srgb, var(--accent) 55%, transparent); }
.advance small { margin-left: 6px; }
.add { width: 100%; background: var(--sheet); box-shadow: var(--shadow); border: 1px solid var(--line); border-radius: 8px; animation: pop .34s .12s backwards; transition: transform .28s var(--spring), background-color .25s, box-shadow .3s; }
.add:hover { background: var(--tint); transform: translateY(-2px); box-shadow: 0 9px 22px #23396816; }
.add:active { transform: scale(.985); }
.sort-enter-active { animation: arrive .45s var(--spring); }
.sort-leave-active { position: absolute; width: 100%; transition: opacity .17s; }
.sort-leave-to { opacity: 0; }
.sort-move { transition: transform .35s; }
textarea { width: 100%; resize: vertical; padding: 12px; border-radius: 9px; border: 1px solid #becce9; }
.form-actions { margin-top: 12px; }
form button[type=submit] { border-radius: 9px; padding: 9px 20px; color: white; background: #2b4bad; }
form button:disabled { opacity: .5; }
@media (max-width: 550px) {
  .card-caption { flex-wrap: wrap; }
  .card-caption p, .card-caption :deep(.photo span) { font-size: 12px; }
  .handle { min-height: 26px; top: 0; width: 9%; }
}
</style>
