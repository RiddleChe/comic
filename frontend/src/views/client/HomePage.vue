<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getVenue } from '@/api/venue'
import AppNav from '@/components/client/AppNav.vue'
import AppFooter from '@/components/client/AppFooter.vue'

const router = useRouter()
const venue  = ref<any>(null)

onMounted(async () => {
  try { venue.value = (await getVenue()).data } catch {}
})

const stats = [
  { n: '200+', l: 'Видеоигр' }, { n: '100', l: 'Настолок' },
  { n: '5', l: 'Консолей' },    { n: '4', l: 'Питомца' },
  { n: '∞', l: 'Кофе и чай' }, { n: '24/7', l: 'Работаем' },
]

const panels = [
  { cls: 'c3 dark', num: '01', icon: 'gamepad', title: 'Видеоигры и консоли', desc: 'PlayStation 4, игры всех жанров для одиночного и совместного прохождения' },
  { cls: 'c4',      num: '02', icon: 'dice',    title: 'Настольные игры', desc: 'Более 100 настольных игр: от классики до современных новинок' },
  { cls: 'c5 orange', num: '03', icon: 'paw',   title: 'Питомцы антикафе', desc: 'Познакомьтесь с нашими пушистыми обитателями — кошками и кроликами' },
  { cls: 'c5 dark', num: '04', icon: 'film',    title: 'Кинозал', desc: 'Уютный кинозал с проектором. Идеально для компании или свидания' },
  { cls: 'c7',      num: '05', icon: 'calendar',title: 'Мероприятия', desc: 'Регулярные события: Мафия, DnD, Киноклуб, Квизы и многое другое' },
  { cls: 'c5 yellow', num: '06', icon: 'coffee', title: 'Бесплатный чай и кофе', desc: 'Неограниченные напитки включены в стоимость пребывания' },
]

function getTariffs(ti: any) {
  if (!ti) return []
  const result = []
  if (ti.standard) result.push({ label: 'Стандарт', ...ti.standard, featured: true })
  if (ti.group)    result.push({ label: 'Групповой', ...ti.group })
  return result
}
</script>

<template>
  <div>
    <AppNav />

    <!-- Hero -->
    <section id="home" style="padding-top:60px">
      <div class="hero">
        <div class="hero-speedlines" />
        <div class="hero-halftone" />
        <div class="hero-vignette" />
        <div class="sfx-bg sfx-pow">POW!</div>
        <div class="sfx-bg sfx-bam">BAM!</div>
        <div class="burst-badge">
          <svg viewBox="0 0 110 110" fill="none">
            <polygon points="55,2 65,35 98,35 72,56 82,88 55,68 28,88 38,56 12,35 45,35" fill="#FFD000" stroke="#09090F" stroke-width="3"/>
          </svg>
          <div style="position:relative;z-index:1;text-align:center;font-family:'Bebas Neue',sans-serif;font-size:0.7rem;letter-spacing:2px;color:#09090F;line-height:1.2">24/7<br>ОТКРЫТО</div>
        </div>
        <div class="hero-content">
          <div class="hero-caption-row">
            <span class="caption">АНТИКАФЕ</span>
            <span class="caption dark">РОСТОВ-НА-ДОНУ</span>
          </div>
          <h1 class="hero-title">
            МЕСТО ГДЕ <em>ИСТОРИИ</em> ОЖИВАЮТ
          </h1>
          <p class="hero-sub">
            {{ venue?.description || 'Оплата только за время. Настольные игры, PS4, кинозал и регулярные мероприятия.' }}
          </p>
          <div class="hero-btns">
            <div class="btn-starburst" @click="router.push('/booking')"><span class="btn-inner">ЗАБРОНИРОВАТЬ</span></div>
            <a class="btn-ghost2" href="#pricing">УЗНАТЬ ЦЕНЫ</a>
          </div>
        </div>
      </div>
    </section>

    <!-- Stats strip -->
    <div class="jagged-div"><svg viewBox="0 0 1200 30" preserveAspectRatio="none"><polygon points="0,30 0,0 1200,0 1200,30 600,10" fill="#09090F"/></svg></div>
    <div class="stats-strip">
      <div v-for="s in stats" :key="s.l" class="stat">
        <div class="stat-n">{{ s.n }}</div>
        <div class="stat-l">{{ s.l }}</div>
      </div>
    </div>
    <div class="jagged-div"><svg viewBox="0 0 1200 30" preserveAspectRatio="none"><polygon points="0,0 0,30 1200,30 1200,0 600,20" fill="#09090F"/></svg></div>

    <!-- Comic panels -->
    <div class="panels-wrap bg-halftone" style="position:relative">
      <div class="sec-head">
        <div class="caption">ЧТО У НАС ЕСТЬ</div>
        <div class="sec-title" style="font-family:'Bebas Neue',sans-serif;font-size:clamp(2.8rem,5.5vw,5rem);color:var(--ink);text-shadow:5px 5px 0 var(--or)">ЗОНЫ И УСЛУГИ</div>
      </div>
      <div class="panel-grid">
        <div v-for="p in panels" :key="p.num" :class="['panel', p.cls]">
          <div class="pc">{{ p.title.toUpperCase().slice(0,10) }}</div>
          <div class="pn">{{ p.num }}</div>
          <div class="panel-icon">
            <svg width="52" height="52" viewBox="0 0 52 52" fill="none" stroke="currentColor" stroke-width="2">
              <template v-if="p.icon==='gamepad'"><rect x="6" y="16" width="40" height="24" rx="12"/><line x1="16" y1="28" x2="20" y2="28"/><line x1="18" y1="26" x2="18" y2="30"/><circle cx="34" cy="28" r="2" fill="currentColor"/><circle cx="38" cy="24" r="2" fill="currentColor"/></template>
              <template v-else-if="p.icon==='dice'"><rect x="8" y="8" width="36" height="36" rx="4"/><circle cx="18" cy="18" r="2.5" fill="currentColor"/><circle cx="34" cy="18" r="2.5" fill="currentColor"/><circle cx="26" cy="26" r="2.5" fill="currentColor"/><circle cx="18" cy="34" r="2.5" fill="currentColor"/><circle cx="34" cy="34" r="2.5" fill="currentColor"/></template>
              <template v-else-if="p.icon==='paw'"><circle cx="26" cy="30" r="10"/><circle cx="14" cy="20" r="5"/><circle cx="38" cy="20" r="5"/><circle cx="20" cy="13" r="4"/><circle cx="32" cy="13" r="4"/></template>
              <template v-else-if="p.icon==='film'"><rect x="4" y="10" width="44" height="32"/><line x1="4" y1="20" x2="48" y2="20"/><line x1="4" y1="32" x2="48" y2="32"/><line x1="14" y1="10" x2="14" y2="42"/><line x1="38" y1="10" x2="38" y2="42"/></template>
              <template v-else-if="p.icon==='calendar'"><rect x="4" y="8" width="44" height="38"/><line x1="4" y1="20" x2="48" y2="20"/><line x1="16" y1="4" x2="16" y2="14"/><line x1="36" y1="4" x2="36" y2="14"/></template>
              <template v-else-if="p.icon==='coffee'"><path d="M8 16 L44 16 L40 46 L12 46 Z"/><path d="M38 22 Q52 22 52 32 Q52 42 38 42"/></template>
            </svg>
          </div>
          <div class="panel-t">{{ p.title }}</div>
          <div class="panel-d">{{ p.desc }}</div>
        </div>
      </div>
    </div>

    <!-- Pricing -->
    <section id="pricing" class="pricing-section bg-diagonal" style="position:relative">
      <div class="pricing-inner" style="position:relative;z-index:1">
        <div class="sec-head">
          <div class="caption">ОПЛАТА ЗА ВРЕМЯ</div>
          <div class="pricing-title">ЦЕНЫ</div>
        </div>
        <div class="price-cards">
          <div
            v-for="t in getTariffs(venue?.tariff_info)"
            :key="t.label"
            class="price-card"
            :class="{ featured: t.featured }"
          >
            <!-- <div v-if="t.featured" class="featured-burst">⭐ ПОПУЛЯРНЫЙ</div> -->
            <div class="pcard-name">{{ t.label.toUpperCase() }}</div>
            <div class="pcard-price">{{ t.first_hour }} <span class="pcard-unit">₽/1ч</span></div>
            <div class="pcard-minute">затем {{ t.per_minute }} ₽/мин</div>
            <ul class="pcard-includes">
              <li>Бесплатный чай и кофе</li>
              <li>Настольные игры</li>
              <li>Доступ к кинозалу</li>
            </ul>
          </div>
          <div v-if="!venue?.tariff_info" class="price-card">
            <div class="pcard-name">СТАНДАРТ</div>
            <div class="pcard-price">240 <span class="pcard-unit">₽/1ч</span></div>
            <div class="pcard-minute">затем 4 ₽/мин</div>
          </div>
        </div>
        <div class="rules-grid">
          <div class="rules-col">
            <div class="rules-title">Разрешено</div>
            <ul><li>Приносить еду</li><li>Шумно веселиться</li><li>Играть сколько угодно</li><li>Приходить большой компанией</li></ul>
          </div>
          <div class="rules-col">
            <div class="rules-title rules-no">Запрещено</div>
            <ul><li>Алкоголь</li><li>Курение внутри</li><li>Агрессивное поведение</li></ul>
          </div>
        </div>
      </div>
    </section>

    <AppFooter :venue="venue" />
  </div>
</template>

<style scoped>
/* Hero */
.hero {
  position: relative; min-height: calc(100vh - 60px);
  background: #000 url('/src/assets/kajnef.jpg') center 30% / cover no-repeat;
  display: flex; flex-direction: column; justify-content: flex-end; overflow: hidden;
}
.hero-speedlines { position: absolute; inset: 0; z-index: 1; background: repeating-conic-gradient(rgba(255,255,255,0.04) 0deg 1.2deg, transparent 1.2deg 5deg); pointer-events: none; }
.hero-halftone { position: absolute; inset: 0; z-index: 2; pointer-events: none; background-image: radial-gradient(circle, rgba(0,0,0,0.2) 1.5px, transparent 1.5px); background-size: 16px 16px; }
.hero-vignette { position: absolute; inset: 0; z-index: 3; background: linear-gradient(to bottom, rgba(9,9,15,0.05) 0%, rgba(9,9,15,0) 30%, rgba(9,9,15,0.8) 65%, rgba(9,9,15,1) 100%); pointer-events: none; }
.sfx-bg { position: absolute; z-index: 2; font-family: 'Bebas Neue', sans-serif; user-select: none; pointer-events: none; color: rgba(255,85,0,0.12); -webkit-text-stroke: 2px rgba(255,85,0,0.08); line-height: 1; }
.sfx-pow { font-size: 18vw; top: -5%; right: -2%; transform: rotate(12deg); }
.sfx-bam { font-size: 11vw; top: 40%; left: -1%; transform: rotate(-8deg); color: rgba(255,208,0,0.1); -webkit-text-stroke: 2px rgba(255,208,0,0.08); }
.burst-badge { display: inline-flex; align-items: center; justify-content: center; width: 110px; height: 110px; position: absolute; top: 10%; right: 5%; z-index: 6; transform: rotate(10deg); animation: badgePulse 3s ease-in-out infinite; }
.hero-content { position: relative; z-index: 5; padding: 3rem 3rem 4.5rem; max-width: 860px; }
.hero-caption-row { display: flex; align-items: center; gap: 0.8rem; margin-bottom: 1.4rem; }
.hero-title { font-family: 'Bebas Neue', sans-serif; font-size: clamp(4rem,9vw,8rem); line-height: 1.0; color: var(--wh); text-shadow: 5px 5px 0 var(--bk); }
.hero-title em { font-style: normal; color: var(--or); -webkit-text-stroke: 2px var(--bk); }
.hero-sub { font-size: 1.05rem; font-weight: 300; color: rgba(250,247,242,0.82); line-height: 1.65; max-width: 520px; margin: 1.5rem 0 2.2rem; }
.hero-btns { display: flex; gap: 1rem; flex-wrap: wrap; }

/* Stats */
.jagged-div { display: block; width: 100%; overflow: hidden; line-height: 0; }
.jagged-div svg { display: block; width: 100%; }
.stats-strip { background: var(--ye); border-top: 4px solid var(--bk); border-bottom: 4px solid var(--bk); display: flex; justify-content: center; flex-wrap: wrap; }
.stat { display: flex; flex-direction: column; align-items: center; padding: 0.6rem 2rem; border-right: 3px solid var(--bk); }
.stat:last-child { border-right: none; }
.stat-n { font-family: 'Bebas Neue', sans-serif; font-size: 2.6rem; color: var(--bk); line-height: 1; }
.stat-l { font-size: 0.6rem; letter-spacing: 2.5px; text-transform: uppercase; color: rgba(9,9,15,0.55); }

/* Panels */
.panels-wrap { background: var(--panel); padding: 5rem 2rem; }
.sec-head { text-align: center; margin-bottom: 3rem; position: relative; z-index: 1; }
.panel-grid { max-width: 1280px; margin: 0 auto; display: grid; grid-template-columns: repeat(12,1fr); grid-auto-rows: minmax(160px,auto); border: 4px solid var(--bk); position: relative; z-index: 1; }
.panel { border: 3px solid var(--bk); padding: 1.4rem 1.4rem 1.6rem; position: relative; overflow: hidden; background: var(--wh); transition: transform 0.15s, box-shadow 0.15s; }
.panel:hover { z-index: 5; transform: scale(1.02); box-shadow: 0 0 0 4px var(--or); }
.panel.dark { background: var(--ink); }
.panel.dark:hover { box-shadow: 0 0 0 4px var(--ye); }
.panel.orange { background: var(--or); }
.panel.yellow { background: var(--ye); }
.c3 { grid-column: span 3; }
.c4 { grid-column: span 4; }
.c5 { grid-column: span 5; }
.c7 { grid-column: span 7; }
.panel-icon { display: block; margin-bottom: 0.7rem; margin-top: 1.2rem; }
.panel-t { font-family: 'Bebas Neue', sans-serif; font-size: 1.3rem; letter-spacing: 2px; color: var(--ink); margin-bottom: 0.4rem; line-height: 1.05; }
.panel.dark .panel-t { color: var(--ye); }
.panel.orange .panel-t, .panel.yellow .panel-t { color: var(--bk); }
.panel-d { font-size: 0.84rem; line-height: 1.55; color: #555; }
.panel.dark .panel-d { color: rgba(250,247,242,0.65); }
.panel.orange .panel-d, .panel.yellow .panel-d { color: rgba(9,9,15,0.7); }
@media (max-width: 900px) {
  .panel-grid { grid-template-columns: repeat(6,1fr); }
  .c3, .c4, .c5, .c7 { grid-column: span 3; }
}
@media (max-width: 640px) {
  .panel-grid { grid-template-columns: 1fr; }
  .c3, .c4, .c5, .c7 { grid-column: span 1; }
}

/* Pricing */
.pricing-section { background: var(--bk2); padding: 5rem 2rem; }
.pricing-title { font-family: 'Bebas Neue', sans-serif; font-size: clamp(3rem,6vw,6rem); color: var(--wh); text-shadow: 5px 5px 0 var(--or); }
.pricing-inner { max-width: 1280px; margin: 0 auto; }
.price-cards { display: flex; gap: 1.5rem; flex-wrap: wrap; justify-content: center; margin-bottom: 3rem; }
.price-card {
  background: var(--bk); border: 3px solid rgba(250,247,242,0.1);
  padding: 2rem; min-width: 260px; flex: 1; max-width: 360px;
  position: relative;
}
.price-card.featured { border: 3px solid var(--ye); }
.featured-burst { font-family: 'Oswald', sans-serif; font-size: 0.65rem; letter-spacing: 2px; text-transform: uppercase; color: var(--bk); background: var(--ye); padding: 0.2rem 0.6rem; margin-bottom: 1rem; display: inline-block; }
.pcard-name { font-family: 'Bebas Neue', sans-serif; font-size: 1.8rem; letter-spacing: 3px; color: var(--or); margin-bottom: 0.5rem; }
.pcard-price { font-family: 'Bebas Neue', sans-serif; font-size: 3.5rem; color: var(--wh); line-height: 1; }
.pcard-unit { font-size: 1.2rem; color: rgba(250,247,242,0.5); }
.pcard-minute { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: rgba(250,247,242,0.5); margin-bottom: 1.5rem; }
.pcard-includes { list-style: none; display: flex; flex-direction: column; gap: 0.4rem; }
.pcard-includes li { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: rgba(250,247,242,0.7); }
.rules-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; max-width: 600px; margin: 0 auto; }
.rules-col { }
.rules-title { font-family: 'Bebas Neue', sans-serif; font-size: 1.3rem; letter-spacing: 2px; color: #1DB954; margin-bottom: 0.8rem; }
.rules-no { color: var(--rd); }
.rules-col ul { list-style: none; display: flex; flex-direction: column; gap: 0.3rem; }
.rules-col li { font-family: 'Oswald', sans-serif; font-size: 0.85rem; color: rgba(250,247,242,0.6); }
</style>
