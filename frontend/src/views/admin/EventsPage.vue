<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  adminGetEvents, adminCreateEvent, adminUpdateEvent, adminPublishEvent, adminDeleteEvent,
  getEventRegistrations, updateAttendance, markRegistrationSeen,
  adminGetCategories, adminCreateCategory, adminDeleteCategory,
} from '@/api/events'
import { useAuthStore } from '@/stores/auth'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import AppModal from '@/components/ui/AppModal.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppToggle from '@/components/ui/AppToggle.vue'

const auth = useAuthStore()

const events     = ref<any[]>([])
const categories = ref<any[]>([])
const filterCat  = ref('')
const filterPub  = ref('all')

const selected   = ref<any>(null)
const eventTab   = ref<'info' | 'participants'>('info')
const registrations = ref<any[]>([])
const editModal  = ref(false)
const catModal   = ref(false)
const newCatName = ref('')
const isEditing  = ref(false)

const form = ref({ title: '', category_id: '', event_date: '', event_time: '', max_participants: '', description: '', is_published: false })

const catOptions = computed(() => [
  { value: '', label: 'Все категории' },
  ...categories.value.map(c => ({ value: c.id, label: c.name })),
])
const pubOptions = [
  { value: 'all', label: 'Все' },
  { value: 'published', label: 'Опубликованные' },
  { value: 'draft', label: 'Черновики' },
]

const filtered = computed(() => events.value.filter(e => {
  if (filterCat.value && e.category_id !== filterCat.value) return false
  if (filterPub.value === 'published' && !e.is_published) return false
  if (filterPub.value === 'draft' && e.is_published) return false
  return true
}))

async function load() {
  const [ev, cat] = await Promise.all([adminGetEvents(), adminGetCategories()])
  events.value     = ev.data
  categories.value = cat.data
}

async function openEvent(e: any) {
  selected.value = e
  eventTab.value = 'info'
  const res = await getEventRegistrations(e.id)
  registrations.value = res.data
}

function openCreate() {
  isEditing.value = false
  form.value = { title: '', category_id: '', event_date: '', event_time: '18:00', max_participants: '', description: '', is_published: false }
  editModal.value = true
}

function openEdit(e: any) {
  isEditing.value = true
  const dt = new Date(e.event_date)
  form.value = {
    title: e.title, category_id: e.category_id ?? '',
    event_date: dt.toISOString().slice(0, 10),
    event_time: dt.toTimeString().slice(0, 5),
    max_participants: e.max_participants ?? '',
    description: e.description ?? '',
    is_published: e.is_published,
  }
  editModal.value = true
}

async function submitForm() {
  const dt = new Date(`${form.value.event_date}T${form.value.event_time}:00`)
  const payload = {
    title: form.value.title,
    category_id: form.value.category_id || null,
    event_date: dt.toISOString(),
    max_participants: form.value.max_participants ? Number(form.value.max_participants) : null,
    description: form.value.description || null,
    is_published: form.value.is_published,
  }
  if (isEditing.value && selected.value) {
    await adminUpdateEvent(selected.value.id, payload)
  } else {
    await adminCreateEvent(payload)
  }
  editModal.value = false
  selected.value  = null
  await load()
}

async function togglePublish(e: any) {
  await adminPublishEvent(e.id)
  await load()
  if (selected.value?.id === e.id) {
    selected.value = events.value.find(x => x.id === e.id)
  }
}

async function deleteEvent(e: any) {
  if (!confirm(`Удалить «${e.title}»?`)) return
  await adminDeleteEvent(e.id)
  selected.value = null
  await load()
}

async function toggleAttendance(reg: any) {
  await updateAttendance(reg.id, !reg.attended)
  await markRegistrationSeen(reg.id)
  reg.attended = !reg.attended
}

async function addCategory() {
  if (!newCatName.value.trim()) return
  await adminCreateCategory(newCatName.value.trim())
  newCatName.value = ''
  const res = await adminGetCategories()
  categories.value = res.data
}

async function deleteCategory(id: string) {
  await adminDeleteCategory(id)
  const res = await adminGetCategories()
  categories.value = res.data
}

function catName(id: string) {
  return categories.value.find(c => c.id === id)?.name ?? '—'
}
function fmtDate(iso: string) {
  return new Date(iso).toLocaleString('ru', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })
}

onMounted(load)
</script>

<template>
  <div>
    <div class="sec-header">
      <div><h1 class="sec-title">МЕРОПРИЯТИЯ</h1></div>
      <div class="head-actions">
        <AppButton v-if="auth.isOwner" variant="ghost" small @click="catModal=true">КАТЕГОРИИ</AppButton>
        <AppButton v-if="auth.isOwner" @click="openCreate">+ СОЗДАТЬ</AppButton>
      </div>
    </div>

    <!-- Filters -->
    <div class="filters">
      <AppSelect label="Категория" v-model="filterCat" :options="catOptions" />
      <AppSelect label="Публикация" v-model="filterPub" :options="pubOptions" />
    </div>

    <!-- Events grid -->
    <div class="events-grid">
      <div v-for="e in filtered" :key="e.id" class="event-card" @click="openEvent(e)">
        <div class="ecard-top">
          <span class="ecat">{{ catName(e.category_id) }}</span>
          <StatusBadge :status="e.is_published ? 'published' : 'draft'" />
        </div>
        <div class="ecard-title">{{ e.title }}</div>
        <div class="ecard-date">{{ fmtDate(e.event_date) }}</div>
        <div class="ecard-prog">
          <span class="ecard-reg">{{ e.registered_count ?? 0 }}</span>
          <span class="ecard-max">{{ e.max_participants ? ` / ${e.max_participants}` : ' без лимита' }}</span>
        </div>
        <div v-if="e.max_participants" class="progress-bg" style="margin-top:0.5rem">
          <div class="progress-fill" :style="{
            width: Math.min(((e.registered_count ?? 0) / e.max_participants)*100, 100)+'%',
            background: '#FF5500'
          }" />
        </div>
        <div v-if="auth.isOwner" class="ecard-actions" @click.stop>
          <AppButton variant="secondary" small @click="openEdit(e)">РЕДАКТ.</AppButton>
          <AppButton variant="ghost" small @click="togglePublish(e)">
            {{ e.is_published ? 'СКРЫТЬ' : 'ОПУБЛИК.' }}
          </AppButton>
        </div>
      </div>
      <div v-if="filtered.length === 0" class="empty-msg">Нет мероприятий</div>
    </div>

    <!-- Event detail modal -->
    <AppModal :open="!!selected" :title="selected?.title ?? ''" :wide="true" @close="selected=null">
      <div v-if="selected">
        <div class="etabs">
          <button class="etab" :class="{active: eventTab==='info'}" @click="eventTab='info'">ИНФОРМАЦИЯ</button>
          <button class="etab" :class="{active: eventTab==='participants'}" @click="eventTab='participants'">
            УЧАСТНИКИ ({{ registrations.length }})
          </button>
        </div>

        <div v-if="eventTab === 'info'" class="info-tab">
          <div class="info-grid">
            <div><div class="dl">Категория</div><div class="dv">{{ catName(selected.category_id) }}</div></div>
            <div><div class="dl">Дата и время</div><div class="dv">{{ fmtDate(selected.event_date) }}</div></div>
            <div><div class="dl">Макс. участников</div><div class="dv">{{ selected.max_participants ?? 'Без лимита' }}</div></div>
            <div><div class="dl">Статус</div><StatusBadge :status="selected.is_published ? 'published' : 'draft'" /></div>
          </div>
          <div v-if="selected.description" class="info-desc">{{ selected.description }}</div>
          <div v-if="auth.isOwner" class="info-actions">
            <AppButton variant="secondary" small @click="openEdit(selected)">РЕДАКТИРОВАТЬ</AppButton>
            <AppButton variant="ghost" small @click="togglePublish(selected)">
              {{ selected.is_published ? 'СКРЫТЬ' : 'ОПУБЛИКОВАТЬ' }}
            </AppButton>
            <AppButton variant="danger" small @click="deleteEvent(selected)">УДАЛИТЬ</AppButton>
          </div>
        </div>

        <div v-else class="participants-tab">
          <div v-if="registrations.length === 0" class="empty-msg">Нет участников</div>
          <div v-for="r in registrations" :key="r.id" class="participant-row">
            <div>
              <div class="p-name">{{ r.visitor?.name ?? '—' }}</div>
              <div class="p-phone">{{ r.visitor?.phone ?? '' }}</div>
            </div>
            <div class="p-right">
              <StatusBadge :status="r.attended ? 'attended' : 'registered'" />
              <button class="attend-toggle" :class="{ attended: r.attended }" @click="toggleAttendance(r)">
                {{ r.attended ? 'БЫЛ' : 'НЕТ' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppModal>

    <!-- Create/edit modal -->
    <AppModal :open="editModal" :title="isEditing ? 'РЕДАКТИРОВАТЬ' : 'СОЗДАТЬ МЕРОПРИЯТИЕ'" @close="editModal=false">
      <AppInput label="Название" v-model="form.title" required />
      <AppSelect label="Категория" v-model="form.category_id" :options="[{value:'',label:'Без категории'},...categories.map(c=>({value:c.id,label:c.name}))]" />
      <div class="two-col">
        <AppInput label="Дата" v-model="form.event_date" type="date" required />
        <AppInput label="Время" v-model="form.event_time" type="time" />
      </div>
      <AppInput label="Макс. участников" v-model="form.max_participants" type="number" placeholder="Без ограничения" />
      <AppInput label="Описание" v-model="form.description" :rows="3" />
      <AppToggle v-model="form.is_published" label="Опубликовано" style="margin-bottom:1rem" />
      <div class="modal-actions" style="justify-content:flex-end">
        <AppButton variant="secondary" @click="editModal=false">ОТМЕНА</AppButton>
        <AppButton :disabled="!form.title || !form.event_date" @click="submitForm">
          {{ isEditing ? 'СОХРАНИТЬ' : 'СОЗДАТЬ' }}
        </AppButton>
      </div>
    </AppModal>

    <!-- Categories modal -->
    <AppModal :open="catModal" title="КАТЕГОРИИ" @close="catModal=false">
      <div class="cat-list">
        <div v-for="c in categories" :key="c.id" class="cat-row">
          <span>{{ c.name }}</span>
          <button class="cat-del" @click="deleteCategory(c.id)">УД.</button>
        </div>
      </div>
      <div class="cat-add">
        <AppInput label="Новая категория" v-model="newCatName" placeholder="Название" />
        <AppButton small @click="addCategory" :disabled="!newCatName.trim()">ДОБАВИТЬ</AppButton>
      </div>
    </AppModal>
  </div>
</template>

<style scoped>
.head-actions { display: flex; gap: 0.5rem; align-items: center; }
.filters { display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
.filters > * { flex: 0 0 200px; }
.events-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px,1fr)); gap: 1rem; }
.event-card {
  background: var(--a-panel); border: 3px solid var(--a-border);
  padding: 1.2rem; cursor: pointer; transition: border-color 0.15s;
}
.event-card:hover { border-color: var(--a-or); }
.ecard-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.6rem; }
.ecat { font-family: 'Oswald', sans-serif; font-size: 0.7rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-or); }
.ecard-title { font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; letter-spacing: 2px; color: var(--a-wh); margin-bottom: 0.3rem; }
.ecard-date { font-family: 'Oswald', sans-serif; font-size: 0.75rem; color: var(--a-muted); margin-bottom: 0.4rem; }
.ecard-prog { font-family: 'Oswald', sans-serif; font-size: 0.8rem; color: var(--a-muted); }
.ecard-reg { font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; color: var(--a-or); }
.ecard-actions { display: flex; gap: 0.4rem; margin-top: 0.8rem; }
.progress-bg { height: 4px; background: var(--a-border); }
.progress-fill { height: 100%; }
.empty-msg { color: var(--a-muted); font-family: 'Oswald', sans-serif; padding: 1rem; }

.etabs { display: flex; border-bottom: 3px solid var(--a-border); margin-bottom: 1.5rem; }
.etab {
  font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 0.88rem; letter-spacing: 2px;
  padding: 0.5rem 1rem; background: none; border: none; cursor: pointer;
  color: var(--a-muted); border-bottom: 3px solid transparent; margin-bottom: -3px;
}
.etab.active { color: var(--a-or); border-bottom-color: var(--a-or); }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem 1.5rem; margin-bottom: 1rem; }
.dl { font-family: 'Oswald', sans-serif; font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-muted); margin-bottom: 0.15rem; }
.dv { font-family: 'Oswald', sans-serif; font-size: 0.9rem; color: var(--a-wh); }
.info-desc { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: var(--a-muted); line-height: 1.6; margin-bottom: 1rem; background: var(--a-bk2); border: 1.5px solid var(--a-border); padding: 0.8rem; }
.info-actions { display: flex; gap: 0.5rem; flex-wrap: wrap; }
.participant-row { display: flex; justify-content: space-between; align-items: center; padding: 0.6rem 0; border-bottom: 1px solid var(--a-border); }
.p-name { font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 0.9rem; color: var(--a-wh); }
.p-phone { font-family: 'Oswald', sans-serif; font-size: 0.72rem; color: var(--a-muted); }
.p-right { display: flex; align-items: center; gap: 0.6rem; }
.attend-toggle {
  width: 28px; height: 28px; border: 2px solid var(--a-border);
  background: transparent; color: var(--a-muted); cursor: pointer;
  font-family: 'Barlow Condensed', sans-serif; font-size: 1rem; transition: all 0.15s;
}
.attend-toggle.attended { background: #1DB954; border-color: #1DB954; color: #fff; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 0 1rem; }
.modal-actions { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-top: 0.5rem; }
.cat-list { margin-bottom: 1rem; }
.cat-row { display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 0; border-bottom: 1px solid var(--a-border); font-family: 'Oswald', sans-serif; font-size: 0.9rem; color: var(--a-wh); }
.cat-del { background: none; border: none; color: var(--a-muted); cursor: pointer; font-size: 1rem; transition: color 0.15s; }
.cat-del:hover { color: var(--a-rd); }
.cat-add { display: flex; gap: 0.5rem; align-items: flex-end; }
.cat-add > :first-child { flex: 1; margin-bottom: 0; }
</style>
