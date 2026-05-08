<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getZones, adminCreateZone, adminUpdateZone, adminDeleteZone } from '@/api/zones'
import { useAuthStore } from '@/stores/auth'
import AppModal from '@/components/ui/AppModal.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppToggle from '@/components/ui/AppToggle.vue'

const auth  = useAuthStore()
const zones = ref<any[]>([])
const editModal = ref(false)
const isEditing = ref(false)
const editId    = ref('')
const form = ref({ name: '', capacity: '10', description: '', is_active: true })

async function load() {
  const res = await getZones()
  zones.value = res.data
}

function openCreate() {
  isEditing.value = false
  form.value = { name: '', capacity: '10', description: '', is_active: true }
  editModal.value = true
}

function openEdit(z: any) {
  isEditing.value = true
  editId.value    = z.id
  form.value = { name: z.name, capacity: String(z.capacity), description: z.description ?? '', is_active: z.is_active }
  editModal.value = true
}

async function submitForm() {
  const payload = { name: form.value.name, capacity: Number(form.value.capacity), description: form.value.description || null, is_active: form.value.is_active }
  if (isEditing.value) {
    await adminUpdateZone(editId.value, payload)
  } else {
    await adminCreateZone(payload)
  }
  editModal.value = false
  await load()
}

async function toggleActive(z: any) {
  await adminUpdateZone(z.id, { is_active: !z.is_active })
  await load()
}

async function deleteZone(z: any) {
  if (!confirm(`Удалить зону «${z.name}»?`)) return
  await adminDeleteZone(z.id)
  await load()
}

onMounted(load)
</script>

<template>
  <div>
    <div class="sec-header">
      <div><h1 class="sec-title">ЗОНЫ</h1></div>
      <AppButton v-if="auth.isOwner" @click="openCreate">+ СОЗДАТЬ ЗОНУ</AppButton>
    </div>

    <div class="zones-grid">
      <div v-for="z in zones" :key="z.id" class="zone-card" :class="{ inactive: !z.is_active }">
        <div class="zcard-head">
          <div class="zcard-name">{{ z.name }}</div>
          <span class="zcard-badge" :class="z.is_active ? 'active' : 'off'">
            {{ z.is_active ? 'АКТИВНА' : 'ОТКЛЮЧЕНА' }}
          </span>
        </div>
        <div class="zcard-cap">{{ z.capacity }}</div>
        <div class="zcard-cap-label">мест</div>
        <div v-if="z.description" class="zcard-desc">{{ z.description }}</div>
        <div v-if="auth.isOwner" class="zcard-actions">
          <AppButton variant="secondary" small @click="openEdit(z)">ИЗМЕНИТЬ</AppButton>
          <AppButton :variant="z.is_active ? 'danger' : 'success'" small @click="toggleActive(z)">
            {{ z.is_active ? 'ОТКЛ.' : 'ВКЛ.' }}
          </AppButton>
          <AppButton variant="danger" small @click="deleteZone(z)">✕</AppButton>
        </div>
      </div>
    </div>

    <AppModal :open="editModal" :title="isEditing ? 'РЕДАКТИРОВАТЬ ЗОНУ' : 'СОЗДАТЬ ЗОНУ'" @close="editModal=false">
      <AppInput label="Название" v-model="form.name" required />
      <AppInput label="Вместимость" v-model="form.capacity" type="number" required />
      <AppInput label="Описание" v-model="form.description" :rows="2" />
      <AppToggle v-model="form.is_active" label="Активна" style="margin-bottom:1rem" />
      <div class="modal-actions">
        <AppButton variant="secondary" @click="editModal=false">ОТМЕНА</AppButton>
        <AppButton :disabled="!form.name || !form.capacity" @click="submitForm">
          {{ isEditing ? 'СОХРАНИТЬ' : 'СОЗДАТЬ' }}
        </AppButton>
      </div>
    </AppModal>
  </div>
</template>

<style scoped>
.zones-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px,1fr)); gap: 1rem; }
.zone-card { background: var(--a-panel); border: 3px solid var(--a-border); padding: 1.4rem; transition: border-color 0.15s; }
.zone-card:hover { border-color: var(--a-or); }
.zone-card.inactive { opacity: 0.55; }
.zcard-head { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.8rem; }
.zcard-name { font-family: 'Barlow Condensed', sans-serif; font-size: 1.2rem; letter-spacing: 2px; color: var(--a-wh); }
.zcard-badge { font-family: 'Barlow Condensed', sans-serif; font-size: 0.62rem; letter-spacing: 2px; padding: 0.15rem 0.55rem; border: 2px solid var(--a-bk); }
.zcard-badge.active { background: #1DB954; color: #fff; }
.zcard-badge.off { background: var(--a-border); color: var(--a-muted); }
.zcard-cap { font-family: 'Barlow Condensed', sans-serif; font-size: 3rem; color: var(--a-or); line-height: 1; }
.zcard-cap-label { font-family: 'Oswald', sans-serif; font-size: 0.6rem; letter-spacing: 2px; text-transform: uppercase; color: var(--a-muted); margin-bottom: 0.5rem; }
.zcard-desc { font-family: 'Oswald', sans-serif; font-size: 0.82rem; color: var(--a-muted); margin-bottom: 0.8rem; line-height: 1.5; }
.zcard-actions { display: flex; gap: 0.4rem; flex-wrap: wrap; }
.modal-actions { display: flex; gap: 0.6rem; justify-content: flex-end; margin-top: 0.5rem; }
</style>
