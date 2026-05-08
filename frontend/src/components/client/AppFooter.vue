<script setup lang="ts">
defineProps<{ venue?: any }>()
</script>

<template>
  <footer class="footer">
    <div class="footer-inner">
      <div class="footer-logo">КОМИКС</div>
      <div class="footer-info">
        <div v-if="venue?.address" class="footer-line">{{ venue.address }}</div>
        <div v-if="venue?.phone" class="footer-line">{{ venue.phone }}</div>
        <div v-if="venue?.working_hours" class="footer-line">{{ venue.working_hours }}</div>
      </div>
      <div class="footer-links">
        <a v-if="venue?.vk_url" :href="venue.vk_url" target="_blank" class="footer-vk">ВКонтакте</a>
      </div>
      <div class="footer-copy">© {{ new Date().getFullYear() }} Антикафе «Комикс»</div>
    </div>
  </footer>
</template>

<style scoped>
.footer { background: var(--bk2); border-top: 4px solid var(--or); padding: 3rem 2rem 2rem; }
.footer-inner { max-width: 1280px; margin: 0 auto; display: flex; flex-wrap: wrap; gap: 2rem; align-items: flex-start; }
.footer-logo { font-family: 'Bebas Neue', sans-serif; font-size: 3rem; letter-spacing: 6px; color: var(--or); flex-basis: 100%; }
.footer-info { display: flex; flex-direction: column; gap: 0.3rem; }
.footer-line { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: rgba(250,247,242,0.6); }
.footer-vk { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--or); text-decoration: none; border-bottom: 1px solid var(--or); transition: opacity 0.15s; }
.footer-vk:hover { opacity: 0.7; }
.footer-copy { flex-basis: 100%; font-family: 'Oswald', sans-serif; font-size: 0.72rem; color: rgba(250,247,242,0.3); letter-spacing: 1px; margin-top: 1rem; }
</style>
