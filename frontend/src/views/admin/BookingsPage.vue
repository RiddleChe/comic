<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { adminGetBookings, adminUpdateBooking, adminMarkBookingSeen, createBooking } from '@/api/bookings'
import { getActiveVisits, checkIn, checkOut, getVisitCalculation } from '@/api/visits'
import { getZones } from '@/api/zones'
import { getVisitors } from '@/api/visitors'
import { useNotificationsStore } from '@/stores/notifications'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import AppModal from '@/components/ui/AppModal.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppToggle from '@/components/ui/AppToggle.vue'

const notifs = useNotificationsStore()
const tab    = ref<'active' | 'planned'>('active')

// ─── Active visits ────────────────────────────────────────────────────────────
const visits     = ref<any[]>([])
const calcModal  = ref(false)
const calcData   = ref<any>(null)
const calcLoading = ref(false)

async function loadVisits() {
  const res = await getActiveVisits()
  visits.value = res.data
}

async function openCalc(visit: any) {
  calcLoading.value = true
  calcModal.value   = true
  calcData.value    = null
  try {
    const res = await getVisitCalculation(visit.id)
    calcData.value = res.data
  } finally {
    calcLoading.value = false
  }
}

async function doCheckOut(visit: any) {
  if (!confirm(`Выселить ${visit.visitor?.name ?? 'посетителя'}?`)) return
  await checkOut(visit.id)
  await loadVisits()
}

// ─── Bookings ─────────────────────────────────────────────────────────────────
const bookings      = ref<any[]>([])
const zones         = ref<any[]>([])
const allVisitors   = ref<any[]>([])
const filterDate    = ref('')
const filterZone    = ref('')
const filterStatus  = ref('')
const selected      = ref<any>(null)
const tariffModal   = ref(false)
const tariffType    = ref('standard')
const checkinBooking = ref<any>(null)
const createModal   = ref(false)
const createError   = ref('')

// Гостевой поиск в форме создания
const guestQuery       = ref('')
const showSuggestions  = ref(false)
const suggestionField  = ref<'name' | 'phone'>('name')

const guestSuggestions = computed(() => {
  const q = guestQuery.value.toLowerCase().trim()
  if (!q || q.length < 2) return []
  return allVisitors.value
    .filter(v => v.name?.toLowerCase().includes(q) || v.phone?.includes(q))
    .slice(0, 6)
})

function onNameInput(val: string) {
  newB.value.name  = val
  guestQuery.value = val
  suggestionField.value = 'name'
  showSuggestions.value = true
}

function onPhoneInput(val: string) {
  newB.value.phone = val
  guestQuery.value = val
  suggestionField.value = 'phone'
  showSuggestions.value = true
}

function selectGuest(v: any) {
  newB.value.name    = v.name
  newB.value.phone   = v.phone
  guestQuery.value   = ''
  showSuggestions.value = false
}

function hideSuggestions() {
  setTimeout(() => { showSuggestions.value = false }, 150)
}

const newB = ref({ name: '', phone: '', zone_id: '', date: '', time: '', duration_min: '60', guests_count: '1', activeNow: false, tariff_type: 'standard' })

const zoneOptions    = computed(() => [{ value: '', label: 'Все зоны' }, ...zones.value.map(z => ({ value: z.id, label: z.name }))])
const statusOptions  = [
  { value: '', label: 'Все статусы' },
  { value: 'pending',   label: 'Ожидает' },
  { value: 'confirmed', label: 'Подтверждено' },
  { value: 'cancelled', label: 'Отменено' },
  { value: 'completed', label: 'Завершено' },
  { value: 'no_show',   label: 'Не пришёл' },
]
const tariffOptions = [{ value: 'standard', label: 'Стандарт' }, { value: 'group', label: 'Групповой' }]

const filteredBookings = computed(() => bookings.value.filter(b => {
  if (filterDate.value) {
    const d = new Date(b.start_time).toLocaleDateString('ru')
    if (!d.includes(filterDate.value)) return false
  }
  if (filterZone.value && b.zone_id !== filterZone.value) return false
  if (filterStatus.value && b.status !== filterStatus.value) return false
  return true
}))

const newCount = computed(() => bookings.value.filter(b => b.is_new).length)

async function loadBookings() {
  const res = await adminGetBookings()
  bookings.value = res.data
  notifs.setNewBookings(res.data.filter((b:any) => b.is_new).length)
}

async function openBooking(b: any) {
  selected.value = b
  if (b.is_new) {
    await adminMarkBookingSeen(b.id)
    b.is_new = false
    notifs.setNewBookings(bookings.value.filter(x => x.is_new).length)
  }
}

async function updateStatus(id: string, status: string) {
  await adminUpdateBooking(id, status)
  await loadBookings()
  selected.value = null
}

function openCheckinModal(b: any) {
  checkinBooking.value = b
  tariffType.value     = 'standard'
  tariffModal.value    = true
}

async function doCheckin() {
  if (!checkinBooking.value) return
  await checkIn({ booking_id: checkinBooking.value.id, tariff_type: tariffType.value })
  tariffModal.value = false
  selected.value    = null
  tab.value         = 'active'
  await Promise.all([loadBookings(), loadVisits()])
}

async function submitCreateBooking() {
  createError.value = ''
  const b = newB.value
  try {
    if (b.activeNow) {
      await checkIn({
        tariff_type: b.tariff_type, name: b.name, phone: b.phone,
        zone_id: b.zone_id, guests_count: Number(b.guests_count),
      })
      tab.value = 'active'
      await loadVisits()
    } else {
      if (!b.date || !b.time) { createError.value = 'Укажите дату и время'; return }
      const start = new Date(`${b.date}T${b.time}:00`).toISOString()
      await createBooking({
        name: b.name, phone: b.phone, zone_id: b.zone_id,
        start_time: start, duration_min: Number(b.duration_min), guests_count: Number(b.guests_count),
      })
      await loadBookings()
    }
    createModal.value = false
    newB.value = { name: '', phone: '', zone_id: '', date: '', time: '', duration_min: '60', guests_count: '1', activeNow: false, tariff_type: 'standard' }
  } catch (e: any) {
    const status = e.response?.status
    const detail = e.response?.data?.detail
    if (status === 409) createError.value = 'Превышена вместимость зоны или время занято'
    else if (status === 422) createError.value = detail ?? 'Проверьте правильность введённых данных'
    else createError.value = 'Ошибка сервера. Попробуйте ещё раз.'
  }
}

function fmtTime(iso: string) {
  return new Date(iso).toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit' })
}
function fmtDate(iso: string) {
  return new Date(iso).toLocaleDateString('ru')
}

onMounted(async () => {
  await Promise.all([
    loadVisits(),
    loadBookings(),
    getZones().then((r: any) => zones.value = r.data),
    getVisitors().then((r: any) => allVisitors.value = r.data).catch(() => {}),
  ])
})
</script>

<template>
  <div>
    <div class="sec-header">
      <div>
        <div class="sec-sub" v-if="newCount > 0">{{ newCount }} новых</div>
        <h1 class="sec-title">БРОНИРОВАНИЯ</h1>
      </div>
      <AppButton @click="createModal = true">+ СОЗДАТЬ БРОНЬ</AppButton>
    </div>

    <!-- Tabs -->
    <div class="tabs">
      <button class="tab-btn" :class="{ active: tab === 'active' }" @click="tab = 'active'">
        СЕЙЧАС В ЗАВЕДЕНИИ
        <span v-if="visits.length > 0" class="tab-count">{{ visits.length }}</span>
      </button>
      <button class="tab-btn" :class="{ active: tab === 'planned' }" @click="tab = 'planned'">
        БРОНИРОВАНИЯ
        <span v-if="newCount > 0" class="tab-count rd">{{ newCount }}</span>
      </button>
    </div>

    <!-- Active visits -->
    <div v-if="tab === 'active'">
      <div v-if="visits.length === 0" class="empty-card">НИКОГО НЕТ В ЗАВЕДЕНИИ</div>
      <div v-else class="visits-grid">
        <div v-for="v in visits" :key="v.id" class="visit-card">
          <div class="visit-head">
            <div>
              <div class="visit-name">{{ v.visitor?.name ?? '—' }}</div>
              <div class="visit-phone">{{ v.visitor?.phone ?? '' }}</div>
            </div>
            <div class="visit-time-block">
              <div class="visit-checkin">{{ fmtTime(v.check_in_time) }}</div>
              <div class="visit-time-label">ВОШЁЛ</div>
            </div>
          </div>
          <div class="visit-tags">
            <span class="vtag">{{ zones.find(z=>z.id===v.zone_id)?.name ?? v.zone_id }}</span>
            <span class="vtag">{{ v.guests_count }} чел.</span>
            <span class="vtag">{{ v.tariff_type === 'group' ? 'Групповой' : 'Стандарт' }}</span>
          </div>
          <div class="visit-btns">
            <AppButton variant="secondary" small @click="openCalc(v)">РАСЧЁТ</AppButton>
            <AppButton variant="yellow" small @click="doCheckOut(v)">ВЫСЕЛИТЬ</AppButton>
          </div>
        </div>
      </div>
    </div>

    <!-- Bookings table -->
    <div v-if="tab === 'planned'">
      <div class="filters">
        <AppInput label="Дата" v-model="filterDate" placeholder="04.05.2025" />
        <AppSelect label="Зона" v-model="filterZone" :options="zoneOptions" />
        <AppSelect label="Статус" v-model="filterStatus" :options="statusOptions" />
        <AppButton v-if="filterDate || filterZone || filterStatus" variant="secondary" small
          @click="filterDate=''; filterZone=''; filterStatus=''">СБРОСИТЬ</AppButton>
      </div>
      <div class="table-card">
        <table class="btable">
          <thead><tr>
            <th></th><th>Гость</th><th>Зона</th><th>Дата</th><th>Время</th><th>Гостей</th><th>Статус</th>
          </tr></thead>
          <tbody>
            <tr v-for="b in filteredBookings" :key="b.id" class="brow" @click="openBooking(b)">
              <td><span v-if="b.is_new" class="dot-or" /></td>
              <td><span class="bname">{{ b.visitor?.name ?? '—' }}</span></td>
              <td>{{ zones.find(z=>z.id===b.zone_id)?.name ?? b.zone_id }}</td>
              <td class="nowrap">{{ fmtDate(b.start_time) }}</td>
              <td class="nowrap">{{ fmtTime(b.start_time) }}</td>
              <td class="nowrap">{{ b.guests_count }} чел.</td>
              <td><StatusBadge :status="b.status" /></td>
            </tr>
            <tr v-if="filteredBookings.length === 0">
              <td colspan="7" class="empty-cell">НЕТ ДАННЫХ</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Booking detail modal -->
    <AppModal :open="!!selected" :title="'БРОНЬ: ' + (selected?.visitor?.name ?? '').toUpperCase()" @close="selected=null">
      <div v-if="selected" class="detail-grid">
        <div><div class="dl">Гость</div><div class="dv">{{ selected.visitor?.name }}</div></div>
        <div><div class="dl">Телефон</div><div class="dv">{{ selected.visitor?.phone }}</div></div>
        <div><div class="dl">Зона</div><div class="dv">{{ zones.find(z=>z.id===selected.zone_id)?.name ?? selected.zone_id }}</div></div>
        <div><div class="dl">Дата</div><div class="dv">{{ fmtDate(selected.start_time) }}</div></div>
        <div><div class="dl">Время</div><div class="dv">{{ fmtTime(selected.start_time) }}</div></div>
        <div><div class="dl">Длительность</div><div class="dv">{{ selected.duration_min }} мин.</div></div>
        <div><div class="dl">Гостей</div><div class="dv">{{ selected.guests_count }} чел.</div></div>
        <div><div class="dl">Статус</div><StatusBadge :status="selected.status" /></div>
      </div>
      <div class="modal-actions" v-if="selected">
        <template v-if="selected.status === 'pending'">
          <AppButton variant="success" small @click="updateStatus(selected.id, 'confirmed')">ПОДТВЕРДИТЬ</AppButton>
          <AppButton variant="danger"  small @click="updateStatus(selected.id, 'cancelled')">ОТКЛОНИТЬ</AppButton>
        </template>
        <template v-else-if="selected.status === 'confirmed'">
          <AppButton variant="yellow" small @click="openCheckinModal(selected)">ЗАСЕЛИТЬ (ПРИШЁЛ)</AppButton>
          <AppButton variant="danger"  small @click="updateStatus(selected.id, 'cancelled')">ОТМЕНИТЬ</AppButton>
        </template>
        <span v-else class="no-actions">Действий нет</span>
      </div>
    </AppModal>

    <!-- Tariff select modal -->
    <AppModal :open="tariffModal" title="ВЫБОР ТАРИФА" @close="tariffModal=false">
      <p class="tariff-hint">Выберите тариф для заселения</p>
      <AppSelect label="Тариф" v-model="tariffType" :options="tariffOptions" />
      <div class="modal-actions">
        <AppButton variant="secondary" @click="tariffModal=false">ОТМЕНА</AppButton>
        <AppButton variant="yellow" @click="doCheckin">ЗАСЕЛИТЬ</AppButton>
      </div>
    </AppModal>

    <!-- Live calculation modal -->
    <AppModal :open="calcModal" title="ЖИВОЙ РАСЧЁТ" @close="calcModal=false">
      <div v-if="calcLoading" class="loading-sm">Считаем...</div>
      <div v-else-if="calcData" class="calc-body">
        <div class="calc-row"><span>Статус</span><StatusBadge :status="calcData.status" /></div>
        <div class="calc-row"><span>Время в заведении</span><strong>{{ calcData.current_duration_minutes }} мин.</strong></div>
        <div class="calc-row"><span>Текущая стоимость</span><strong class="price">{{ calcData.estimated_price?.toFixed(2) }} ₽</strong></div>
        <div v-if="calcData.calculation_details" class="calc-details">
          <div class="calc-row"><span>Первый час</span><span>{{ calcData.calculation_details.base_charge }} ₽</span></div>
          <div class="calc-row"><span>За минуты</span><span>{{ calcData.calculation_details.per_minute_charge }} ₽</span></div>
          <div v-if="calcData.calculation_details.stop_check_applied" class="calc-row stop">
            <span>Стоп-чек применён</span><span>{{ calcData.calculation_details.stop_check_price }} ₽</span>
          </div>
        </div>
      </div>
    </AppModal>

    <!-- Create booking/walkin modal -->
    <AppModal :open="createModal" title="СОЗДАТЬ БРОНЬ" @close="createModal=false; showSuggestions=false">
      <!-- Имя с автодополнением -->
      <div class="ac-wrap">
        <label class="ac-label">ИМЯ ГОСТЯ <span class="ac-req">*</span></label>
        <input
          class="ac-input"
          :value="newB.name"
          placeholder="Иван Петров"
          autocomplete="off"
          @input="onNameInput(($event.target as HTMLInputElement).value)"
          @focus="suggestionField='name'; showSuggestions=true"
          @blur="hideSuggestions"
        />
        <div v-if="showSuggestions && suggestionField === 'name' && guestSuggestions.length" class="ac-dropdown">
          <div
            v-for="v in guestSuggestions" :key="v.id"
            class="ac-item"
            @mousedown="selectGuest(v)"
          >
            <span class="ac-name">{{ v.name }}</span>
            <span class="ac-phone">{{ v.phone }}</span>
          </div>
        </div>
      </div>

      <!-- Телефон с автодополнением -->
      <div class="ac-wrap">
        <label class="ac-label">ТЕЛЕФОН <span class="ac-req">*</span></label>
        <input
          class="ac-input"
          :value="newB.phone"
          placeholder="+79001234567"
          autocomplete="off"
          @input="onPhoneInput(($event.target as HTMLInputElement).value)"
          @focus="suggestionField='phone'; showSuggestions=true"
          @blur="hideSuggestions"
        />
        <div v-if="showSuggestions && suggestionField === 'phone' && guestSuggestions.length" class="ac-dropdown">
          <div
            v-for="v in guestSuggestions" :key="v.id"
            class="ac-item"
            @mousedown="selectGuest(v)"
          >
            <span class="ac-name">{{ v.name }}</span>
            <span class="ac-phone">{{ v.phone }}</span>
          </div>
        </div>
      </div>
      <AppSelect label="Зона" v-model="newB.zone_id" :options="zones.filter(z=>z.is_active).map(z=>({value:z.id,label:z.name}))" required />
      <AppToggle v-model="newB.activeNow" label="Гость уже в заведении (walk-in)" style="margin-bottom:1rem" />
      <template v-if="newB.activeNow">
        <AppSelect label="Тариф" v-model="newB.tariff_type" :options="tariffOptions" />
        <AppInput label="Кол-во гостей" v-model="newB.guests_count" type="number" />
      </template>
      <template v-else>
        <div class="two-col">
          <AppInput label="Дата" v-model="newB.date" placeholder="2025-05-10" />
          <AppInput label="Время" v-model="newB.time" placeholder="14:00" />
        </div>
        <div class="two-col">
          <AppInput label="Длит. (мин)" v-model="newB.duration_min" type="number" />
          <AppInput label="Гостей" v-model="newB.guests_count" type="number" />
        </div>
      </template>
      <div v-if="createError" class="create-error">{{ createError }}</div>
      <div class="modal-actions" style="justify-content:flex-end">
        <AppButton variant="secondary" @click="createModal=false">ОТМЕНА</AppButton>
        <AppButton :disabled="!newB.name || !newB.phone || !newB.zone_id" @click="submitCreateBooking">СОЗДАТЬ</AppButton>
      </div>
    </AppModal>
  </div>
</template>

<style scoped>
.tabs { display: flex; margin-bottom: 1.5rem; border-bottom: 3px solid var(--a-border); }
.tab-btn {
  font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 0.88rem; letter-spacing: 2px;
  padding: 0.6rem 1.4rem; background: none; border: none; cursor: pointer;
  color: var(--a-muted); border-bottom: 3px solid transparent; margin-bottom: -3px;
  display: flex; align-items: center; gap: 0.5rem; transition: color 0.15s;
}
.tab-btn.active { color: var(--a-or); border-bottom-color: var(--a-or); }
.tab-count { background: var(--a-or); color: var(--a-bk); font-size: 0.7rem; padding: 0.05rem 0.45rem; }
.tab-count.rd { background: var(--a-rd); color: #fff; }

.empty-card {
  background: var(--a-panel); border: 3px solid var(--a-border);
  text-align: center; padding: 3rem;
  font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; letter-spacing: 3px; color: var(--a-muted);
}
.visits-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px,1fr)); gap: 0.8rem; }
.visit-card { background: var(--a-panel); border: 3px solid #1DB954; padding: 1.2rem; }
.visit-head { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.6rem; }
.visit-name { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.1rem; letter-spacing: 1.5px; color: var(--a-wh); }
.visit-phone { font-family: 'Oswald', sans-serif; font-size: 0.72rem; color: var(--a-muted); }
.visit-time-block { text-align: right; }
.visit-checkin { font-family: 'Barlow Condensed', sans-serif; font-weight: 800; font-size: 1.4rem; color: #1DB954; line-height: 1; }
.visit-time-label { font-family: 'Oswald', sans-serif; font-size: 0.6rem; color: var(--a-muted); letter-spacing: 1px; }
.visit-tags { display: flex; gap: 0.4rem; flex-wrap: wrap; margin-bottom: 0.75rem; }
.vtag { font-family: 'Oswald', sans-serif; font-size: 0.75rem; color: var(--a-muted); padding: 0.15rem 0.5rem; border: 1.5px solid var(--a-border); }
.visit-btns { display: flex; gap: 0.4rem; }

.filters { display: flex; gap: 0.75rem; margin-bottom: 1.2rem; flex-wrap: wrap; align-items: flex-end; }
.filters > * { flex: 0 0 170px; }
.table-card { background: var(--a-panel); border: 3px solid var(--a-border); overflow-x: auto; }
.btable { width: 100%; border-collapse: collapse; font-family: 'Oswald', sans-serif; }
.btable th { padding: 0.7rem 1rem; text-align: left; font-size: 0.62rem; letter-spacing: 2.5px; text-transform: uppercase; color: var(--a-or); font-weight: 600; background: var(--a-bk2); border-bottom: 3px solid var(--a-or); }
.btable td { padding: 0.75rem 1rem; font-size: 0.88rem; color: var(--a-wh); border-bottom: 1px solid var(--a-border); }
.btable td.nowrap { white-space: nowrap; }
.brow { cursor: pointer; transition: background 0.1s; }
.brow:hover td { background: rgba(255,85,0,0.06); }
.bname { font-weight: 600; }
.dot-or { width: 8px; height: 8px; background: var(--a-or); display: inline-block; }
.empty-cell { text-align: center; padding: 3rem; color: var(--a-muted); font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; letter-spacing: 3px; }

.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem 1.5rem; margin-bottom: 1.5rem; }
.dl { font-family: 'Oswald', sans-serif; font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-muted); margin-bottom: 0.15rem; }
.dv { font-family: 'Oswald', sans-serif; font-size: 0.9rem; color: var(--a-wh); }
.modal-actions { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-top: 1rem; }
.no-actions { font-family: 'Oswald', sans-serif; font-size: 0.8rem; color: var(--a-muted); }
.tariff-hint { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--a-muted); margin-bottom: 1rem; }

.loading-sm { color: var(--a-muted); padding: 1.5rem; text-align: center; }
.calc-body { display: flex; flex-direction: column; gap: 0; }
.calc-row { display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 0; border-bottom: 1px solid var(--a-border); font-family: 'Oswald', sans-serif; font-size: 0.88rem; color: var(--a-wh); }
.price { font-family: 'Barlow Condensed', sans-serif; font-size: 1.8rem; color: #1DB954; }
.calc-details { margin-top: 0.5rem; }
.stop { color: var(--a-or); }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 0 1rem; }
.create-error { font-family: 'Oswald', sans-serif; font-size: 0.82rem; color: #ff6b6b; background: rgba(196,18,48,0.1); border: 1.5px solid rgba(196,18,48,0.3); padding: 0.6rem 0.8rem; margin-bottom: 0.8rem; }

/* Autocomplete */
.ac-wrap { position: relative; margin-bottom: 1rem; }
.ac-label {
  display: block; font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.65rem; letter-spacing: 2.5px; text-transform: uppercase;
  color: var(--a-muted); margin-bottom: 0.35rem;
}
.ac-req { color: var(--a-or); }
.ac-input {
  width: 100%; background: var(--a-bk2);
  border: 2px solid var(--a-border); color: var(--a-wh);
  font-family: 'Oswald', sans-serif; font-size: 0.9rem;
  padding: 0.55rem 0.85rem; outline: none;
  transition: border-color 0.15s;
}
.ac-input:focus { border-color: var(--a-or); }
.ac-dropdown {
  position: absolute; top: 100%; left: 0; right: 0; z-index: 50;
  background: var(--a-bk3); border: 2px solid var(--a-or);
  border-top: none; max-height: 220px; overflow-y: auto;
}
.ac-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.6rem 0.85rem; cursor: pointer;
  border-bottom: 1px solid var(--a-border);
  transition: background 0.1s;
}
.ac-item:last-child { border-bottom: none; }
.ac-item:hover { background: rgba(255,85,0,0.12); }
.ac-name {
  font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.88rem; color: var(--a-wh);
}
.ac-phone {
  font-family: 'Oswald', sans-serif; font-size: 0.78rem;
  color: var(--a-muted); letter-spacing: 0.5px;
}
</style>
