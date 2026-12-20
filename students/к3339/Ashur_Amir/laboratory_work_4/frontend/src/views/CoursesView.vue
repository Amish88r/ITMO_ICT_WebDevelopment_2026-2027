<template>
  <v-card>
    <v-tabs v-model="tab" color="primary">
      <v-tab value="courses">Курсы переподготовки ({{ courses.length }})</v-tab>
      <v-tab value="enrollments">Записи на курсы и результаты ({{ enrollments.length }})</v-tab>
    </v-tabs>

    <v-alert v-if="pageError" type="error" variant="tonal" closable class="mx-4 mt-2" @click:close="pageError = ''">
      {{ pageError }}
    </v-alert>

    <v-window v-model="tab">
      <v-window-item value="courses">
        <v-card-title class="d-flex align-center">
          <span>Каталог курсов биржи труда</span>
          <v-spacer />
          <v-btn color="primary" prepend-icon="mdi-plus" @click="openCourseDialog()">Добавить курс</v-btn>
        </v-card-title>

        <v-data-table :headers="courseHeaders" :items="courses" :loading="loading">
          <template #item.actions="{ item }">
            <v-btn icon="mdi-pencil" size="small" variant="text" @click="openCourseDialog(item)" />
            <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="removeCourse(item.id)" />
          </template>
        </v-data-table>
      </v-window-item>

      <v-window-item value="enrollments">
        <v-card-title class="d-flex align-center">
          <span>Обучение соискателей и присвоение разрядов</span>
          <v-spacer />
          <v-btn color="secondary" prepend-icon="mdi-account-plus" @click="openEnrollDialog()">
            Записать на курс
          </v-btn>
        </v-card-title>

        <v-data-table :headers="enrollHeaders" :items="enrollments" :loading="loading">
          <template #item.seeker_name="{ item }">
            {{ seekerName(item.seeker) }}
          </template>
          <template #item.status_display="{ item }">
            <v-chip :color="statusColor(item.status)" size="small">
              {{ item.status_display }}
            </v-chip>
          </template>
          <template #item.received_rank="{ item }">
            {{ item.received_rank ?? '—' }}
          </template>
          <template #item.actions="{ item }">
            <v-btn
              icon="mdi-pencil"
              size="small"
              variant="text"
              title="Внести результат обучения / изменить статус"
              @click="openEnrollDialog(item)"
            />
            <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="removeEnrollment(item.id)" />
          </template>
        </v-data-table>
      </v-window-item>
    </v-window>

    <v-dialog v-model="courseDialog" max-width="520">
      <v-card>
        <v-card-title>{{ courseForm.id ? 'Редактировать курс' : 'Новый курс переподготовки' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-select
            v-model="courseForm.profession"
            :items="professions"
            item-title="title"
            item-value="id"
            label="Осваиваемая профессия"
            variant="outlined"
            density="comfortable"
          />
          <v-text-field v-model="courseForm.title" label="Название курса" variant="outlined" density="comfortable" />
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field v-model="courseForm.start_date" label="Дата начала" type="date" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="courseForm.end_date" label="Дата окончания" type="date" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6">
              <v-text-field v-model.number="courseForm.hours" label="Часов" type="number" min="1" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6">
              <v-text-field v-model.number="courseForm.awarded_rank" label="Плановый разряд" type="number" min="1" variant="outlined" density="comfortable" />
            </v-col>
          </v-row>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="courseDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveCourse">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="enrollDialog" max-width="520">
      <v-card>
        <v-card-title>{{ enrollForm.id ? 'Результат обучения на курсе' : 'Запись соискателя на курс' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-select
            v-model="enrollForm.seeker"
            :items="seekers"
            :item-title="(s) => `${s.last_name} ${s.first_name} ${s.patronymic || ''}`.trim()"
            item-value="id"
            label="Соискатель"
            :disabled="Boolean(enrollForm.id)"
            variant="outlined"
            density="comfortable"
          />
          <v-select
            v-model="enrollForm.course"
            :items="courses"
            :item-title="(c) => `${c.title} (${c.profession_title}, разряд ${c.awarded_rank})`"
            item-value="id"
            label="Курс"
            :disabled="Boolean(enrollForm.id)"
            variant="outlined"
            density="comfortable"
          />
          <v-select
            v-model="enrollForm.status"
            :items="statusChoices"
            item-title="text"
            item-value="value"
            label="Статус обучения"
            variant="outlined"
            density="comfortable"
          />
          <v-text-field
            v-model.number="enrollForm.received_rank"
            label="Присвоенный разряд (при завершении обновляет профиль соискателя)"
            type="number"
            min="1"
            clearable
            variant="outlined"
            density="comfortable"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="enrollDialog = false">Отмена</v-btn>
          <v-btn color="secondary" :loading="saving" @click="saveEnrollment">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import api, { extractErrorMessage } from '@/api/client'

const tab = ref('courses')

const courseHeaders = [
  { title: 'ID', key: 'id', width: '65px' },
  { title: 'Название курса', key: 'title' },
  { title: 'Профессия', key: 'profession_title' },
  { title: 'Начало', key: 'start_date' },
  { title: 'Окончание', key: 'end_date' },
  { title: 'Часы', key: 'hours' },
  { title: 'Разряд', key: 'awarded_rank' },
  { title: 'Действия', key: 'actions', sortable: false, width: '120px' },
]

const enrollHeaders = [
  { title: 'ID', key: 'id', width: '65px' },
  { title: 'Соискатель', key: 'seeker_name' },
  { title: 'Курс', key: 'course_title' },
  { title: 'Статус', key: 'status_display' },
  { title: 'Присвоенный разряд', key: 'received_rank' },
  { title: 'Действия', key: 'actions', sortable: false, width: '120px' },
]

const statusChoices = [
  { value: 'enrolled', text: 'Зачислен (enrolled)' },
  { value: 'completed', text: 'Завершён (completed)' },
  { value: 'expelled', text: 'Отчислен (expelled)' },
]

const todayStr = () => new Date().toISOString().slice(0, 10)

const courses = ref([])
const enrollments = ref([])
const professions = ref([])
const seekers = ref([])
const loading = ref(false)
const saving = ref(false)
const courseDialog = ref(false)
const enrollDialog = ref(false)
const pageError = ref('')
const formError = ref('')

const courseForm = reactive({
  id: null,
  profession: null,
  title: '',
  start_date: todayStr(),
  end_date: todayStr(),
  hours: 72,
  awarded_rank: 3,
})

const enrollForm = reactive({
  id: null,
  seeker: null,
  course: null,
  status: 'enrolled',
  received_rank: null,
})

function seekerName(id) {
  const s = seekers.value.find((x) => x.id === id)
  return s ? `${s.last_name} ${s.first_name} ${s.patronymic || ''}`.trim() : `Соискатель #${id}`
}

function statusColor(st) {
  if (st === 'completed') return 'success'
  if (st === 'expelled') return 'error'
  return 'info'
}

async function load() {
  loading.value = true
  try {
    const [cRes, eRes, pRes, sRes] = await Promise.all([
      api.get('/api/courses/'),
      api.get('/api/course-enrollments/'),
      api.get('/api/professions/'),
      api.get('/api/seekers/'),
    ])
    courses.value = cRes.data.results || cRes.data
    enrollments.value = eRes.data.results || eRes.data
    professions.value = pRes.data.results || pRes.data
    seekers.value = sRes.data.results || sRes.data
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function openCourseDialog(item = null) {
  formError.value = ''
  Object.assign(courseForm, {
    id: item?.id || null,
    profession: item?.profession || professions.value[0]?.id || null,
    title: item?.title || '',
    start_date: item?.start_date || todayStr(),
    end_date: item?.end_date || todayStr(),
    hours: item?.hours || 72,
    awarded_rank: item?.awarded_rank || 3,
  })
  courseDialog.value = true
}

async function saveCourse() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      profession: courseForm.profession,
      title: courseForm.title,
      start_date: courseForm.start_date,
      end_date: courseForm.end_date,
      hours: courseForm.hours,
      awarded_rank: courseForm.awarded_rank,
    }
    if (courseForm.id) {
      await api.put(`/api/courses/${courseForm.id}/`, payload)
    } else {
      await api.post('/api/courses/', payload)
    }
    courseDialog.value = false
    await load()
  } catch (err) {
    formError.value = extractErrorMessage(err)
  } finally {
    saving.value = false
  }
}

async function removeCourse(id) {
  pageError.value = ''
  try {
    await api.delete(`/api/courses/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

function openEnrollDialog(item = null) {
  formError.value = ''
  Object.assign(enrollForm, {
    id: item?.id || null,
    seeker: item?.seeker || seekers.value[0]?.id || null,
    course: item?.course || courses.value[0]?.id || null,
    status: item?.status || 'enrolled',
    received_rank: item?.received_rank ?? null,
  })
  enrollDialog.value = true
}

async function saveEnrollment() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      seeker: enrollForm.seeker,
      course: enrollForm.course,
      status: enrollForm.status,
      received_rank:
        enrollForm.received_rank === '' || enrollForm.received_rank === null
          ? null
          : Number(enrollForm.received_rank),
    }
    if (enrollForm.id) {
      await api.put(`/api/course-enrollments/${enrollForm.id}/`, payload)
    } else {
      await api.post('/api/course-enrollments/', payload)
    }
    enrollDialog.value = false
    await load()
  } catch (err) {
    formError.value = extractErrorMessage(err)
  } finally {
    saving.value = false
  }
}

async function removeEnrollment(id) {
  pageError.value = ''
  try {
    await api.delete(`/api/course-enrollments/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  }
}

onMounted(load)
</script>
