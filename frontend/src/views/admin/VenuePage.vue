<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getVenue, updateVenue } from '@/api/venue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppModal from '@/components/ui/AppModal.vue'

const venue        = ref<any>(null)
const editing      = ref(false)
const tariffModal  = ref(false)
const tariffKey    = ref<'standard' | 'group'>('standard')
const tariffForm   = ref({ first_hour: '', per_minute: '', stop_check: '' })

const form = ref({ name: '', description: '', address: '', phone: '', vk_url: '', working_hours: '' })

onMounted(async () => {
  const res = await getVenue()
  venue.value = res.data
})

function startEdit() {
  form.value = {
    name: venue.value.name ?? '',
    description: venue.value.description ?? '',
    address: venue.value.address ?? '',
    phone: venue.value.phone ?? '',
    vk_url: venue.value.vk_url ?? '',
    working_hours: venue.value.working_hours ?? '',
  }
  editing.value = true
}

async function saveVenue() {
  await updateVenue(form.value)
  const res = await getVenue()
  venue.value = res.data
  editing.value = false
}

function openTariffEdit(key: 'standard' | 'group') {
  tariffKey.value = key
  const ti = venue.value?.tariff_info
  const t  = ti?.[key] ?? {}
  tariffForm.value = {
    first_hour: String(t.first_hour ?? ''),
    per_minute: String(t.per_minute ?? ''),
    stop_check: String(ti?.stop_check?.rules?.[0]?.price ?? ''),
  }
  tariffModal.value = true
}

async function saveTariff() {
  const ti = JSON.parse(JSON.stringify(venue.value.tariff_info ?? {}))
  ti[tariffKey.value] = {
    first_hour: Number(tariffForm.value.first_hour),
    per_minute: Number(tariffForm.value.per_minute),
  }
  // Update stop_check price across all rules
  const stopPrice = Number(tariffForm.value.stop_check)
  if (stopPrice && ti.stop_check?.rules) {
    ti.stop_check.rules = ti.stop_check.rules.map((r: any) => ({ ...r, price: stopPrice }))
  }
  await updateVenue({ tariff_info: ti })
  const res = await getVenue()
  venue.value = res.data
  tariffModal.value = false
}

function getTariffs(ti: any) {
  if (!ti) return []
  const arr = []
  if (ti.standard) arr.push({ key: 'standard' as const, label: 'Стандарт', ...ti.standard })
  if (ti.group)    arr.push({ key: 'group'    as const, label: 'Групповой', ...ti.group })
  return arr
}
function getStopCheck(ti: any) {
  return ti?.stop_check?.rules?.[0]?.price
}

const TARIFF_LABELS: Record<string, string> = { standard: 'Стандарт', group: 'Групповой' }
</script>

<template>
  <div>
    <div class="sec-header">
      <div><h1 class="sec-title">ЗАВЕДЕНИЕ</h1></div>
      <AppButton v-if="!editing" variant="secondary" @click="startEdit">РЕДАКТИРОВАТЬ</AppButton>
    </div>

    <div v-if="!venue" class="loading">Загрузка...</div>

    <div v-else class="venue-layout">
      <!-- Info block -->
      <div class="info-card">
        <div class="card-title">ОСНОВНАЯ ИНФОРМАЦИЯ</div>
        <template v-if="!editing">
          <div class="info-row"><span class="il">Название</span><span class="iv">{{ venue.name }}</span></div>
          <div class="info-row"><span class="il">Адрес</span><span class="iv">{{ venue.address ?? '—' }}</span></div>
          <div class="info-row"><span class="il">Телефон</span><span class="iv">{{ venue.phone ?? '—' }}</span></div>
          <div class="info-row"><span class="il">ВКонтакте</span><span class="iv">{{ venue.vk_url ?? '—' }}</span></div>
          <div class="info-row"><span class="il">Режим работы</span><span class="iv">{{ venue.working_hours ?? '—' }}</span></div>
          <div v-if="venue.description" class="info-desc">{{ venue.description }}</div>
        </template>
        <template v-else>
          <AppInput label="Название" v-model="form.name" />
          <AppInput label="Адрес" v-model="form.address" />
          <AppInput label="Телефон" v-model="form.phone" />
          <AppInput label="ВКонтакте" v-model="form.vk_url" />
          <AppInput label="Режим работы" v-model="form.working_hours" />
          <AppInput label="Описание" v-model="form.description" :rows="3" />
          <div class="edit-actions">
            <AppButton variant="secondary" @click="editing=false">ОТМЕНА</AppButton>
            <AppButton @click="saveVenue">СОХРАНИТЬ</AppButton>
          </div>
        </template>
      </div>

      <!-- Tariffs block -->
      <div class="tariff-card">
        <div class="card-title-row">
          <div class="card-title">ТАРИФЫ</div>
        </div>
        <div v-if="!venue.tariff_info" class="no-tariffs">Тарифы не настроены</div>
        <div v-else>
          <div v-for="t in getTariffs(venue.tariff_info)" :key="t.key" class="tariff-row">
            <div class="tariff-head">
              <div class="tariff-name">{{ t.label }}</div>
              <AppButton variant="ghost" small @click="openTariffEdit(t.key)">ИЗМЕНИТЬ</AppButton>
            </div>
            <div class="tariff-cells">
              <div class="tcell"><div class="tcl">Первый час</div><div class="tcv">{{ t.first_hour }} ₽</div></div>
              <div class="tcell"><div class="tcl">За минуту</div><div class="tcv">{{ t.per_minute }} ₽</div></div>
              <div class="tcell"><div class="tcl">Стоп-чек</div><div class="tcv">{{ getStopCheck(venue.tariff_info) ?? '—' }} ₽</div></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tariff edit modal -->
    <AppModal :open="tariffModal" :title="'ТАРИФ: ' + TARIFF_LABELS[tariffKey]" @close="tariffModal=false">
      <AppInput label="Стоимость первого часа (₽)" v-model="tariffForm.first_hour" type="number" required />
      <AppInput label="Стоимость за минуту (₽)" v-model="tariffForm.per_minute" type="number" required />
      <AppInput label="Стоп-чек (₽)" v-model="tariffForm.stop_check" type="number" placeholder="Максимальная сумма" />
      <div class="modal-actions">
        <AppButton variant="secondary" @click="tariffModal=false">ОТМЕНА</AppButton>
        <AppButton
          :disabled="!tariffForm.first_hour || !tariffForm.per_minute"
          @click="saveTariff"
        >СОХРАНИТЬ</AppButton>
      </div>
    </AppModal>
  </div>
</template>

<style scoped>
.loading { color: var(--a-muted); padding: 3rem; text-align: center; }
.venue-layout { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px,1fr)); gap: 1.5rem; }
.info-card, .tariff-card { background: var(--a-panel); border: 3px solid var(--a-border); padding: 1.4rem; }
.card-title-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.2rem; padding-bottom: 0.6rem; border-bottom: 2px solid var(--a-border); }
.card-title { font-family: 'Barlow Condensed', sans-serif; font-size: 1.2rem; letter-spacing: 3px; color: var(--a-wh); margin-bottom: 1.2rem; padding-bottom: 0.6rem; border-bottom: 2px solid var(--a-border); }
.tariff-card .card-title { border-bottom: none; margin-bottom: 0; padding-bottom: 0; }
.info-row { display: flex; gap: 1rem; padding: 0.4rem 0; border-bottom: 1px solid var(--a-border); }
.il { font-family: 'Oswald', sans-serif; font-size: 0.7rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-muted); min-width: 120px; }
.iv { font-family: 'Oswald', sans-serif; font-size: 0.88rem; color: var(--a-wh); }
.info-desc { font-family: 'Oswald', sans-serif; font-size: 0.82rem; color: var(--a-muted); margin-top: 0.8rem; line-height: 1.6; }
.edit-actions { display: flex; gap: 0.5rem; justify-content: flex-end; margin-top: 0.5rem; }
.tariff-row { margin-bottom: 1.2rem; padding-bottom: 1.2rem; border-bottom: 2px solid var(--a-border); }
.tariff-row:last-child { border-bottom: none; margin-bottom: 0; }
.tariff-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.6rem; }
.tariff-name { font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; letter-spacing: 2px; color: var(--a-or); }
.tariff-cells { display: flex; gap: 1rem; }
.tcell { flex: 1; }
.tcl { font-family: 'Oswald', sans-serif; font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-muted); margin-bottom: 0.2rem; }
.tcv { font-family: 'Barlow Condensed', sans-serif; font-size: 1.3rem; color: var(--a-wh); }
.no-tariffs { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--a-muted); }
.modal-actions { display: flex; gap: 0.6rem; justify-content: flex-end; margin-top: 0.5rem; }
</style>
