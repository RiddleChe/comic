<script setup lang="ts">
defineProps<{ role: string }>()
</script>

<template>
  <span class="role-badge" :class="role">
    {{ role === 'owner' ? 'ВЛАДЕЛЕЦ' : 'АДМИНИСТРАТОР' }}
  </span>
</template>

<style scoped>
.role-badge {
  font-family: 'Barlow Condensed', sans-serif;
  font-size: 0.6rem; letter-spacing: 2.5px;
  padding: 0.15rem 0.65rem;
  border: 2px solid #09090F;
  display: inline-block;
}
.owner { background: var(--a-ye); color: var(--a-bk); border-color: #09090F; }
.admin { background: var(--a-border); color: var(--a-muted); border-color: var(--a-border); }
</style>
