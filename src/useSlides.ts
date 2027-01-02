import { ref } from 'vue'

// A wheel step and a direct selection share the same position.
export function useSlides(count: number) {
  const active = ref(0)
  const forward = ref(true)
  const turning = ref(false)

  function enter(back: boolean) {
    turning.value = false
    active.value = back ? count - 1 : 0
  }
  function choose(next: number) {
    if (next === active.value || next < 0 || next >= count) return false
    forward.value = next > active.value
    turning.value = true
    active.value = next
    return true
  }
  function hasStep(direction: number) {
    return direction > 0 ? active.value < count - 1 : active.value > 0
  }
  function step(direction: number) {
    return choose(active.value + direction)
  }
  return { active, forward, turning, enter, choose, step, hasStep }
}
