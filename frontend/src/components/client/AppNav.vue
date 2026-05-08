<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router  = useRouter()
const menuOpen = ref(false)
</script>

<template>
  <nav class="navbar">
    <div class="nav-wordmark" @click="router.push('/')">КОМИКС</div>
    <ul class="nav-links">
      <li><a @click="router.push('/')">О НАС</a></li>
      <li><a @click="router.push('/events')">МЕРОПРИЯТИЯ</a></li>
      <li><a class="nav-cta" @click="router.push('/booking')">ЗАБРОНИРОВАТЬ</a></li>
    </ul>
    <button class="burger" :class="{ open: menuOpen }" @click="menuOpen = !menuOpen">
      <span/><span/><span/>
    </button>
  </nav>
  <div class="mobile-nav" :class="{ open: menuOpen }">
    <a @click="router.push('/'); menuOpen=false">О НАС</a>
    <a @click="router.push('/events'); menuOpen=false">МЕРОПРИЯТИЯ</a>
    <a class="cta" @click="router.push('/booking'); menuOpen=false">ЗАБРОНИРОВАТЬ</a>
  </div>
</template>

<style scoped>
.navbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 200;
  background: var(--bk); border-bottom: 4px solid var(--or);
  height: 60px; padding: 0 2rem;
  display: flex; align-items: center; justify-content: space-between;
}
.nav-wordmark {
  font-family: 'Bebas Neue', sans-serif; font-size: 2.1rem;
  letter-spacing: 6px; color: var(--or); cursor: pointer;
  text-shadow: 3px 3px 0 rgba(255,85,0,0.25);
}
.nav-links { display: flex; list-style: none; gap: 0; }
.nav-links a {
  display: block; padding: 0.5rem 1.2rem;
  font-family: 'Oswald', sans-serif; font-weight: 600;
  font-size: 0.8rem; letter-spacing: 2.5px; text-transform: uppercase;
  color: var(--wh); cursor: pointer;
  border: 2px solid transparent; transition: all 0.15s;
}
.nav-links a:hover { color: var(--or); border-color: var(--or); }
.nav-cta { background: var(--or) !important; color: var(--bk) !important; border-color: var(--or) !important; font-weight: 700 !important; box-shadow: 3px 3px 0 rgba(0,0,0,0.5); }
.nav-cta:hover { background: var(--ye) !important; border-color: var(--ye) !important; }

.burger { display: none; flex-direction: column; gap: 5px; cursor: pointer; padding: 8px; background: none; border: none; z-index: 210; }
.burger span { display: block; width: 24px; height: 2.5px; background: var(--wh); transition: all 0.3s; }
.burger.open span:nth-child(1) { transform: translateY(7px) rotate(45deg); }
.burger.open span:nth-child(2) { opacity: 0; }
.burger.open span:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }

.mobile-nav { display: none; position: fixed; top: 60px; left: 0; right: 0; background: var(--bk); border-bottom: 4px solid var(--or); z-index: 199; flex-direction: column; padding: 1rem 0; }
.mobile-nav.open { display: flex; }
.mobile-nav a { display: block; padding: 1rem 2rem; font-family: 'Oswald', sans-serif; font-weight: 600; font-size: 1rem; letter-spacing: 2px; text-transform: uppercase; color: var(--wh); cursor: pointer; border-left: 4px solid transparent; transition: all 0.2s; }
.mobile-nav a:hover { border-left-color: var(--or); color: var(--or); }
.mobile-nav a.cta { background: var(--or); color: var(--bk); margin: 0.5rem 1.5rem; border-left: none; text-align: center; }

@media (max-width: 900px) {
  .nav-links { display: none; }
  .burger { display: flex; }
}
</style>
