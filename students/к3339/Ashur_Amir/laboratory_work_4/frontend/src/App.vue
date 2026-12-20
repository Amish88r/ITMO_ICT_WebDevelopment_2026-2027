<template>
  <v-app>
    <v-app-bar color="primary" density="comfortable" elevation="2">
      <v-app-bar-nav-icon v-if="isAuthenticated" @click="drawer = !drawer" />
      <v-toolbar-title class="font-weight-medium">
        Биржа труда — АИС сотрудника
      </v-toolbar-title>
      <v-spacer />
      <template v-if="isAuthenticated">
        <v-btn to="/profile" prepend-icon="mdi-account-circle" variant="text">
          {{ username || 'Профиль' }}
        </v-btn>
        <v-btn prepend-icon="mdi-logout" variant="text" @click="logout">
          Выход
        </v-btn>
      </template>
      <template v-else>
        <v-btn to="/login" variant="text">Вход</v-btn>
        <v-btn to="/register" variant="text">Регистрация</v-btn>
      </template>
    </v-app-bar>

    <v-navigation-drawer v-if="isAuthenticated" v-model="drawer" app width="270">
      <v-list nav density="comfortable" color="primary">
        <v-list-subheader>РЕЕСТРЫ И ОПЕРАЦИИ</v-list-subheader>
        <v-list-item to="/vacancies" prepend-icon="mdi-briefcase-search" title="Вакансии" />
        <v-list-item to="/seekers" prepend-icon="mdi-account-group" title="Соискатели и резюме" />
        <v-list-item to="/employers" prepend-icon="mdi-domain" title="Работодатели" />
        <v-list-item to="/professions" prepend-icon="mdi-hammer-wrench" title="Справочник профессий" />
        <v-list-item to="/benefits" prepend-icon="mdi-cash-multiple" title="Пособия по безработице" />
        <v-list-item to="/courses" prepend-icon="mdi-school" title="Курсы и обучение" />
        <v-divider class="my-2" />
        <v-list-subheader>ОТЧЁТНОСТЬ</v-list-subheader>
        <v-list-item to="/analytics" prepend-icon="mdi-chart-bar" title="Аналитика и отчёт" />
      </v-list>
    </v-navigation-drawer>

    <v-main class="bg-grey-lighten-4">
      <v-container fluid class="pa-4">
        <router-view @auth-changed="syncAuth" />
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api/client'

const router = useRouter()
const drawer = ref(true)
const isAuthenticated = ref(Boolean(localStorage.getItem('auth_token')))
const username = ref(localStorage.getItem('auth_username') || '')

async function syncAuth() {
  isAuthenticated.value = Boolean(localStorage.getItem('auth_token'))
  username.value = localStorage.getItem('auth_username') || ''
  if (isAuthenticated.value && !username.value) {
    try {
      const { data } = await api.get('/auth/users/me/')
      username.value = data.username || ''
      localStorage.setItem('auth_username', username.value)
    } catch {
      // handled by 401 interceptor if token expired
    }
  }
}

async function logout() {
  try {
    await api.post('/auth/token/logout/')
  } catch {
    // Ignore errors if token is already invalidated
  } finally {
    localStorage.removeItem('auth_token')
    localStorage.removeItem('auth_username')
    await syncAuth()
    router.push('/login')
  }
}

onMounted(syncAuth)
</script>
