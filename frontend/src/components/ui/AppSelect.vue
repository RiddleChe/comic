<script setup lang="ts">
defineProps<{
  label?: string; modelValue: string
  options: { value: string; label: string }[]
  required?: boolean
}>()
defineEmits<{ 'update:modelValue': [value: string] }>()
</script>

<template>
  <div class="field">
    <label v-if="label" class="field-label">
      {{ label }}<span v-if="required" class="req"> *</span>
    </label>
    <select
      :value="modelValue"
      class="field-select"
      @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
    >
      <option v-for="opt in options" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
    </select>
  </div>
</template>

<style scoped>
.field { margin-bottom: 1rem; }
.field-label {
  display: block; font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.65rem; letter-spacing: 2.5px; text-transform: uppercase;
  color: var(--a-muted); margin-bottom: 0.35rem;
}
.req { color: var(--a-or); }
.field-select {
  width: 100%; background: var(--a-bk2);
  border: 2px solid var(--a-border); color: var(--a-wh);
  font-family: 'Oswald', sans-serif; font-size: 0.9rem;
  padding: 0.55rem 0.85rem; outline: none; cursor: pointer;
  transition: border-color 0.15s;
}
.field-select:focus { border-color: var(--a-or); }
option { background: var(--a-bk2); }
</style>
