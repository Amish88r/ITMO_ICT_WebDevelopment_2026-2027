<template>
  <v-card>
    <v-card-title class="d-flex align-center flex-wrap ga-2">
      <span>Работодатели</span>
      <v-spacer />
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Поиск предприятия"
        density="compact"
        variant="outlined"
        hide-details
        style="max-width: 280px"
      />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog()">Добавить</v-btn>
    </v-card-title>

    <v-alert v-if="pageError" type="error" variant="tonal" closable class="mx-4 mb-2" @click:close="pageError = ''">
      {{ pageError }}
    </v-alert>

    <v-data-table :headers="headers" :items="items" :search="search" :loading="loading">
      <template #item.actions="{ item }">
        <v-btn
          icon="mdi-briefcase-eye"
          size="small"
          variant="text"
          color="primary"
          title="Открытые вакансии предприятия"
          @click="showOpenVacancies(item)"
        />
        <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(item)" />
        <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="remove(item.id)" />
      </template>
    </v-data-table>

    <v-dialog v-model="dialog" max-width="550">
      <v-card>
        <v-card-title>{{ edited.id ? 'Редактировать работодателя' : 'Новый работодатель' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-text-field v-model="edited.name" label="Наименование предприятия" variant="outlined" density="comfortable" required />
          <v-text-field v-model="edited.address" label="Адрес" variant="outlined" density="comfortable" required />
          <v-text-field v-model="edited.contact_person" label="Контактное лицо" variant="outlined" density="comfortable" required />
          <v-text-field v-model="edited.phone" label="Телефон" variant="outlined" density="comfortable" required />
          <v-text-field v-model="edited.email" label="Email" type="email" variant="outlined" density="comfortable" required />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="vacanciesDialog" max-width="700">
      <v-card v-if="employerDetail">
        <v-card-title class="d-flex align-center">
          <span>Открытые вакансии: {{ employerDetail.employer.name }}</span>
          <v-spacer />
          <v-chip color="primary" size="small">
            Всего: {{ employerDetail.open_vacancies_count }}
          </v-chip>
        </v-card-title>
        <v-card-subtitle>
          Контакт: {{ employerDetail.employer.contact_person }} • {{ employerDetail.employer.phone }} • {{ employerDetail.employer.address }}
        </v-card-subtitle>
        <v-card-text>
          <v-list v-if="employerDetail.open_vacancies.length" lines="two">
            <v-list-item
              v-for="vac in employerDetail.open_vacancies"
              :key="vac.id"
              :title="`${vac.title} — ${vac.salary} ₽`"
              :subtitle="`Образование: ${vac.required_education_display} • Стаж: ${vac.required_experience} лет • Разряд: ${vac.required_rank ?? 'не треб.'} • Подана: ${vac.submitted_at}`"
            >
              <template #append>
                <div class="d-flex flex-wrap ga-1">
                  <v-chip v-for="p in vac.professions" :key="p.id" size="x-small" color="secondary" variant="tonal">
                    {{ p.title }}
                  </v-chip>
                </div>
              </template>
            </v-list-item>
          </v-list>
          <v-alert v-else type="info" variant="tonal">
            У данного предприятия сейчас нет открытых вакансий.
          </v-alert>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="vacanciesDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import api, { extractErrorMessage } from '@/api/client'

const headers = [
  { title: 'ID', key: 'id', width: '70px' },
  { title: 'Предприятие', key: 'name' },
  { title: 'Адрес', key: 'address' },
  { title: 'Контактное лицо', key: 'contact_person' },
  { title: 'Телефон', key: 'phone' },
  { title: 'Email', key: 'email' },
  { title: 'Действия', key: 'actions', sortable: false, width: '150px' },
]

const items = ref([])
const search = ref('')
const loading = ref(false)
const saving = ref(false)
const dialog = ref(false)
const vacanciesDialog = ref(false)
const employerDetail = ref(null)
const pageError = ref('')
const formError = ref('')
const edited = reactive({ id: null, name: '', address: '', contact_person: '', phone: '', email: '' })

async function load() {
  loading.value = true
  try {
    const { data } = await api.get('/api/employers/')
    items.value = data.results || data
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function openDialog(item = null) {
  formError.value = ''
  Object.assign(edited, {
    id: item?.id || null,
    name: item?.name || '',
    address: item?.address || '',
    contact_person: item?.contact_person || '',
    phone: item?.phone || '',
    email: item?.email || '',
  })
  dialog.value = true
}

async function showOpenVacancies(item) {
  pageError.value = ''
  try {
    const { data } = await api.get(`/api/employers/${item.id}/open-vacancies/`)
    employerDetail.value = data
    vacanciesDialog.value = true
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      name: edited.name,
      address: edited.address,
      contact_person: edited.contact_person,
      phone: edited.phone,
      email: edited.email,
    }
    if (edited.id) {
      await api.put(`/api/employers/${edited.id}/`, payload)
    } else {
      await api.post('/api/employers/', payload)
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
    await api.delete(`/api/employers/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

onMounted(load)
</script>
