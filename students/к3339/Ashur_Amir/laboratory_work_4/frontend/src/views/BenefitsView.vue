<template>
  <v-card>
    <v-card-title class="d-flex align-center flex-wrap ga-2">
      <span>Пособия по безработице</span>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog()">Назначить пособие</v-btn>
    </v-card-title>

    <v-alert v-if="pageError" type="error" variant="tonal" closable class="mx-4 mb-2" @click:close="pageError = ''">
      {{ pageError }}
    </v-alert>

    <v-data-table :headers="headers" :items="items" :loading="loading">
      <template #item.seeker_name="{ item }">
        {{ seekerName(item.seeker) }}
      </template>
      <template #item.base_salary="{ item }">
        {{ item.base_salary }} ₽
      </template>
      <template #item.amount="{ item }">
        <strong>{{ item.amount }} ₽</strong>
      </template>
      <template #item.active="{ item }">
        <v-chip :color="isActive(item) ? 'success' : 'grey'" size="small">
          {{ isActive(item) ? 'Выплачивается' : 'Неактивно' }}
        </v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(item)" />
        <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="remove(item.id)" />
      </template>
    </v-data-table>

    <v-dialog v-model="dialog" max-width="500">
      <v-card>
        <v-card-title>{{ edited.id ? 'Редактировать пособие' : 'Назначение пособия' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-select
            v-model="edited.seeker"
            :items="seekers"
            :item-title="(s) => `${s.last_name} ${s.first_name} ${s.patronymic || ''}`.trim()"
            item-value="id"
            label="Соискатель"
            variant="outlined"
            density="comfortable"
            @update:model-value="onSeekerSelected"
          />
          <v-text-field
            v-model.number="edited.base_salary"
            label="Базовая зарплата (исторический снимок, ₽)"
            type="number"
            variant="outlined"
            density="comfortable"
          />
          <v-text-field
            v-model.number="edited.amount"
            label="Размер пособия (₽)"
            type="number"
            variant="outlined"
            density="comfortable"
          />
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="edited.start_date"
                label="Дата начала выплат"
                type="date"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="edited.end_date"
                label="Дата окончания выплат"
                type="date"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
          </v-row>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import api, { extractErrorMessage } from '@/api/client'

const headers = [
  { title: 'ID', key: 'id', width: '65px' },
  { title: 'Соискатель', key: 'seeker_name' },
  { title: 'Базовая ЗП', key: 'base_salary' },
  { title: 'Размер пособия', key: 'amount' },
  { title: 'Начало', key: 'start_date' },
  { title: 'Окончание', key: 'end_date' },
  { title: 'Статус на сегодня', key: 'active', sortable: false },
  { title: 'Действия', key: 'actions', sortable: false, width: '120px' },
]

const todayStr = () => new Date().toISOString().slice(0, 10)

const items = ref([])
const seekers = ref([])
const loading = ref(false)
const saving = ref(false)
const dialog = ref(false)
const pageError = ref('')
const formError = ref('')
const edited = reactive({
  id: null,
  seeker: null,
  base_salary: 0,
  amount: 0,
  start_date: todayStr(),
  end_date: todayStr(),
})

function seekerName(id) {
  const s = seekers.value.find((x) => x.id === id)
  return s ? `${s.last_name} ${s.first_name} ${s.patronymic || ''}`.trim() : `Соискатель #${id}`
}

function isActive(b) {
  const t = todayStr()
  return b.start_date <= t && t <= b.end_date
}

function onSeekerSelected(seekerId) {
  if (edited.id) return
  const s = seekers.value.find((x) => x.id === seekerId)
  if (s && s.last_salary) {
    edited.base_salary = Number(s.last_salary)
    edited.amount = Math.round(Number(s.last_salary) * 0.75)
  }
}

async function load() {
  loading.value = true
  try {
    const [bRes, sRes] = await Promise.all([api.get('/api/benefits/'), api.get('/api/seekers/')])
    items.value = bRes.data.results || bRes.data
    seekers.value = sRes.data.results || sRes.data
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function openDialog(item = null) {
  formError.value = ''
  const defaultSeeker = seekers.value[0]
  Object.assign(edited, {
    id: item?.id || null,
    seeker: item?.seeker || defaultSeeker?.id || null,
    base_salary: item?.base_salary ?? Number(defaultSeeker?.last_salary || 20000),
    amount: item?.amount ?? Math.round(Number(defaultSeeker?.last_salary || 20000) * 0.75),
    start_date: item?.start_date || todayStr(),
    end_date: item?.end_date || todayStr(),
  })
  dialog.value = true
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      seeker: edited.seeker,
      base_salary: edited.base_salary,
      amount: edited.amount,
      start_date: edited.start_date,
      end_date: edited.end_date,
    }
    if (edited.id) {
      await api.put(`/api/benefits/${edited.id}/`, payload)
    } else {
      await api.post('/api/benefits/', payload)
    }
    dialog.value = false
    await load()
  } catch (err) {
    formError.value = extractErrorMessage(err)
  } finally {
    saving.value = false
  }
}

async function remove(id) {
  pageError.value = ''
  try {
    await api.delete(`/api/benefits/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

onMounted(load)
</script>
