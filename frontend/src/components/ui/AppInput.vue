<script setup lang="ts">
defineProps<{
  label?: string; modelValue: string | number
  type?: string; placeholder?: string
  required?: boolean; rows?: number
}>()
defineEmits<{ 'update:modelValue': [value: string] }>()
</script>

<template>
  <div class="field">
    <label v-if="label" class="field-label">
      {{ label }}<span v-if="required" class="req"> *</span>
    </label>
    <textarea
      v-if="rows"
      :value="String(modelValue)"
      :placeholder="placeholder"
      :rows="rows"
      class="field-input"
      @input="$emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
    />
    <input
      v-else
      :type="type ?? 'text'"
      :value="modelValue"
      :placeholder="placeholder"
      class="field-input"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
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
.field-input {
  width: 100%; background: var(--a-bk2);
  border: 2px solid var(--a-border); color: var(--a-wh);
  font-family: 'Oswald', sans-serif; font-size: 0.9rem;
  padding: 0.55rem 0.85rem; outline: none;
  resize: vertical; transition: border-color 0.15s;
}
.field-input:focus { border-color: var(--a-or); }
</style>
