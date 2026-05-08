<script setup lang="ts">
defineProps<{ open: boolean; title: string; wide?: boolean }>()
defineEmits<{ close: [] }>()
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="overlay" @click.self="$emit('close')">
      <div class="modal" :class="{ wide }">
        <div class="modal-header">
          <span class="modal-title">{{ title }}</span>
          <button class="modal-close" @click="$emit('close')">✕</button>
        </div>
        <div class="modal-body">
          <slot />
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.overlay {
  position: fixed; inset: 0;
  background: rgba(9,9,15,0.88);
  z-index: 1000; display: flex;
  align-items: center; justify-content: center;
  padding: 1rem;
}
.modal {
  background: var(--a-panel);
  border: 4px solid var(--a-or);
  box-shadow: 8px 8px 0 var(--a-bk);
  width: 100%; max-width: 520px;
  max-height: 90vh; overflow-y: auto;
}
.modal.wide { max-width: 780px; }
.modal-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 1rem 1.4rem;
  border-bottom: 3px solid var(--a-border);
  background: var(--a-bk2);
}
.modal-title {
  font-family: 'Barlow Condensed', sans-serif;
  font-size: 1.4rem; letter-spacing: 3px; color: var(--a-wh);
}
.modal-close {
  background: none; border: none; color: var(--a-muted);
  cursor: pointer; font-size: 1.4rem; line-height: 1;
  font-family: 'Barlow Condensed', sans-serif;
  transition: color 0.15s;
}
.modal-close:hover { color: var(--a-rd); }
.modal-body { padding: 1.5rem 1.4rem; }
</style>
