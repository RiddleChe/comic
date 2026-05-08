<script setup lang="ts">
defineProps<{ modelValue: boolean; label?: string }>()
defineEmits<{ 'update:modelValue': [value: boolean] }>()
</script>

<template>
  <div class="toggle-wrap">
    <div class="toggle" :class="{ on: modelValue }" @click="$emit('update:modelValue', !modelValue)">
      <div class="knob" />
    </div>
    <span v-if="label" class="toggle-label">{{ label }}</span>
  </div>
</template>

<style scoped>
.toggle-wrap { display: flex; align-items: center; gap: 0.6rem; cursor: pointer; }
.toggle {
  width: 44px; height: 24px; background: var(--a-border);
  border: 2px solid var(--a-border); position: relative;
  transition: background 0.2s; flex-shrink: 0;
}
.toggle.on { background: var(--a-or); border-color: var(--a-or); }
.knob {
  position: absolute; top: 2px; left: 2px;
  width: 16px; height: 16px; background: var(--a-wh);
  transition: transform 0.2s;
}
.toggle.on .knob { transform: translateX(20px); }
.toggle-label { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--a-wh); }
</style>
