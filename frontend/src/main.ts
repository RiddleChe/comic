import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './assets/styles/variables.css'
import './assets/styles/global.css'
import './assets/styles/komiks.css'

createApp(App).use(createPinia()).use(router).mount('#app')
