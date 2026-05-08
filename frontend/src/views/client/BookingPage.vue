<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { getZones, getZoneAvailability } from '@/api/zones'
import { createBooking } from '@/api/bookings'
import { getVenue } from '@/api/venue'
import AppNav from '@/components/client/AppNav.vue'
import AppFooter from '@/components/client/AppFooter.vue'

const venue         = ref<any>(null)
const zones         = ref<any[]>([])
const selectedZone  = ref<any>(null)
const selectedDate  = ref('')
const selectedTime  = ref('')
const duration      = ref(60)
const guests        = ref(1)
const name          = ref('')
const phone         = ref('')
const availability  = ref<any>(null)
const loading       = ref(false)
const success       = ref(false)
const bookingId     = ref('')
const error         = ref('')

const today = new Date().toISOString().slice(0, 10)
const maxDate = new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10)

const FALLBACK_POSITIONS = [
  { top: '5%',  left: '3%',  width: '45%', height: '45%' },
  { top: '5%',  left: '52%', width: '45%', height: '45%' },
  { top: '53%', left: '3%',  width: '45%', height: '42%' },
  { top: '53%', left: '52%', width: '45%', height: '42%' },
]

function zonePos(zone: any, index: number) {
  const n = zone.name.toLowerCase()
  // Keyword matching — не зависит от точного написания и символа №
  if (n.includes('общ')) return { top: '5%',  left: '3%',  width: '56%', height: '55%' }
  if ((n.includes('ps4') || n.includes('игров')) && n.includes('1')) return { top: '5%',  left: '62%', width: '35%', height: '25%' }
  if ((n.includes('ps4') || n.includes('игров')) && n.includes('2')) return { top: '33%', left: '62%', width: '35%', height: '25%' }
  if (n.includes('кино')) return { top: '63%', left: '3%',  width: '56%', height: '32%' }
  return FALLBACK_POSITIONS[index % FALLBACK_POSITIONS.length]
}

function zoneClass(zone: any) {
  if (!zone.is_active) return 'zone-busy'
  if (selectedZone.value?.id === zone.id) return 'zone-selected'
  return 'zone-free'
}

function selectZone(zone: any) {
  if (!zone.is_active) return
  selectedZone.value = zone
}

watch([selectedZone, selectedDate], async () => {
  if (selectedZone.value && selectedDate.value) {
    const res = await getZoneAvailability(selectedZone.value.id, selectedDate.value)
    availability.value = res.data
  }
})

const price = computed(() => {
  if (!selectedZone.value) return null
  // Use default tariff: 240₽/1h, 4₽/min
  const first = 240, perMin = 4
  if (duration.value <= 60) return first
  return first + (duration.value - 60) * perMin
})

function getTimeSlots() {
  const slots = []
  for (let h = 10; h <= 22; h++) {
    for (const m of [0, 30]) {
      slots.push(`${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}`)
    }
  }
  return slots
}

function isSlotTaken(time: string) {
  if (!availability.value?.occupied_slots) return false
  const [h, m] = time.split(':').map(Number)
  const slotMinutes = h * 60 + m
  for (const slot of availability.value.occupied_slots) {
    const start = new Date(slot.start_time)
    const end   = new Date(slot.end_time)
    const startM = start.getHours() * 60 + start.getMinutes()
    const endM   = end.getHours()   * 60 + end.getMinutes()
    if (slotMinutes >= startM && slotMinutes < endM) return true
  }
  return false
}

async function submitBooking() {
  if (!selectedZone.value || !selectedDate.value || !selectedTime.value || !name.value || !phone.value) {
    error.value = 'Заполните все поля'
    return
  }
  error.value = ''
  loading.value = true
  try {
    const start = new Date(`${selectedDate.value}T${selectedTime.value}:00`).toISOString()
    const res = await createBooking({
      name: name.value, phone: phone.value,
      zone_id: selectedZone.value.id,
      start_time: start, duration_min: duration.value, guests_count: guests.value,
    })
    bookingId.value = res.data.id
    success.value   = true
  } catch (e: any) {
    const status = e.response?.status
    if (status === 409) error.value = 'К сожалению, выбранное время уже занято'
    else if (status === 422) error.value = 'Проверьте правильность введённых данных'
    else error.value = 'Ошибка. Попробуйте позже.'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  const [zonesRes, venueRes] = await Promise.all([getZones(), getVenue().catch(() => null)])
  zones.value        = zonesRes.data.filter((z: any) => z.is_active)
  if (venueRes) venue.value = venueRes.data
  selectedDate.value = today
})
</script>

<template>
  <div>
    <AppNav />
    <div style="padding-top:60px">
      <div class="booking-hero">
        <div class="caption">АНТИКАФЕ КОМИКС</div>
        <h1 class="booking-title">ЗАБРОНИРОВАТЬ<br><em>МЕСТО</em></h1>
      </div>

      <div class="booking-layout">
        <!-- Floor plan -->
        <div class="floor-section">
          <div class="section-label">ПЛАН ЗАЛА — ВЫБЕРИТЕ ЗОНУ</div>
          <div class="floor-plan">
            <div
              v-for="(z, idx) in zones" :key="z.id"
              class="zone-block"
              :class="zoneClass(z)"
              :style="zonePos(z, idx)"
              @click="selectZone(z)"
            >
              <div class="zone-block-name">{{ z.name }}</div>
              <div class="zone-block-cap">{{ z.capacity }} мест</div>
            </div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="ldot free" />Свободно</span>
            <span class="legend-item"><span class="ldot selected" />Выбрано</span>
            <span class="legend-item"><span class="ldot busy" />Недоступно</span>
          </div>
        </div>

        <!-- Booking form -->
        <div class="form-section">
          <div v-if="!success" class="booking-form">
            <div class="form-title">ВАША БРОНЬ</div>

            <!-- Zone -->
            <div class="form-group">
              <label class="form-label">ЗОНА</label>
              <div class="zone-name-display">{{ selectedZone?.name ?? 'Выберите зону на плане' }}</div>
            </div>

            <!-- Date -->
            <div class="form-group">
              <label class="form-label">ДАТА</label>
              <input v-model="selectedDate" type="date" class="form-input" :min="today" :max="maxDate" />
            </div>

            <!-- Time slots -->
            <div v-if="selectedDate" class="form-group">
              <label class="form-label">ВРЕМЯ НАЧАЛА</label>
              <div class="time-grid">
                <button
                  v-for="t in getTimeSlots()" :key="t"
                  class="time-slot"
                  :class="{ taken: isSlotTaken(t), selected: selectedTime === t }"
                  :disabled="isSlotTaken(t)"
                  @click="selectedTime = t"
                >{{ t }}</button>
              </div>
            </div>

            <!-- Duration -->
            <div class="form-group">
              <label class="form-label">ДЛИТЕЛЬНОСТЬ</label>
              <div class="dur-btns">
                <button v-for="d in [60,90,120,180]" :key="d" class="dur-btn" :class="{active: duration===d}" @click="duration=d">
                  {{ d < 60 ? d+'мин' : (d/60 === 1 ? '1ч' : d/60 < 2 ? '1.5ч' : d/60+'ч') }}
                </button>
              </div>
            </div>

            <!-- Guests -->
            <div class="form-group">
              <label class="form-label">ГОСТИ</label>
              <div class="guests-ctrl">
                <button class="guests-btn" @click="guests = Math.max(1,guests-1)">−</button>
                <span class="guests-count">{{ guests }}</span>
                <button class="guests-btn" @click="guests = Math.min(selectedZone?.capacity ?? 20, guests+1)">+</button>
              </div>
            </div>

            <!-- Name & phone -->
            <div class="form-group">
              <label class="form-label">ИМЯ *</label>
              <input v-model="name" class="form-input" placeholder="Ваше имя" />
            </div>
            <div class="form-group">
              <label class="form-label">ТЕЛЕФОН *</label>
              <input v-model="phone" class="form-input" placeholder="+79001234567" />
            </div>

            <!-- Price preview -->
            <div v-if="price" class="price-preview">
              <span class="price-label">ПРИМЕРНАЯ СТОИМОСТЬ</span>
              <span class="price-value">~{{ price }} ₽</span>
            </div>

            <div v-if="error" class="form-error">{{ error }}</div>

            <button
              class="submit-btn"
              :disabled="loading || !selectedZone || !selectedDate || !selectedTime || !name || !phone"
              @click="submitBooking"
            >{{ loading ? 'ОТПРАВЛЯЕМ...' : 'ЗАБРОНИРОВАТЬ' }}</button>
          </div>

          <!-- Success -->
          <div v-else class="success-card">
            <div class="success-icon">✓</div>
            <div class="success-title">БРОНЬ ПРИНЯТА!</div>
            <div class="success-info">
              <div>{{ selectedZone?.name }}</div>
              <div>{{ selectedDate }} · {{ selectedTime }}</div>
              <div>{{ duration/60 < 1 ? duration+'мин' : duration/60+'ч' }} · {{ guests }} чел.</div>
            </div>
            <div class="success-sub">Мы свяжемся с вами для подтверждения</div>
            <button class="submit-btn" @click="success=false; name=''; phone=''">НОВАЯ БРОНЬ</button>
          </div>
        </div>
      </div>
    </div>
    <AppFooter :venue="venue" />
  </div>
</template>

<style scoped>
.booking-hero { background: var(--bk2); border-bottom: 4px solid var(--or); padding: 4rem 3rem 3rem; position: relative; overflow: hidden; }
.booking-title { font-family: 'Bebas Neue', sans-serif; font-size: clamp(3.5rem,8vw,7rem); line-height: 0.85; color: var(--wh); text-shadow: 5px 5px 0 var(--or); margin-top: 1rem; }
.booking-title em { font-style: normal; color: var(--or); }

.booking-layout { max-width: 1280px; margin: 0 auto; padding: 3rem 2rem; display: grid; grid-template-columns: 1fr 380px; gap: 2rem; }

.section-label { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 0.82rem; letter-spacing: 3px; color: var(--or); margin-bottom: 1rem; }
.floor-plan { position: relative; background: var(--bk2); border: 4px solid rgba(250,247,242,0.1); height: 400px; margin-bottom: 1rem; }
.zone-block { position: absolute; border: 3px solid; display: flex; flex-direction: column; align-items: center; justify-content: center; cursor: pointer; transition: all 0.15s; padding: 0.5rem; }
.zone-block.zone-free { border-color: #1DB954; background: rgba(29,185,84,0.08); }
.zone-block.zone-free:hover { background: rgba(29,185,84,0.18); }
.zone-block.zone-selected { border-color: var(--ye); background: rgba(255,208,0,0.15); box-shadow: 0 0 0 3px rgba(255,208,0,0.3); }
.zone-block.zone-busy { border-color: var(--rd); background: rgba(196,18,48,0.08); cursor: not-allowed; }
.zone-block-name { font-family: 'Bebas Neue', sans-serif; font-size: 0.9rem; letter-spacing: 2px; color: var(--wh); text-align: center; }
.zone-block-cap { font-family: 'Oswald', sans-serif; font-size: 0.65rem; color: rgba(250,247,242,0.5); margin-top: 0.2rem; }
.legend { display: flex; gap: 1rem; flex-wrap: wrap; }
.legend-item { display: flex; align-items: center; gap: 0.4rem; font-family: 'Oswald', sans-serif; font-size: 0.75rem; color: rgba(250,247,242,0.6); }
.ldot { width: 12px; height: 12px; border: 2px solid; }
.ldot.free     { border-color: #1DB954; background: rgba(29,185,84,0.2); }
.ldot.selected { border-color: var(--ye); background: rgba(255,208,0,0.2); }
.ldot.busy     { border-color: var(--rd); background: rgba(196,18,48,0.2); }

.form-section { position: sticky; top: 76px; align-self: start; }
.booking-form { background: var(--bk2); border: 3px solid rgba(250,247,242,0.1); padding: 1.8rem; }
.form-title { font-family: 'Bebas Neue', sans-serif; font-size: 1.8rem; letter-spacing: 3px; color: var(--wh); margin-bottom: 1.5rem; border-bottom: 3px solid var(--or); padding-bottom: 0.6rem; }
.form-group { margin-bottom: 1.2rem; }
.form-label { display: block; font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 0.65rem; letter-spacing: 2.5px; text-transform: uppercase; color: rgba(250,247,242,0.38); margin-bottom: 0.4rem; }
.form-input { width: 100%; background: rgba(255,255,255,0.04); border: 2px solid rgba(250,247,242,0.12); color: var(--wh); font-family: 'Oswald', sans-serif; font-size: 0.9rem; padding: 0.55rem 0.85rem; outline: none; transition: border-color 0.15s; }
.form-input:focus { border-color: var(--or); }
.zone-name-display { font-family: 'Oswald', sans-serif; font-size: 1rem; color: var(--or); min-height: 1.5rem; }
.time-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 0.3rem; }
.time-slot { font-family: 'Oswald', sans-serif; font-size: 0.78rem; padding: 0.35rem 0; background: transparent; border: 1.5px solid rgba(250,247,242,0.12); color: rgba(250,247,242,0.6); cursor: pointer; transition: all 0.12s; }
.time-slot:hover:not(:disabled) { border-color: var(--or); color: var(--or); }
.time-slot.selected { background: var(--or); border-color: var(--or); color: var(--bk); }
.time-slot.taken { text-decoration: line-through; opacity: 0.3; cursor: not-allowed; }
.dur-btns { display: flex; gap: 0.4rem; }
.dur-btn { flex: 1; font-family: 'Bebas Neue', sans-serif; font-size: 1rem; letter-spacing: 2px; padding: 0.5rem; background: transparent; border: 2px solid rgba(250,247,242,0.15); color: rgba(250,247,242,0.6); cursor: pointer; transition: all 0.12s; }
.dur-btn.active { background: var(--or); border-color: var(--or); color: var(--bk); }
.dur-btn:hover:not(.active) { border-color: var(--or); color: var(--or); }
.guests-ctrl { display: flex; align-items: center; gap: 0.8rem; }
.guests-btn { width: 32px; height: 32px; background: transparent; border: 2px solid rgba(250,247,242,0.2); color: var(--wh); font-size: 1.2rem; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.12s; }
.guests-btn:hover { border-color: var(--or); color: var(--or); }
.guests-count { font-family: 'Barlow Condensed', sans-serif; font-size: 2rem; color: var(--or); min-width: 2rem; text-align: center; }
.price-preview { display: flex; justify-content: space-between; align-items: center; background: rgba(255,85,0,0.08); border: 2px solid rgba(255,85,0,0.3); padding: 0.8rem 1rem; margin-bottom: 1rem; }
.price-label { font-family: 'Oswald', sans-serif; font-size: 0.7rem; letter-spacing: 2px; text-transform: uppercase; color: rgba(250,247,242,0.5); }
.price-value { font-family: 'Barlow Condensed', sans-serif; font-size: 1.8rem; color: var(--or); }
.form-error { font-family: 'Oswald', sans-serif; font-size: 0.82rem; color: #ff6b6b; margin-bottom: 0.8rem; }
.submit-btn { width: 100%; font-family: 'Bebas Neue', sans-serif; font-size: 1.2rem; letter-spacing: 3px; padding: 1rem; background: var(--or); color: var(--bk); border: 3.5px solid var(--bk); box-shadow: 5px 5px 0 var(--bk); cursor: pointer; transition: all 0.15s; }
.submit-btn:hover:not(:disabled) { transform: translate(-2px,-2px); box-shadow: 7px 7px 0 var(--bk); background: var(--ye); }
.submit-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.success-card { background: var(--bk2); border: 3px solid #1DB954; padding: 2rem; text-align: center; }
.success-icon { font-size: 4rem; color: #1DB954; margin-bottom: 0.5rem; }
.success-title { font-family: 'Bebas Neue', sans-serif; font-size: 2.5rem; letter-spacing: 4px; color: var(--wh); margin-bottom: 1rem; }
.success-info { font-family: 'Oswald', sans-serif; font-size: 0.9rem; color: rgba(250,247,242,0.7); line-height: 1.8; margin-bottom: 0.5rem; }
.success-sub { font-family: 'Oswald', sans-serif; font-size: 0.8rem; color: rgba(250,247,242,0.4); margin-bottom: 1.5rem; }

@media (max-width: 900px) {
  .booking-layout { grid-template-columns: 1fr; }
  .form-section { position: static; }
}
</style>
