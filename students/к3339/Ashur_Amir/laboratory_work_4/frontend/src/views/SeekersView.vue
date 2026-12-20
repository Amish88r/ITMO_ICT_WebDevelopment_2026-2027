<template>
  <v-card>
    <v-card-title class="d-flex align-center flex-wrap ga-2">
      <span>Соискатели и резюме</span>
      <v-spacer />
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Поиск соискателя"
        density="compact"
        variant="outlined"
        hide-details
        style="max-width: 260px"
      />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog()">Добавить соискателя</v-btn>
    </v-card-title>

    <v-alert v-if="pageError" type="error" variant="tonal" closable class="mx-4 mb-2" @click:close="pageError = ''">
      {{ pageError }}
    </v-alert>

    <v-data-table :headers="headers" :items="items" :search="search" :loading="loading">
      <template #item.full_name="{ item }">
        <strong>{{ item.last_name }} {{ item.first_name }} {{ item.patronymic || '' }}</strong>
      </template>
      <template #item.last_salary="{ item }">
        {{ item.last_salary ? `${item.last_salary} ₽` : '—' }}
      </template>
      <template #item.actions="{ item }">
        <v-btn
          icon="mdi-card-account-details"
          size="small"
          variant="text"
          color="primary"
          title="Карточка: резюме, профессии, курсы, подбор вакансий"
          @click="openCard(item.id)"
        />
        <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(item)" />
        <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="remove(item.id)" />
      </template>
    </v-data-table>

    <v-dialog v-model="dialog" max-width="640">
      <v-card>
        <v-card-title>{{ edited.id ? 'Редактировать соискателя' : 'Новый соискатель' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-row dense>
            <v-col cols="12" sm="4">
              <v-text-field v-model="edited.last_name" label="Фамилия" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field v-model="edited.first_name" label="Имя" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field v-model="edited.patronymic" label="Отчество" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="edited.birth_date" label="Дата рождения" type="date" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="edited.passport" label="Паспорт (серия и номер)" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="edited.phone" label="Телефон" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="edited.email" label="Email" type="email" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12">
              <v-text-field v-model="edited.address" label="Адрес проживания" variant="outlined" density="comfortable" required />
            </v-col>
            <v-col cols="12" sm="4">
              <v-select
                v-model="edited.education"
                :items="educationLevels"
                item-title="text"
                item-value="value"
                label="Образование"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field
                v-model.number="edited.last_salary"
                label="Последняя ЗП (₽)"
                type="number"
                clearable
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field
                v-model="edited.registration_date"
                label="Дата учёта"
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

    <v-dialog v-model="cardDialog" max-width="820">
      <v-card v-if="detail">
        <v-card-title class="d-flex align-center">
          <span>{{ detail.last_name }} {{ detail.first_name }} {{ detail.patronymic || '' }}</span>
          <v-spacer />
          <v-chip size="small" color="primary">{{ detail.education_display }}</v-chip>
        </v-card-title>
        <v-card-subtitle>
          Паспорт: {{ detail.passport }} • Тел.: {{ detail.phone }} • Email: {{ detail.email }} • На учёте с {{ detail.registration_date }}
        </v-card-subtitle>

        <v-tabs v-model="cardTab" color="primary" class="mt-2">
          <v-tab value="resume">Резюме (1:1)</v-tab>
          <v-tab value="professions">Профессии ({{ detail.seeker_professions?.length || 0 }})</v-tab>
          <v-tab value="matching">Подбор вакансий ({{ matchingVacancies.length }})</v-tab>
          <v-tab value="history">Пособия и курсы</v-tab>
        </v-tabs>

        <v-card-text>
          <v-alert v-if="cardMsg" :type="cardError ? 'error' : 'success'" variant="tonal" class="mb-3">
            {{ cardMsg }}
          </v-alert>

          <v-window v-model="cardTab">
            <v-window-item value="resume">
              <v-row dense class="mt-1">
                <v-col cols="12" sm="6">
                  <v-select
                    v-model="resumeForm.desired_profession"
                    :items="professions"
                    item-title="title"
                    item-value="id"
                    label="Желаемая профессия"
                    clearable
                    variant="outlined"
                    density="comfortable"
                  />
                </v-col>
                <v-col cols="12" sm="6">
                  <v-text-field
                    v-model.number="resumeForm.desired_salary"
                    label="Желаемая зарплата (₽)"
                    type="number"
                    clearable
                    variant="outlined"
                    density="comfortable"
                  />
                </v-col>
                <v-col cols="12">
                  <v-textarea v-model="resumeForm.work_history" label="Опыт работы" rows="2" variant="outlined" density="comfortable" />
                </v-col>
                <v-col cols="12" sm="6">
                  <v-textarea v-model="resumeForm.skills" label="Навыки" rows="2" variant="outlined" density="comfortable" />
                </v-col>
                <v-col cols="12" sm="6">
                  <v-textarea v-model="resumeForm.about" label="О себе" rows="2" variant="outlined" density="comfortable" />
                </v-col>
              </v-row>
              <div class="d-flex ga-2">
                <v-btn color="primary" :loading="savingCard" @click="saveResume">
                  {{ resumeForm.id ? 'Обновить резюме' : 'Создать резюме' }}
                </v-btn>
                <v-btn v-if="resumeForm.id" color="error" variant="outlined" @click="deleteResume">
                  Удалить резюме
                </v-btn>
              </div>
            </v-window-item>

            <v-window-item value="professions">
              <v-list density="compact" class="mb-3">
                <v-list-item
                  v-for="sp in detail.seeker_professions"
                  :key="sp.id"
                  :title="sp.profession.title"
                  :subtitle="`Стаж: ${sp.experience_years} лет • Разряд: ${sp.rank ?? 'не указан'}`"
                >
                  <template #append>
                    <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="removeSeekerProfession(sp.id)" />
                  </template>
                </v-list-item>
                <v-list-item v-if="!detail.seeker_professions?.length" title="Профессии пока не добавлены" />
              </v-list>

              <v-divider class="mb-3" />
              <div class="text-subtitle-2 mb-2">Добавить профессию соискателю</div>
              <v-row dense>
                <v-col cols="12" sm="5">
                  <v-select
                    v-model="profForm.profession"
                    :items="professions"
                    item-title="title"
                    item-value="id"
                    label="Профессия"
                    variant="outlined"
                    density="compact"
                  />
                </v-col>
                <v-col cols="6" sm="3">
                  <v-text-field
                    v-model.number="profForm.experience_years"
                    label="Стаж (лет)"
                    type="number"
                    min="0"
                    variant="outlined"
                    density="compact"
                  />
                </v-col>
                <v-col cols="6" sm="2">
                  <v-text-field
                    v-model.number="profForm.rank"
                    label="Разряд"
                    type="number"
                    min="1"
                    clearable
                    variant="outlined"
                    density="compact"
                  />
                </v-col>
                <v-col cols="12" sm="2">
                  <v-btn color="primary" block @click="addSeekerProfession">Добавить</v-btn>
                </v-col>
              </v-row>
            </v-window-item>

            <v-window-item value="matching">
              <v-list v-if="matchingVacancies.length" lines="two">
                <v-list-item
                  v-for="vac in matchingVacancies"
                  :key="vac.id"
                  :title="`${vac.title} (${vac.employer_name}) — ${vac.salary} ₽`"
                  :subtitle="`Образование: ${vac.required_education_display} • Стаж: ${vac.required_experience} л. • Разряд: ${vac.required_rank ?? 'не треб.'}`"
                >
                  <template #append>
                    <v-btn color="success" size="small" variant="tonal" @click="hireOnVacancy(vac.id)">
                      Принять
                    </v-btn>
                  </template>
                </v-list-item>
              </v-list>
              <v-alert v-else type="info" variant="tonal">
                Подходящих открытых вакансий по профессии, образованию, стажу и разряду не найдено.
              </v-alert>
            </v-window-item>

            <v-window-item value="history">
              <div class="text-subtitle-2 mb-1">Курсы переподготовки</div>
              <v-list density="compact" class="mb-3">
                <v-list-item
                  v-for="ce in detail.course_enrollments"
                  :key="ce.id"
                  :title="`${ce.course.title} (${ce.course.profession_title})`"
                  :subtitle="`Статус: ${ce.status_display} • Присвоенный разряд: ${ce.received_rank ?? '—'}`"
                />
                <v-list-item v-if="!detail.course_enrollments?.length" title="На курсы не записывался" />
              </v-list>

              <v-divider class="mb-3" />
              <div class="text-subtitle-2 mb-1">Начисленные пособия</div>
              <v-list density="compact">
                <v-list-item
                  v-for="b in detail.benefits"
                  :key="b.id"
                  :title="`Пособие: ${b.amount} ₽ (базовая ЗП: ${b.base_salary} ₽)`"
                  :subtitle="`Период выплат: ${b.start_date} — ${b.end_date}`"
                />
                <v-list-item v-if="!detail.benefits?.length" title="Пособия не назначались" />
              </v-list>
            </v-window-item>
          </v-window>
        </v-card-text>

        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="cardDialog = false">Закрыть</v-btn>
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
  { title: 'ФИО соискателя', key: 'full_name' },
  { title: 'Паспорт', key: 'passport' },
  { title: 'Телефон', key: 'phone' },
  { title: 'Образование', key: 'education_display' },
  { title: 'Последняя ЗП', key: 'last_salary' },
  { title: 'Дата учёта', key: 'registration_date' },
  { title: 'Действия', key: 'actions', sortable: false, width: '150px' },
]

const educationLevels = [
  { value: 1, text: '1 — Среднее общее' },
  { value: 2, text: '2 — Среднее профессиональное' },
  { value: 3, text: '3 — Высшее' },
]

const todayStr = () => new Date().toISOString().slice(0, 10)

const items = ref([])
const professions = ref([])
const search = ref('')
const loading = ref(false)
const saving = ref(false)
const dialog = ref(false)
const pageError = ref('')
const formError = ref('')

const cardDialog = ref(false)
const cardTab = ref('resume')
const detail = ref(null)
const matchingVacancies = ref([])
const savingCard = ref(false)
const cardMsg = ref('')
const cardError = ref(false)

const edited = reactive({
  id: null,
  last_name: '',
  first_name: '',
  patronymic: '',
  birth_date: '',
  passport: '',
  phone: '',
  email: '',
  address: '',
  education: 2,
  last_salary: null,
  registration_date: todayStr(),
})

const resumeForm = reactive({
  id: null,
  desired_profession: null,
  desired_salary: null,
  work_history: '',
  skills: '',
  about: '',
})

const profForm = reactive({
  profession: null,
  experience_years: 0,
  rank: null,
})

async function load() {
  loading.value = true
  try {
    const [sRes, pRes] = await Promise.all([api.get('/api/seekers/'), api.get('/api/professions/')])
    items.value = sRes.data.results || sRes.data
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
    last_name: item?.last_name || '',
    first_name: item?.first_name || '',
    patronymic: item?.patronymic || '',
    birth_date: item?.birth_date || '1995-05-15',
    passport: item?.passport || '',
    phone: item?.phone || '',
    email: item?.email || '',
    address: item?.address || '',
    education: item?.education || 2,
    last_salary: item?.last_salary ?? null,
    registration_date: item?.registration_date || todayStr(),
  })
  dialog.value = true
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      last_name: edited.last_name,
      first_name: edited.first_name,
      patronymic: edited.patronymic || null,
      birth_date: edited.birth_date,
      passport: edited.passport,
      phone: edited.phone,
      email: edited.email,
      address: edited.address,
      education: edited.education,
      last_salary: edited.last_salary === '' || edited.last_salary === null ? null : edited.last_salary,
      registration_date: edited.registration_date,
    }
    if (edited.id) {
      await api.put(`/api/seekers/${edited.id}/`, payload)
    } else {
      await api.post('/api/seekers/', payload)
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
    await api.delete(`/api/seekers/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

async function openCard(seekerId) {
  cardMsg.value = ''
  cardError.value = false
  await reloadCard(seekerId)
  cardDialog.value = true
}

async function reloadCard(seekerId) {
  const [dRes, mRes] = await Promise.all([
    api.get(`/api/seekers/${seekerId}/`),
    api.get(`/api/seekers/${seekerId}/matching-vacancies/`),
  ])
  detail.value = dRes.data
  matchingVacancies.value = mRes.data.matching_vacancies || []
  const r = dRes.data.resume
  Object.assign(resumeForm, {
    id: r?.id || null,
    desired_profession: r?.desired_profession || null,
    desired_salary: r?.desired_salary ?? null,
    work_history: r?.work_history || '',
    skills: r?.skills || '',
    about: r?.about || '',
  })
  profForm.profession = professions.value[0]?.id || null
  profForm.experience_years = 0
  profForm.rank = null
}

async function saveResume() {
  savingCard.value = true
  cardMsg.value = ''
  cardError.value = false
  try {
    const payload = {
      seeker: detail.value.id,
      desired_profession: resumeForm.desired_profession || null,
      desired_salary:
        resumeForm.desired_salary === '' || resumeForm.desired_salary === null
          ? null
          : resumeForm.desired_salary,
      work_history: resumeForm.work_history || null,
      skills: resumeForm.skills || null,
      about: resumeForm.about || null,
    }
    if (resumeForm.id) {
      await api.put(`/api/resumes/${resumeForm.id}/`, payload)
      cardMsg.value = 'Резюме обновлено.'
    } else {
      await api.post('/api/resumes/', payload)
      cardMsg.value = 'Резюме создано.'
    }
    await reloadCard(detail.value.id)
  } catch (err) {
    cardError.value = true
    cardMsg.value = extractErrorMessage(err)
  } finally {
    savingCard.value = false
  }
}

async function deleteResume() {
  cardMsg.value = ''
  cardError.value = false
  try {
    await api.delete(`/api/resumes/${resumeForm.id}/`)
    cardMsg.value = 'Резюме удалено.'
    await reloadCard(detail.value.id)
  } catch (err) {
    cardError.value = true
    cardMsg.value = extractErrorMessage(err)
  }
}

async function addSeekerProfession() {
  cardMsg.value = ''
  cardError.value = false
  try {
    await api.post('/api/seeker-professions/', {
      seeker: detail.value.id,
      profession: profForm.profession,
      experience_years: Number(profForm.experience_years) || 0,
      rank: profForm.rank === '' || profForm.rank === null ? null : Number(profForm.rank),
    })
    cardMsg.value = 'Профессия добавлена.'
    await reloadCard(detail.value.id)
  } catch (err) {
    cardError.value = true
    cardMsg.value = extractErrorMessage(err, 'Не удалось добавить профессию (возможно, она уже указана у соискателя).')
  }
}

async function removeSeekerProfession(spId) {
  cardMsg.value = ''
  cardError.value = false
  try {
    await api.delete(`/api/seeker-professions/${spId}/`)
    await reloadCard(detail.value.id)
  } catch (err) {
    cardError.value = true
    cardMsg.value = extractErrorMessage(err)
  }
}

async function hireOnVacancy(vacancyId) {
  cardMsg.value = ''
  cardError.value = false
  try {
    await api.post(`/api/vacancies/${vacancyId}/close/`, {
      hired_seeker: detail.value.id,
      closed_at: todayStr(),
    })
    cardMsg.value = 'Соискатель успешно принят, вакансия закрыта!'
    await reloadCard(detail.value.id)
  } catch (err) {
    cardError.value = true
    cardMsg.value = extractErrorMessage(err)
  }
}

onMounted(load)
</script>
