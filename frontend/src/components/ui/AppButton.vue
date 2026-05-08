<script setup lang="ts">
defineProps<{
  variant?: 'primary' | 'secondary' | 'danger' | 'success' | 'yellow' | 'ghost'
  small?: boolean
  disabled?: boolean
  type?: 'button' | 'submit'
}>()
</script>

<template>
  <button
    :class="['app-btn', `app-btn--${variant ?? 'primary'}`, { 'app-btn--sm': small }]"
    :disabled="disabled"
    :type="type ?? 'button'"
  >
    <slot />
  </button>
</template>

<style scoped>
.app-btn {
  font-family: 'Barlow Condensed', sans-serif;
  font-size: 0.9rem; letter-spacing: 2px;
  padding: 0.5rem 1.4rem;
  border: 2.5px solid var(--a-bk);
  cursor: pointer; transition: all 0.12s;
  display: inline-block; line-height: 1.2;
}
.app-btn--sm { font-size: 0.8rem; padding: 0.3rem 0.9rem; }
.app-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.app-btn--primary  { background: var(--a-or); color: var(--a-bk); box-shadow: 3px 3px 0 var(--a-bk); }
.app-btn--danger   { background: var(--a-rd); color: #fff;        box-shadow: 3px 3px 0 var(--a-bk); }
.app-btn--success  { background: var(--a-gr); color: #fff;        box-shadow: 3px 3px 0 var(--a-bk); }
.app-btn--yellow   { background: var(--a-ye); color: var(--a-bk); box-shadow: 3px 3px 0 var(--a-bk); }
.app-btn--secondary { background: transparent; color: var(--a-wh); border-color: var(--a-border); }
.app-btn--ghost    { background: transparent; color: var(--a-or); border-color: var(--a-or); }

.app-btn--primary:not(:disabled):hover,
.app-btn--danger:not(:disabled):hover,
.app-btn--success:not(:disabled):hover,
.app-btn--yellow:not(:disabled):hover  { transform: translate(-2px, -2px); box-shadow: 5px 5px 0 var(--a-bk); }
.app-btn--secondary:not(:disabled):hover { border-color: var(--a-or); color: var(--a-or); }
.app-btn--ghost:not(:disabled):hover    { background: rgba(255,85,0,0.12); }
</style>
