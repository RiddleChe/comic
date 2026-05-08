<script setup lang="ts">
const props = defineProps<{ status: string }>()

const MAP: Record<string, { bg: string; color: string; label: string }> = {
  pending:   { bg: '#FFD000', color: '#09090F', label: 'ОЖИДАЕТ' },
  confirmed: { bg: '#1DB954', color: '#fff',    label: 'ПОДТВЕРЖДЕНО' },
  cancelled: { bg: '#C41230', color: '#fff',    label: 'ОТМЕНЕНО' },
  completed: { bg: '#333350', color: 'rgba(250,247,242,0.6)', label: 'ЗАВЕРШЕНО' },
  no_show:   { bg: '#C41230', color: '#fff',    label: 'НЕ ПРИШЁЛ' },
  attended:  { bg: '#1DB954', color: '#fff',    label: 'ПРИШЁЛ' },
  absent:    { bg: '#C41230', color: '#fff',    label: 'НЕ ПРИШЁЛ' },
  registered:{ bg: '#FF5500', color: '#fff',    label: 'ЗАПИСАН' },
  published: { bg: '#1DB954', color: '#fff',    label: 'ОПУБЛИКОВАНО' },
  draft:     { bg: '#333350', color: 'rgba(250,247,242,0.6)', label: 'ЧЕРНОВИК' },
  in_progress:{ bg: '#1DB954', color: '#fff',   label: 'АКТИВНО' },
}
</script>

<template>
  <span class="badge" :style="{ background: MAP[status]?.bg ?? '#333350', color: MAP[status]?.color ?? '#fff' }">
    {{ MAP[status]?.label ?? status.toUpperCase() }}
  </span>
</template>

<style scoped>
.badge {
  font-family: 'Barlow Condensed', sans-serif;
  font-size: 0.62rem; letter-spacing: 2px;
  padding: 0.18rem 0.55rem;
  border: 2px solid #09090F;
  display: inline-block; line-height: 1.4;
  white-space: nowrap;
}
</style>
