<template>
  <v-row justify="center" class="mt-8">
    <v-col cols="12" sm="8" md="4">
      <v-card elevation="3">
        <v-card-title class="text-h5 pa-4">Вход в систему</v-card-title>
        <v-card-subtitle class="px-4 pb-2">
          АИС сотрудника биржи труда (Djoser Token Auth)
        </v-card-subtitle>
        <v-card-text>
          <v-alert v-if="error" type="error" variant="tonal" class="mb-4">
            {{ error }}
          </v-alert>
          <v-form @submit.prevent="login">
            <v-text-field
              v-model="username"
              label="Имя пользователя"
              prepend-inner-icon="mdi-account"
              variant="outlined"
              density="comfortable"
              required
            />
            <v-text-field
              v-model="password"
              label="Пароль"
              type="password"
              prepend-inner-icon="mdi-lock"
              variant="outlined"
              density="comfortable"
              required
            />
            <v-btn type="submit" color="primary" block size="large" :loading="loading" class="mt-2">
              Войти
            </v-btn>
          </v-form>
          <div class="text-caption text-medium-emphasis mt-3">
            Демо-аккаунт (после <code>seed_data</code>): <strong>staff_demo</strong> / <strong>StaffPassword123!</strong>
          </div>
        </v-card-text>
        <v-card-actions class="justify-center pb-4">
          <v-btn to="/register" variant="text" color="primary">
            Нет аккаунта? Зарегистрироваться
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { extractErrorMessage } from '@/api/client'

const emit = defineEmits(['auth-changed'])
const router = useRouter()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function login() {
  error.value = ''
  loading.value = true
  try {
    const { data } = await api.post('/auth/token/login/', {
      username: username.value,
      password: password.value,
    })
    localStorage.setItem('auth_token', data.auth_token)
    localStorage.setItem('auth_username', username.value)
    emit('auth-changed')
    router.push('/vacancies')
  } catch (err) {
    error.value = extractErrorMessage(err, 'Ошибка авторизации. Проверьте логин и пароль.')
  } finally {
    loading.value = false
  }
}
</script>
