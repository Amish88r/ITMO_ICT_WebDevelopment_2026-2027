<template>
  <v-row justify="center" class="mt-8">
    <v-col cols="12" sm="8" md="4">
      <v-card elevation="3">
        <v-card-title class="text-h5 pa-4">Регистрация сотрудника</v-card-title>
        <v-card-text>
          <v-alert v-if="error" type="error" variant="tonal" class="mb-4">
            {{ error }}
          </v-alert>
          <v-alert v-if="success" type="success" variant="tonal" class="mb-4">
            {{ success }}
          </v-alert>
          <v-form @submit.prevent="register">
            <v-text-field
              v-model="form.username"
              label="Имя пользователя"
              prepend-inner-icon="mdi-account"
              variant="outlined"
              density="comfortable"
              required
            />
            <v-text-field
              v-model="form.email"
              label="Email"
              type="email"
              prepend-inner-icon="mdi-email"
              variant="outlined"
              density="comfortable"
            />
            <v-text-field
              v-model="form.password"
              label="Пароль (минимум 8 символов)"
              type="password"
              prepend-inner-icon="mdi-lock"
              variant="outlined"
              density="comfortable"
              required
            />
            <v-btn type="submit" color="primary" block size="large" :loading="loading" class="mt-2">
              Зарегистрироваться
            </v-btn>
          </v-form>
        </v-card-text>
        <v-card-actions class="justify-center pb-4">
          <v-btn to="/login" variant="text" color="primary">
            Уже есть аккаунт? Войти
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { extractErrorMessage } from '@/api/client'

const router = useRouter()
const form = reactive({ username: '', email: '', password: '' })
const loading = ref(false)
const error = ref('')
const success = ref('')

async function register() {
  error.value = ''
  success.value = ''
  loading.value = true
  try {
    await api.post('/auth/users/', form)
    success.value = 'Аккаунт создан! Перенаправление на страницу входа...'
    setTimeout(() => router.push('/login'), 1000)
  } catch (err) {
    error.value = extractErrorMessage(err, 'Ошибка регистрации.')
  } finally {
    loading.value = false
  }
}
</script>
