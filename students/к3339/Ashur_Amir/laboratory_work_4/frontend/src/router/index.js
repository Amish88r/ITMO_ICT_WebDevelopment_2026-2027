import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ProfileView from '@/views/ProfileView.vue'
import ProfessionsView from '@/views/ProfessionsView.vue'
import SeekersView from '@/views/SeekersView.vue'
import EmployersView from '@/views/EmployersView.vue'
import VacanciesView from '@/views/VacanciesView.vue'
import BenefitsView from '@/views/BenefitsView.vue'
import CoursesView from '@/views/CoursesView.vue'
import AnalyticsView from '@/views/AnalyticsView.vue'

const routes = [
  { path: '/', redirect: '/vacancies' },
  { path: '/login', name: 'login', component: LoginView, meta: { guest: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guest: true } },
  { path: '/profile', name: 'profile', component: ProfileView, meta: { requiresAuth: true } },
  { path: '/professions', name: 'professions', component: ProfessionsView, meta: { requiresAuth: true } },
  { path: '/seekers', name: 'seekers', component: SeekersView, meta: { requiresAuth: true } },
  { path: '/employers', name: 'employers', component: EmployersView, meta: { requiresAuth: true } },
  { path: '/vacancies', name: 'vacancies', component: VacanciesView, meta: { requiresAuth: true } },
  { path: '/benefits', name: 'benefits', component: BenefitsView, meta: { requiresAuth: true } },
  { path: '/courses', name: 'courses', component: CoursesView, meta: { requiresAuth: true } },
  { path: '/analytics', name: 'analytics', component: AnalyticsView, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const isAuthenticated = Boolean(localStorage.getItem('auth_token'))
  if (to.meta.requiresAuth && !isAuthenticated) {
    return { name: 'login' }
  }
  if (to.meta.guest && isAuthenticated) {
    return { name: 'vacancies' }
  }
})

export default router
