<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { getDashboard } from '@/api/visits'
import { useNotificationsStore } from '@/stores/notifications'
import StatusBadge from '@/components/ui/StatusBadge.vue'

const notifs  = useNotificationsStore()
const loading = ref(true)
const data    = ref<any>(null)

onMounted(async () => {
  try {
    const res = await getDashboard()
    data.value = res.data
    notifs.setNewBookings(res.data.bookings_today?.new_count ?? 0)
  } finally {
    loading.value = false
  }
})

const zonesOccupied = computed(() =>
  data.value?.zone_occupancy?.filter((z: any) => z.active_visitors > 0).length ?? 0
)

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('ru', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}

function pctColor(pct: number) {
  if (pct >= 100) return '#C41230'
  if (pct >= 70)  return '#FF5500'
  return '#1DB954'
}
</script>

<template>
  <div>
    <div class="sec-header">
      <div>
        <div class="sec-sub">Антикафе Комикс</div>
        <h1 class="sec-title">ДАШБОРД</h1>
      </div>
      <div class="today-label">{{ new Date().toLocaleDateString('ru') }}</div>
    </div>

    <div v-if="loading" class="loading">Загрузка...</div>

    <template v-else-if="data">
      <!-- Stats row -->
      <div class="stats-row">
        <div class="stat-card accent">
          <div class="stat-label">Брони сегодня</div>
          <div class="stat-value or">{{ data.bookings_today.count }}</div>
          <div class="stat-sub">{{ data.bookings_today.bookings?.filter((b:any)=>b.status==='confirmed').length ?? 0 }} подтверждено</div>
        </div>
        <div class="stat-card" :class="{ accent: data.bookings_today.new_count > 0 }">
          <div class="stat-label">Новые заявки</div>
          <div class="stat-value" :class="data.bookings_today.new_count > 0 ? 'rd' : ''">{{ data.bookings_today.new_count }}</div>
          <div class="stat-sub">не просмотрено</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Ближайших событий</div>
          <div class="stat-value">{{ data.upcoming_events.length }}</div>
          <div class="stat-sub">в ближайшие 7 дней</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Зон занято</div>
          <div class="stat-value">{{ zonesOccupied }}/{{ data.zone_occupancy.length }}</div>
          <div class="stat-sub">активных зон</div>
        </div>
      </div>

      <!-- Three cards -->
      <div class="cards-grid">
        <!-- Bookings today -->
        <div class="card">
          <div class="card-head">
            <span class="card-title">БРОНИ НА СЕГОДНЯ</span>
            <span v-if="data.bookings_today.new_count > 0" class="new-badge">{{ data.bookings_today.new_count }} НОВЫХ</span>
          </div>
          <div v-if="data.bookings_today.bookings.length === 0" class="empty-msg">Нет броней на сегодня</div>
          <div
            v-for="b in data.bookings_today.bookings" :key="b.id"
            class="booking-row" :class="{ 'is-new': b.is_new }"
          >
            <div class="booking-info">
              <div class="booking-name">
                <span v-if="b.is_new" class="dot-or" />
                {{ b.visitor?.name ?? '—' }}
              </div>
              <div class="booking-meta">{{ b.zone_id }} · {{ new Date(b.start_time).toLocaleTimeString('ru', { hour:'2-digit', minute:'2-digit' }) }} · {{ b.guests_count }} чел.</div>
            </div>
            <StatusBadge :status="b.status" />
          </div>
        </div>

        <!-- Zone occupancy -->
        <div class="card">
          <div class="card-title" style="margin-bottom:1rem">ЗАПОЛНЕННОСТЬ ЗОН</div>
          <div v-for="z in data.zone_occupancy" :key="z.zone_id" class="zone-row">
            <div class="zone-head">
              <span class="zone-name">{{ z.zone_name }}</span>
              <span class="zone-count" :style="{ color: pctColor(z.occupancy_percent) }">{{ z.active_visitors }}/{{ z.capacity }}</span>
            </div>
            <div class="progress-bg">
              <div class="progress-fill" :style="{ width: Math.min(z.occupancy_percent,100)+'%', background: pctColor(z.occupancy_percent) }" />
            </div>
          </div>
        </div>

        <!-- Upcoming events -->
        <div class="card">
          <div class="card-title" style="margin-bottom:1rem">БЛИЖАЙШИЕ МЕРОПРИЯТИЯ</div>
          <div v-if="data.upcoming_events.length === 0" class="empty-msg">Нет мероприятий</div>
          <div v-for="ev in data.upcoming_events" :key="ev.event_id" class="event-row">
            <div class="event-head">
              <div>
                <div class="event-name">{{ ev.title }}</div>
                <div class="event-date">{{ formatDate(ev.event_date) }}</div>
              </div>
              <div class="event-count">
                <div class="event-reg">{{ ev.registered_count }}</div>
                <div class="event-limit">{{ ev.free_spots !== null ? `/ ${ev.registered_count + ev.free_spots}` : 'без лимита' }}</div>
              </div>
            </div>
            <div v-if="ev.free_spots !== null" class="progress-bg" style="margin-top:0.4rem">
              <div class="progress-fill" :style="{
                width: Math.min((ev.registered_count / (ev.registered_count + ev.free_spots)) * 100, 100) + '%',
                background: (ev.registered_count / (ev.registered_count + ev.free_spots)) >= 0.9 ? '#C41230' : '#FF5500'
              }" />
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.today-label { font-family: 'Oswald', sans-serif; font-size: 0.75rem; color: var(--a-muted); letter-spacing: 1px; }
.loading { color: var(--a-muted); padding: 3rem; text-align: center; }

.stats-row { display: flex; gap: 1rem; margin-bottom: 2rem; flex-wrap: wrap; }
.stat-card {
  flex: 1; min-width: 160px;
  background: var(--a-panel); border: 3px solid var(--a-border); padding: 1.4rem;
}
.stat-card.accent { border-color: var(--a-or); }
.stat-label { font-family: 'Oswald', sans-serif; font-size: 0.6rem; letter-spacing: 3px; text-transform: uppercase; color: var(--a-muted); margin-bottom: 0.4rem; }
.stat-value { font-family: 'Barlow Condensed', sans-serif; font-size: 2.8rem; color: var(--a-wh); line-height: 1; }
.stat-value.or { color: var(--a-or); }
.stat-value.rd { color: var(--a-rd); }
.stat-sub { font-family: 'Oswald', sans-serif; font-size: 0.7rem; color: var(--a-muted); margin-top: 0.2rem; }

.cards-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1.5rem; }
.card { background: var(--a-panel); border: 3px solid var(--a-border); padding: 1.4rem; }
.card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
.card-title { font-family: 'Barlow Condensed', sans-serif; font-size: 1.2rem; letter-spacing: 3px; color: var(--a-wh); }
.new-badge { background: var(--a-rd); color: #fff; font-family: 'Barlow Condensed', sans-serif; font-size: 0.7rem; letter-spacing: 1px; padding: 0.1rem 0.5rem; border: 2px solid var(--a-bk); }
.empty-msg { color: var(--a-muted); font-family: 'Oswald', sans-serif; font-size: 0.85rem; }

.booking-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.6rem 0.8rem; background: var(--a-bk2);
  border: 1.5px solid var(--a-border); margin-bottom: 0.4rem; gap: 0.5rem;
}
.booking-row.is-new { border-color: var(--a-or); }
.booking-info { flex: 1; min-width: 0; }
.booking-name { display: flex; align-items: center; gap: 0.5rem; font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 0.85rem; color: var(--a-wh); }
.booking-meta { font-family: 'Oswald', sans-serif; font-size: 0.72rem; color: var(--a-muted); margin-top: 0.15rem; }
.dot-or { width: 7px; height: 7px; background: var(--a-or); display: inline-block; flex-shrink: 0; }

.zone-row { margin-bottom: 0.9rem; }
.zone-head { display: flex; justify-content: space-between; margin-bottom: 0.3rem; }
.zone-name { font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 0.82rem; color: var(--a-wh); }
.zone-count { font-family: 'Barlow Condensed', sans-serif; font-size: 0.9rem; }
.progress-bg { height: 8px; background: var(--a-border); position: relative; }
.progress-fill { position: absolute; left: 0; top: 0; bottom: 0; transition: width 0.4s; }

.event-row { padding: 0.7rem 0.9rem; background: var(--a-bk2); border: 1.5px solid var(--a-border); border-left: 4px solid var(--a-or); margin-bottom: 0.5rem; }
.event-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.5rem; }
.event-name { font-family: 'Barlow Condensed', sans-serif; font-size: 1rem; letter-spacing: 1.5px; color: var(--a-wh); line-height: 1.1; }
.event-date { font-family: 'Oswald', sans-serif; font-size: 0.7rem; color: var(--a-muted); margin-top: 0.2rem; }
.event-count { text-align: right; flex-shrink: 0; }
.event-reg { font-family: 'Barlow Condensed', sans-serif; font-size: 1.3rem; color: var(--a-or); line-height: 1; }
.event-limit { font-family: 'Oswald', sans-serif; font-size: 0.6rem; color: var(--a-muted); letter-spacing: 1px; }
</style>
