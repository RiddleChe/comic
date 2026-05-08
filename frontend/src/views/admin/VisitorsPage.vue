<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { getVisitors, getVisitorById } from '@/api/visitors'
import { getZones } from '@/api/zones'
import StatusBadge from '@/components/ui/StatusBadge.vue'

const visitors  = ref<any[]>([])
const zones     = ref<any[]>([])
const search    = ref('')
const selected  = ref<any>(null)
const loading   = ref(true)
const detailTab = ref<'visits' | 'bookings'>('visits')

const filtered = computed(() => {
  if (!search.value) return visitors.value
  const q = search.value.toLowerCase()
  return visitors.value.filter(v =>
    v.name?.toLowerCase().includes(q) || v.phone?.includes(q)
  )
})

function zoneName(id: string) {
  return zones.value.find(z => z.id === id)?.name ?? id.slice(0, 8) + '...'
}

async function openVisitor(v: any) {
  selected.value  = null
  detailTab.value = 'visits'
  const res = await getVisitorById(v.id)
  selected.value  = res.data
}

function fmtDate(iso: string) {
  return new Date(iso).toLocaleDateString('ru', { day: '2-digit', month: '2-digit', year: 'numeric' })
}
function fmtDateTime(iso: string) {
  return new Date(iso).toLocaleString('ru', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(async () => {
  const [vRes, zRes] = await Promise.all([getVisitors(), getZones()])
  visitors.value = vRes.data
  zones.value    = zRes.data
  loading.value  = false
})
</script>

<template>
  <div>
    <div class="sec-header">
      <div><h1 class="sec-title">ПОСЕТИТЕЛИ</h1></div>
    </div>

    <div class="search-wrap">
      <input v-model="search" class="search-input" placeholder="Поиск по имени или телефону..." />
    </div>

    <div v-if="loading" class="empty-msg">Загрузка...</div>
    <div v-else class="table-card">
      <table class="vtable">
        <thead><tr>
          <th>Посетитель</th>
          <th>Телефон</th>
          <th>Зарегистрирован</th>
          <th>Броней</th>
          <th>Посещений</th>
          <th>Потрачено</th>
          <th>Последний визит</th>
        </tr></thead>
        <tbody>
          <tr v-for="v in filtered" :key="v.id" class="vrow" @click="openVisitor(v)">
            <td><span class="vname">{{ v.name }}</span></td>
            <td>{{ v.phone }}</td>
            <td class="nowrap">{{ fmtDate(v.created_at) }}</td>
            <td><span class="vcount">{{ v.bookings_count }}</span></td>
            <td><span class="vcount">{{ v.visits_count }}</span></td>
            <td><span class="vspent">{{ v.total_spent > 0 ? Number(v.total_spent).toFixed(0) + ' ₽' : '—' }}</span></td>
            <td class="nowrap">{{ v.last_visit ? fmtDateTime(v.last_visit) : '—' }}</td>
          </tr>
          <tr v-if="filtered.length === 0">
            <td colspan="7" class="empty-cell">НЕТ ДАННЫХ</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Visitor detail modal -->
    <Teleport to="body">
      <div v-if="selected" class="overlay" @click.self="selected=null">
        <div class="v-modal">
          <div class="v-header">
            <span class="v-title">{{ selected.name?.toUpperCase() }}</span>
            <button class="v-close" @click="selected=null">ЗАКРЫТЬ</button>
          </div>
          <div class="v-body">
            <!-- Stats -->
            <div class="v-stats">
              <div class="vstat"><div class="vsl">Телефон</div><div class="vsv">{{ selected.phone }}</div></div>
              <div class="vstat"><div class="vsl">С нами с</div><div class="vsv">{{ fmtDate(selected.created_at) }}</div></div>
              <div class="vstat"><div class="vsl">Броней</div><div class="vsv num">{{ selected.bookings_count }}</div></div>
              <div class="vstat"><div class="vsl">Посещений</div><div class="vsv num">{{ selected.visits_count }}</div></div>
              <div class="vstat"><div class="vsl">Потрачено</div><div class="vsv spent">{{ Number(selected.total_spent).toFixed(0) }} ₽</div></div>
              <div v-if="selected.avg_duration_minutes" class="vstat">
                <div class="vsl">Среднее время</div>
                <div class="vsv">{{ selected.avg_duration_minutes }} мин.</div>
              </div>
            </div>

            <!-- Tabs -->
            <div class="vtabs">
              <button class="vtab" :class="{ active: detailTab==='visits' }" @click="detailTab='visits'">
                ПОСЕЩЕНИЯ ({{ selected.visits.length }})
              </button>
              <button class="vtab" :class="{ active: detailTab==='bookings' }" @click="detailTab='bookings'">
                БРОНИРОВАНИЯ ({{ selected.bookings.length }})
              </button>
            </div>

            <!-- Visits -->
            <div v-if="detailTab === 'visits'">
              <div v-if="selected.visits.length === 0" class="empty-hist">Посещений нет</div>
              <div v-for="v in selected.visits" :key="v.id" class="hist-row">
                <div class="hist-left">
                  <div class="hist-date">{{ fmtDateTime(v.check_in_time) }}</div>
                  <div class="hist-zone">{{ zoneName(v.zone_id) }}</div>
                </div>
                <div class="hist-mid">
                  <span v-if="v.duration_minutes" class="hist-dur">{{ v.duration_minutes }} мин.</span>
                  <span class="hist-guests">{{ v.guests_count }} чел.</span>
                  <span v-if="v.tariff_type" class="hist-tariff">{{ v.tariff_type === 'group' ? 'Группа' : 'Станд.' }}</span>
                </div>
                <div class="hist-right">
                  <span v-if="v.final_price" class="hist-price">{{ Number(v.final_price).toFixed(0) }} ₽</span>
                  <StatusBadge :status="v.status" />
                </div>
              </div>
            </div>

            <!-- Bookings -->
            <div v-if="detailTab === 'bookings'">
              <div v-if="selected.bookings.length === 0" class="empty-hist">Броней нет</div>
              <div v-for="b in selected.bookings" :key="b.id" class="hist-row">
                <div class="hist-left">
                  <div class="hist-date">{{ fmtDateTime(b.start_time) }}</div>
                  <div class="hist-zone">{{ zoneName(b.zone_id) }}</div>
                </div>
                <div class="hist-mid">
                  <span class="hist-dur">{{ b.duration_min }} мин.</span>
                  <span class="hist-guests">{{ b.guests_count }} чел.</span>
                </div>
                <div class="hist-right">
                  <StatusBadge :status="b.status" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.search-wrap { margin-bottom: 1.2rem; }
.search-input {
  width: 100%; max-width: 420px;
  background: var(--a-bk2); border: 2px solid var(--a-border); color: var(--a-wh);
  font-family: 'Oswald', sans-serif; font-size: 0.9rem; padding: 0.55rem 0.85rem; outline: none;
  transition: border-color 0.15s;
}
.search-input:focus { border-color: var(--a-or); }

.table-card { background: var(--a-panel); border: 3px solid var(--a-border); overflow-x: auto; }
.vtable { width: 100%; border-collapse: collapse; font-family: 'Oswald', sans-serif; }
.vtable th {
  padding: 0.7rem 1rem; text-align: left; font-size: 0.62rem; letter-spacing: 2.5px;
  text-transform: uppercase; color: var(--a-or); font-weight: 600;
  background: var(--a-bk2); border-bottom: 3px solid var(--a-or);
}
.vtable td { padding: 0.75rem 1rem; font-size: 0.88rem; color: var(--a-wh); border-bottom: 1px solid var(--a-border); }
.vtable td.nowrap { white-space: nowrap; }
.vrow { cursor: pointer; transition: background 0.1s; }
.vrow:hover td { background: rgba(255,85,0,0.06); }
.vname { font-weight: 600; }
.vcount { font-family: 'Barlow Condensed', sans-serif; font-size: 1.2rem; color: var(--a-or); }
.vspent { font-family: 'Barlow Condensed', sans-serif; font-size: 1rem; color: #1DB954; }
.empty-cell, .empty-msg { text-align: center; padding: 3rem; color: var(--a-muted); font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; letter-spacing: 3px; }

/* Modal */
.overlay { position: fixed; inset: 0; background: rgba(9,9,15,0.88); z-index: 1000; display: flex; align-items: center; justify-content: center; padding: 1rem; }
.v-modal { background: var(--a-panel); border: 4px solid var(--a-or); box-shadow: 8px 8px 0 var(--a-bk); width: 100%; max-width: 680px; max-height: 90vh; overflow-y: auto; }
.v-header { display: flex; align-items: center; justify-content: space-between; padding: 1rem 1.4rem; border-bottom: 3px solid var(--a-border); background: var(--a-bk2); }
.v-title { font-family: 'Barlow Condensed', sans-serif; font-size: 1.4rem; letter-spacing: 3px; color: var(--a-wh); }
.v-close { background: none; border: 2px solid var(--a-border); color: var(--a-muted); cursor: pointer; font-family: 'Barlow Condensed', sans-serif; font-size: 0.75rem; letter-spacing: 2px; padding: 0.2rem 0.7rem; transition: all 0.15s; }
.v-close:hover { border-color: var(--a-rd); color: var(--a-rd); }
.v-body { padding: 1.5rem 1.4rem; }

.v-stats { display: flex; flex-wrap: wrap; gap: 1.5rem; margin-bottom: 1.5rem; background: var(--a-bk2); border: 1.5px solid var(--a-border); padding: 1rem; }
.vstat { }
.vsl { font-family: 'Oswald', sans-serif; font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-muted); margin-bottom: 0.15rem; }
.vsv { font-family: 'Oswald', sans-serif; font-size: 0.9rem; color: var(--a-wh); }
.vsv.num { font-family: 'Barlow Condensed', sans-serif; font-size: 1.5rem; color: var(--a-or); }
.vsv.spent { font-family: 'Barlow Condensed', sans-serif; font-size: 1.5rem; color: #1DB954; }

.vtabs { display: flex; border-bottom: 3px solid var(--a-border); margin-bottom: 1rem; }
.vtab { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 0.82rem; letter-spacing: 2px; padding: 0.5rem 1rem; background: none; border: none; cursor: pointer; color: var(--a-muted); border-bottom: 3px solid transparent; margin-bottom: -3px; transition: color 0.15s; }
.vtab.active { color: var(--a-or); border-bottom-color: var(--a-or); }

.empty-hist { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--a-muted); padding: 1rem 0; }
.hist-row { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.6rem 0; border-bottom: 1px solid var(--a-border); flex-wrap: wrap; }
.hist-left { min-width: 160px; }
.hist-date { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--a-wh); }
.hist-zone { font-family: 'Oswald', sans-serif; font-size: 0.72rem; color: var(--a-muted); margin-top: 0.1rem; }
.hist-mid { display: flex; gap: 0.5rem; flex-wrap: wrap; }
.hist-dur, .hist-guests, .hist-tariff { font-family: 'Oswald', sans-serif; font-size: 0.75rem; color: var(--a-muted); padding: 0.1rem 0.4rem; border: 1.5px solid var(--a-border); }
.hist-right { display: flex; align-items: center; gap: 0.6rem; }
.hist-price { font-family: 'Barlow Condensed', sans-serif; font-size: 1rem; color: #1DB954; }
</style>
