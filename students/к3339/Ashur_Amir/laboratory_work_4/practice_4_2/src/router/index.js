import { createRouter, createWebHistory } from 'vue-router'
import Hello from '@/components/Hello.vue'
import Warriors from '@/views/Warriors.vue'

const routes = [
  { path: '/', redirect: '/warriors' },
  { path: '/hi', component: Hello },
  { path: '/warriors', component: Warriors },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
