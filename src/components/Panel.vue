<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref, useId } from 'vue'
import Icon from './Icon.vue'
import { t } from '@/i18n'

defineProps<{ title: string }>()
const emit = defineEmits<{ close: [] }>()
const el = ref<HTMLDialogElement>()
const id = useId()
onMounted(() => el.value?.showModal())
onBeforeUnmount(() => el.value?.close())
function dismissOutside(e: MouseEvent) {
  const box = el.value!.getBoundingClientRect()
  if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom)
    emit('close')
}
</script>

<template>
  <Teleport to="body">
    <dialog ref="el" :aria-labelledby="id" @cancel.prevent="emit('close')" @click.self="dismissOutside">
      <div class="dialog-title">
        <h2 :id="id">{{ title }}</h2>
        <button :aria-label="t('common.close')" @click="emit('close')"><Icon name="close" /></button>
      </div>
      <slot />
    </dialog>
  </Teleport>
</template>
