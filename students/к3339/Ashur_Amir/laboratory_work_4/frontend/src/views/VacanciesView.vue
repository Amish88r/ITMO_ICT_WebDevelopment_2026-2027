<template>
  <v-card>
    <v-card-title class="d-flex align-center flex-wrap ga-2">
      <span>Вакансии предприятий</span>
      <v-spacer />
      <v-select
        v-model="statusFilter"
        :items="statusOptions"
        item-title="text"
        item-value="value"
        label="Статус"
        density="compact"
        variant="outlined"
        hide-details
        style="max-width: 180px"
      />
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Поиск вакансии"
        density="compact"
        variant="outlined"
        hide-details
        style="max-width: 250px"
      />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog()">Добавить вакансию</v-btn>
    </v-card-title>

    <v-alert v-if="pageError" type="error" variant="tonal" closable class="mx-4 mb-2" @click:close="pageError = ''">
      {{ pageError }}
    </v-alert>

    <v-data-table :headers="headers" :items="filteredItems" :search="search" :loading="loading">
      <template #item.professions="{ item }">
        <div class="d-flex flex-wrap ga-1 py-1">
          <v-chip v-for="p in item.professions" :key="p.id" size="x-small" color="primary" variant="tonal">
            {{ p.title }}
          </v-chip>
          <span v-if="!item.professions?.length" class="text-caption text-medium-emphasis">—</span>
        </div>
      </template>

      <template #item.requirements="{ item }">
        <div class="text-caption">
          {{ item.required_education_display }} • стаж {{ item.required_experience }} л.
          <span v-if="item.required_rank">• разряд {{ item.required_rank }}</span>
        </div>
      </template>

      <template #item.salary="{ item }">
        {{ item.salary }} ₽
      </template>

      <template #item.is_open="{ item }">
        <v-chip :color="item.is_open ? 'success' : 'grey'" size="small">
          {{ item.is_open ? 'Открыта' : `Закрыта (${item.closed_at || ''})` }}
        </v-chip>
      </template>

      <template #item.actions="{ item }">
        <v-btn
          v-if="item.is_open"
          icon="mdi-check-decagram"
          size="small"
          variant="text"
          color="success"
          title="Закрыть вакансию (принять соискателя)"
          @click="openCloseDialog(item)"
        />
        <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(item)" />
        <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="remove(item.id)" />
      </template>
    </v-data-table>

    <v-dialog v-model="dialog" max-width="600">
      <v-card>
        <v-card-title>{{ edited.id ? 'Редактировать вакансию' : 'Новая вакансия' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-select
            v-model="edited.employer"
            :items="employers"
            item-title="name"
            item-value="id"
            label="Работодатель"
            variant="outlined"
            density="comfortable"
          />
          <v-text-field
            v-model="edited.title"
            label="Название вакансии"
            variant="outlined"
            density="comfortable"
            required
          />
          <v-select
            v-model="edited.profession_ids"
            :items="professions"
            item-title="title"
            item-value="id"
            label="Требуемые профессии (M:N)"
            multiple
            chips
            closable-chips
            variant="outlined"
            density="comfortable"
          />
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-select
                v-model="edited.required_education"
                :items="educationLevels"
                item-title="text"
                item-value="value"
                label="Требуемое образование"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="6" sm="3">
              <v-text-field
                v-model.number="edited.required_experience"
                label="Стаж (лет)"
                type="number"
                min="0"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="6" sm="3">
              <v-text-field
                v-model.number="edited.required_rank"
                label="Разряд"
                type="number"
                min="1"
                clearable
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model.number="edited.salary"
                label="Зарплата (₽)"
                type="number"
                min="0"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="edited.submitted_at"
                label="Дата подачи"
                type="date"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
          </v-row>
          <v-textarea
            v-model="edited.extra_info"
            label="Дополнительная информация"
            rows="2"
            variant="outlined"
            density="comfortable"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="closeDialog" max-width="480">
      <v-card>
        <v-card-title>Закрытие вакансии</v-card-title>
        <v-card-subtitle>{{ closeForm.title }}</v-card-subtitle>
        <v-card-text>
          <v-alert v-if="closeError" type="error" variant="tonal" class="mb-3">
            {{ closeError }}
          </v-alert>
          <v-select
            v-model="closeForm.hired_seeker"
            :items="seekers"
            :item-title="(s) => `${s.last_name} ${s.first_name} ${s.patronymic || ''}`.trim()"
            item-value="id"
            label="Принятый соискатель"
            variant="outlined"
            density="comfortable"
          />
          <v-text-field
            v-model="closeForm.closed_at"
            label="Дата закрытия"
            type="date"
            variant="outlined"
            density="comfortable"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="closeDialog = false">Отмена</v-btn>
          <v-btn color="success" :loading="closing" @click="closeVacancy">Подтвердить закрытие</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import api, { extractErrorMessage } from '@/api/client'

const headers = [
  { title: 'ID', key: 'id', width: '65px' },
  { title: 'Вакансия', key: 'title' },
  { title: 'Предприятие', key: 'employer_name' },
  { title: 'Требуемые профессии', key: 'professions', sortable: false },
  { title: 'Требования', key: 'requirements', sortable: false },
  { title: 'Зарплата', key: 'salary' },
  { title: 'Подана', key: 'submitted_at' },
  { title: 'Статус', key: 'is_open' },
  { title: 'Действия', key: 'actions', sortable: false, width: '150px' },
]

const statusOptions = [
  { value: 'all', text: 'Все вакансии' },
  { value: 'open', text: 'Только открытые' },
  { value: 'closed', text: 'Закрытые' },
]

const educationLevels = [
  { value: 1, text: '1 — Среднее общее' },
  { value: 2, text: '2 — Среднее профессиональное' },
  { value: 3, text: '3 — Высшее' },
]

const items = ref([])
const employers = ref([])
const seekers = ref([])
const professions = ref([])
const search = ref('')
const statusFilter = ref('all')
const loading = ref(false)
const saving = ref(false)
const closing = ref(false)
const dialog = ref(false)
const closeDialog = ref(false)
const pageError = ref('')
const formError = ref('')
const closeError = ref('')

const filteredItems = computed(() => {
  if (statusFilter.value === 'open') return items.value.filter((v) => v.is_open)
  if (statusFilter.value === 'closed') return items.value.filter((v) => !v.is_open)
  return items.value
})

const todayStr = () => new Date().toISOString().slice(0, 10)

const edited = reactive({
  id: null,
  employer: null,
  title: '',
  profession_ids: [],
  required_education: 1,
  required_experience: 0,
  required_rank: null,
  salary: 0,
  submitted_at: todayStr(),
  extra_info: '',
})

const closeForm = reactive({
  id: null,
  title: '',
  hired_seeker: null,
  closed_at: todayStr(),
})

async function load() {
  loading.value = true
  try {
    const [vRes, eRes, sRes, pRes] = await Promise.all([
      api.get('/api/vacancies/'),
      api.get('/api/employers/'),
      api.get('/api/seekers/'),
      api.get('/api/professions/'),
    ])
    items.value = vRes.data.results || vRes.data
    employers.value = eRes.data.results || eRes.data
    seekers.value = sRes.data.results || sRes.data
    professions.value = pRes.data.results || pRes.data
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
    employer: item?.employer || employers.value[0]?.id || null,
    title: item?.title || '',
    profession_ids: item?.professions ? item.professions.map((p) => p.id) : [],
    required_education: item?.required_education || 1,
    required_experience: item?.required_experience ?? 0,
    required_rank: item?.required_rank ?? null,
    salary: item?.salary || 30000,
    submitted_at: item?.submitted_at || todayStr(),
    extra_info: item?.extra_info || '',
  })
  dialog.value = true
}

function openCloseDialog(item) {
  closeError.value = ''
  closeForm.id = item.id
  closeForm.title = `${item.title} (${item.employer_name})`
  closeForm.hired_seeker = null
  closeForm.closed_at = todayStr()
  closeDialog.value = true
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      employer: edited.employer,
      title: edited.title,
      profession_ids: edited.profession_ids,
      required_education: edited.required_education,
      required_experience: Number(edited.required_experience) || 0,
      required_rank:
        edited.required_rank === '' || edited.required_rank === null
          ? null
          : Number(edited.required_rank),
      salary: edited.salary,
      submitted_at: edited.submitted_at,
      extra_info: edited.extra_info || null,
    }
    if (edited.id) {
      await api.patch(`/api/vacancies/${edited.id}/`, payload)
    } else {
      await api.post('/api/vacancies/', payload)
    }
    dialog.value = false
    await load()
  } catch (err) {
    formError.value = extractErrorMessage(err)
  } finally {
    saving.value = false
  }
}

async function closeVacancy() {
  closeError.value = ''
  closing.value = true
  try {
    await api.post(`/api/vacancies/${closeForm.id}/close/`, {
      hired_seeker: closeForm.hired_seeker,
      closed_at: closeForm.closed_at,
    })
    closeDialog.value = false
    await load()
  } catch (err) {
    closeError.value = extractErrorMessage(err, 'Выберите соискателя для закрытия вакансии.')
  } finally {
    closing.value = false
  }
}

async function remove(id) {
  pageError.value = ''
  try {
    await api.delete(`/api/vacancies/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

onMounted(load)
</script>
