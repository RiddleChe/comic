<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { getPublicEvents, getCategories, registerForEvent } from '@/api/events'
import { getVenue } from '@/api/venue'
import AppNav from '@/components/client/AppNav.vue'
import AppFooter from '@/components/client/AppFooter.vue'

const events      = ref<any[]>([])
const categories  = ref<any[]>([])
const venue       = ref<any>(null)
const filterCat   = ref('')
const regModal    = ref(false)
const regEvent    = ref<any>(null)
const regForm     = ref({ name: '', phone: '' })
const regSuccess  = ref(false)
const regError    = ref('')
const regLoading  = ref(false)

const filtered = computed(() => {
  if (!filterCat.value) return events.value
  return events.value.filter(e => e.category_id === filterCat.value)
})

onMounted(async () => {
  const [ev, cat, vn] = await Promise.all([getPublicEvents(), getCategories(), getVenue().catch(() => null)])
  events.value     = ev.data
  categories.value = cat.data
  if (vn) venue.value = vn.data
})

function openReg(e: any) {
  regEvent.value  = e
  regForm.value   = { name: '', phone: '' }
  regSuccess.value = false
  regError.value   = ''
  regModal.value   = true
}

async function submitReg() {
  regError.value   = ''
  regLoading.value = true
  try {
    await registerForEvent(regEvent.value.id, regForm.value)
    regSuccess.value = true
  } catch (e: any) {
    const status = e.response?.status
    if (status === 409) regError.value = 'Вы уже записаны или мест нет'
    else regError.value = 'Ошибка. Попробуйте позже.'
  } finally {
    regLoading.value = false
  }
}

const CAT_COLORS: Record<string, string> = {
  'Киноклуб': 'linear-gradient(135deg,#C41230,#09090F)',
  'Мафия':    'linear-gradient(135deg,#1E1E30,#C41230)',
  'DnD':      'linear-gradient(135deg,#1a1a2e,#16213e)',
  'Бункер':   'linear-gradient(135deg,#0f3460,#16213e)',
  'Квиз':     'linear-gradient(135deg,#FF5500,#FFD000)',
  'Настольные игры': 'linear-gradient(135deg,#1DB954,#09090F)',
}
const CAT_ICONS: Record<string, string> = {
  'Киноклуб': '🎬', 'Мафия': '🎭', 'DnD': '🎲', 'Бункер': '☢️', 'Квиз': '🏆', 'Настольные игры': '🎯',
}
function catBg(name: string) {
  return CAT_COLORS[name] ?? 'linear-gradient(135deg,#FF5500,#09090F)'
}
function catIcon(name: string) {
  return CAT_ICONS[name] ?? '⭐'
}
function catName(id: string) {
  return categories.value.find(c => c.id === id)?.name ?? ''
}
function fmtDate(iso: string) {
  return new Date(iso).toLocaleString('ru', { day:'2-digit', month:'long', year:'numeric', hour:'2-digit', minute:'2-digit' })
}
function spotsLeft(e: any) {
  if (!e.max_participants) return null
  return e.available_spots ?? (e.max_participants - (e.registered_count ?? 0))
}
</script>

<template>
  <div>
    <AppNav />
    <div style="padding-top:60px">

      <!-- Hero -->
      <div class="events-hero">
        <div class="bg-speedlines" />
        <div class="sfx-bg" style="font-family:'Bebas Neue';font-size:15vw;position:absolute;right:-2%;top:-5%;color:rgba(255,85,0,0.08);-webkit-text-stroke:2px rgba(255,85,0,0.06)">★</div>
        <h1 class="events-hero-title">МЕРОПРИЯТИЯ</h1>
        <p class="events-hero-sub">Регулярные события для постоянных гостей и новичков</p>
      </div>

      <!-- Filters -->
      <div class="filter-bar">
        <button class="filter-btn" :class="{ active: !filterCat }" @click="filterCat=''">ВСЕ</button>
        <button
          v-for="c in categories" :key="c.id"
          class="filter-btn" :class="{ active: filterCat === c.id }"
          @click="filterCat = filterCat === c.id ? '' : c.id"
        >{{ c.name.toUpperCase() }}</button>
      </div>

      <!-- Events grid -->
      <div class="events-section">
        <div class="events-grid">
          <div v-if="filtered.length === 0" class="no-events">Мероприятий не найдено</div>
          <div v-for="e in filtered" :key="e.id" class="event-card">
            <div class="ecard-img" :style="{ background: catBg(catName(e.category_id)) }">
              <div class="ecard-icon">{{ catIcon(catName(e.category_id)) }}</div>
              <div class="ecard-tag-cat">{{ catName(e.category_id) }}</div>
              <div class="ecard-tag-date">{{ fmtDate(e.event_date) }}</div>
            </div>
            <div class="ecard-body">
              <div class="ecard-title">{{ e.title }}</div>
              <div v-if="e.description" class="ecard-desc">{{ e.description }}</div>
              <div class="ecard-meta">
                <span v-if="e.max_participants">{{ e.registered_count ?? 0 }}/{{ e.max_participants }} мест</span>
                <span v-else>Без ограничений</span>
                <span v-if="spotsLeft(e) !== null && spotsLeft(e) <= 3" class="ecard-few">Осталось мало!</span>
              </div>
              <button class="ecard-btn" @click="openReg(e)" :disabled="spotsLeft(e) === 0">
                {{ spotsLeft(e) === 0 ? 'МЕСТ НЕТ' : 'ЗАПИСАТЬСЯ' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Registration modal -->
    <Teleport to="body">
      <div v-if="regModal" class="reg-overlay" @click.self="regModal=false">
        <div class="reg-modal">
          <button class="reg-close" @click="regModal=false">✕</button>
          <div v-if="!regSuccess">
            <div class="caption" style="margin-bottom:0.8rem">РЕГИСТРАЦИЯ</div>
            <div class="reg-title">{{ regEvent?.title }}</div>
            <div class="reg-date">{{ regEvent ? fmtDate(regEvent.event_date) : '' }}</div>
            <div class="reg-form">
              <div class="rf-field">
                <label class="rf-label">ИМЯ *</label>
                <input v-model="regForm.name" class="rf-input" placeholder="Ваше имя" />
              </div>
              <div class="rf-field">
                <label class="rf-label">ТЕЛЕФОН *</label>
                <input v-model="regForm.phone" class="rf-input" placeholder="+79001234567" />
              </div>
            </div>
            <div v-if="regError" class="reg-error">{{ regError }}</div>
            <div class="btn-starburst" style="width:100%" @click="submitReg">
              <span class="btn-inner" style="width:100%;text-align:center">{{ regLoading ? 'ОТПРАВЛЯЕМ...' : 'ЗАПИСАТЬСЯ' }}</span>
            </div>
          </div>
          <div v-else class="reg-success">
            <div class="success-icon">✓</div>
            <div class="success-title">ЗАПИСАН!</div>
            <div class="success-sub">До встречи на «{{ regEvent?.title }}»</div>
            <button class="btn-starburst" style="margin-top:1.5rem" @click="regModal=false"><span class="btn-inner">ОТЛИЧНО</span></button>
          </div>
        </div>
      </div>
    </Teleport>

    <AppFooter :venue="venue" />
  </div>
</template>

<style scoped>
.events-hero {
  background: var(--bk2); border-bottom: 4px solid var(--or);
  padding: 5rem 3rem 4rem; position: relative; overflow: hidden;
}
.events-hero-title { font-family: 'Bebas Neue', sans-serif; font-size: clamp(4rem,12vw,10rem); color: var(--wh); text-shadow: 6px 6px 0 var(--or); line-height: 0.85; }
.events-hero-sub { font-family: 'Oswald', sans-serif; font-size: 1rem; color: rgba(250,247,242,0.6); margin-top: 1rem; }

.filter-bar { background: var(--bk); border-bottom: 3px solid rgba(255,85,0,0.2); padding: 1rem 3rem; display: flex; gap: 0.5rem; flex-wrap: wrap; }
.filter-btn { font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 0.72rem; letter-spacing: 2px; padding: 0.4rem 1rem; background: transparent; border: 2px solid rgba(250,247,242,0.15); color: rgba(250,247,242,0.5); cursor: pointer; transition: all 0.15s; }
.filter-btn.active { border-color: var(--or); color: var(--or); background: rgba(255,85,0,0.08); }
.filter-btn:hover { border-color: var(--or); color: var(--or); }

.events-section { background: var(--bk); padding: 3rem 2rem 5rem; min-height: 40vh; }
.events-grid { max-width: 1280px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fill, minmax(320px,1fr)); gap: 1.5rem; }
.no-events { color: rgba(250,247,242,0.4); font-family: 'Oswald', sans-serif; font-size: 1rem; grid-column: 1/-1; text-align: center; padding: 3rem; }
.event-card { background: var(--bk2); border: 3px solid rgba(250,247,242,0.08); transition: border-color 0.15s; }
.event-card:hover { border-color: var(--or); }
.ecard-img { height: 190px; position: relative; display: flex; align-items: center; justify-content: center; }
.ecard-icon { font-size: 4rem; }
.ecard-tag-cat { position: absolute; top: 0.7rem; left: 0.7rem; background: var(--or); color: var(--bk); font-family: 'Oswald', sans-serif; font-size: 0.65rem; letter-spacing: 2px; text-transform: uppercase; padding: 0.2rem 0.6rem; border: 2px solid var(--bk); }
.ecard-tag-date { position: absolute; bottom: 0.7rem; right: 0.7rem; background: var(--ye); color: var(--bk); font-family: 'Oswald', sans-serif; font-size: 0.65rem; letter-spacing: 1px; padding: 0.2rem 0.6rem; border: 2px solid var(--bk); }
.ecard-body { padding: 1.2rem; }
.ecard-title { font-family: 'Bebas Neue', sans-serif; font-size: 1.4rem; letter-spacing: 2px; color: var(--wh); margin-bottom: 0.4rem; }
.ecard-desc { font-family: 'Oswald', sans-serif; font-size: 0.82rem; color: rgba(250,247,242,0.55); line-height: 1.5; margin-bottom: 0.8rem; }
.ecard-meta { font-family: 'Oswald', sans-serif; font-size: 0.75rem; color: rgba(250,247,242,0.4); display: flex; gap: 0.8rem; align-items: center; margin-bottom: 1rem; }
.ecard-few { color: var(--rd); font-weight: 600; }
.ecard-btn { width: 100%; font-family: 'Bebas Neue', sans-serif; font-size: 1rem; letter-spacing: 3px; padding: 0.7rem; background: var(--or); color: var(--bk); border: 3px solid var(--bk); box-shadow: 3px 3px 0 var(--bk); cursor: pointer; transition: all 0.15s; }
.ecard-btn:hover:not(:disabled) { transform: translate(-2px,-2px); box-shadow: 5px 5px 0 var(--bk); background: var(--ye); }
.ecard-btn:disabled { opacity: 0.4; cursor: not-allowed; }

/* Registration modal */
.reg-overlay { position: fixed; inset: 0; background: rgba(9,9,15,0.88); z-index: 300; display: flex; align-items: center; justify-content: center; padding: 1rem; }
.reg-modal { background: var(--bk2); border: 4px solid var(--or); box-shadow: 8px 8px 0 var(--bk); width: 100%; max-width: 440px; padding: 2rem; position: relative; animation: popIn 0.25s ease-out; }
.reg-close { position: absolute; top: 1rem; right: 1rem; background: none; border: none; color: rgba(250,247,242,0.4); font-size: 1.4rem; cursor: pointer; }
.reg-close:hover { color: var(--rd); }
.reg-title { font-family: 'Bebas Neue', sans-serif; font-size: 1.8rem; letter-spacing: 2px; color: var(--wh); margin-bottom: 0.3rem; }
.reg-date { font-family: 'Oswald', sans-serif; font-size: 0.8rem; color: rgba(250,247,242,0.5); margin-bottom: 1.5rem; }
.reg-form { display: flex; flex-direction: column; gap: 0; margin-bottom: 1.2rem; }
.rf-field { margin-bottom: 1rem; }
.rf-label { display: block; font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 0.65rem; letter-spacing: 2.5px; color: rgba(250,247,242,0.38); margin-bottom: 0.35rem; }
.rf-input { width: 100%; background: var(--bk); border: 2px solid rgba(250,247,242,0.1); color: var(--wh); font-family: 'Oswald', sans-serif; font-size: 0.9rem; padding: 0.55rem 0.85rem; outline: none; transition: border-color 0.15s; }
.rf-input:focus { border-color: var(--or); }
.reg-error { font-family: 'Oswald', sans-serif; font-size: 0.8rem; color: #ff6b6b; margin-bottom: 0.8rem; }
.reg-success { text-align: center; padding: 1rem; }
.success-icon { font-size: 4rem; color: #1DB954; margin-bottom: 0.5rem; }
.success-title { font-family: 'Bebas Neue', sans-serif; font-size: 3rem; letter-spacing: 4px; color: var(--wh); }
.success-sub { font-family: 'Oswald', sans-serif; font-size: 0.9rem; color: rgba(250,247,242,0.6); margin-top: 0.5rem; }
</style>
