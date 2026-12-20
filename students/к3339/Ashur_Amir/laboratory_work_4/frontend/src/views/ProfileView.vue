<template>
  <v-row>
    <v-col cols="12" md="6">
      <v-card>
        <v-card-title>Учётные данные сотрудника</v-card-title>
        <v-card-text>
          <v-alert
            v-if="profileMsg"
            :type="profileError ? 'error' : 'success'"
            variant="tonal"
            class="mb-3"
          >
            {{ profileMsg }}
          </v-alert>
          <v-form @submit.prevent="updateProfile">
            <v-text-field
              v-model="user.id"
              label="ID пользователя"
              variant="outlined"
              density="comfortable"
              disabled
            />
            <v-text-field
              v-model="user.username"
              label="Имя пользователя (логин)"
              variant="outlined"
              density="comfortable"
            />
            <v-text-field
              v-model="user.email"
              label="Email"
              type="email"
              variant="outlined"
              density="comfortable"
            />
            <v-btn type="submit" color="primary" :loading="savingProfile">
              Сохранить изменения
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" md="6">
      <v-card>
        <v-card-title>Смена пароля</v-card-title>
        <v-card-text>
          <v-alert
            v-if="pwdMsg"
            :type="pwdError ? 'error' : 'success'"
            variant="tonal"
            class="mb-3"
          >
            {{ pwdMsg }}
          </v-alert>
          <v-form @submit.prevent="changePassword">
            <v-text-field
              v-model="pwd.current_password"
              label="Текущий пароль"
              type="password"
              variant="outlined"
              density="comfortable"
              required
            />
            <v-text-field
              v-model="pwd.new_password"
              label="Новый пароль"
              type="password"
              variant="outlined"
              density="comfortable"
              required
            />
            <v-btn type="submit" color="secondary" :loading="savingPwd">
              Обновить пароль
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import api, { extractErrorMessage } from '@/api/client'

const emit = defineEmits(['auth-changed'])

const user = reactive({ id: '', username: '', email: '' })
const pwd = reactive({ current_password: '', new_password: '' })
const savingProfile = ref(false)
const savingPwd = ref(false)
const profileMsg = ref('')
const profileError = ref(false)
const pwdMsg = ref('')
const pwdError = ref(false)

onMounted(async () => {
  const { data } = await api.get('/auth/users/me/')
  user.id = data.id
  user.username = data.username
  user.email = data.email || ''
})

async function updateProfile() {
  savingProfile.value = true
  profileMsg.value = ''
  profileError.value = false
  try {
    const { data } = await api.patch('/auth/users/me/', {
      username: user.username,
      email: user.email,
    })
    localStorage.setItem('auth_username', data.username)
    emit('auth-changed')
    profileMsg.value = 'Учётные данные успешно обновлены.'
  } catch (err) {
    profileError.value = true
    profileMsg.value = extractErrorMessage(err, 'Ошибка обновления профиля.')
  } finally {
    savingProfile.value = false
  }
}

async function changePassword() {
  savingPwd.value = true
  pwdMsg.value = ''
  pwdError.value = false
  try {
    await api.post('/auth/users/set_password/', pwd)
    pwdMsg.value = 'Пароль успешно изменён.'
    pwd.current_password = ''
    pwd.new_password = ''
  } catch (err) {
    pwdError.value = true
    pwdMsg.value = extractErrorMessage(err, 'Ошибка смены пароля.')
  } finally {
    savingPwd.value = false
  }
}
</script>
