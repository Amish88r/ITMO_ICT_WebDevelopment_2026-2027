<template>
  <v-row>
    <v-col cols="12">
      <v-card>
        <v-card-title class="d-flex align-center">
          <span>Аналитические запросы и отчёт (Вариант 11)</span>
          <v-spacer />
          <v-btn color="primary" prepend-icon="mdi-refresh" :loading="loading" @click="loadAll">
            Обновить данные
          </v-btn>
        </v-card-title>
        <v-alert v-if="pageError" type="error" variant="tonal" class="mx-4 mb-3">
          {{ pageError }}
        </v-alert>
      </v-card>
    </v-col>

    <!-- Сводные карточки запросов 2, 4, 5 -->
    <v-col cols="12" md="4">
      <v-card class="h-100">
        <v-card-subtitle class="pt-3">Запрос 4 • Действующие пособия ({{ asOfDate }})</v-card-subtitle>
        <v-card-text>
          <div class="text-h3 text-primary font-weight-bold mb-2">{{ activeBenefitsCount }}</div>
          <div class="text-caption text-medium-emphasis">
            Пособия, где <code>start_date &le; сегодня &le; end_date</code>
          </div>
          <v-list v-if="activeBenefits.length" density="compact" class="mt-2">
            <v-list-item
              v-for="b in activeBenefits"
              :key="b.id"
              :title="`Соискатель #${b.seeker} — ${b.amount} ₽`"
              :subtitle="`${b.start_date} .. ${b.end_date}`"
            />
          </v-list>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" md="4">
      <v-card class="h-100">
        <v-card-subtitle class="pt-3">Запрос 5 • Вакансии с ВО и ЗП 5 000 – 60 000 ₽</v-card-subtitle>
        <v-card-text>
          <div class="text-h3 text-secondary font-weight-bold mb-2">{{ higherEduCount }}</div>
          <div class="text-caption text-medium-emphasis">
            Вакансии с <code>required_education = 3</code> (Высшее)
          </div>
          <v-list v-if="higherEduVacancies.length" density="compact" class="mt-2">
            <v-list-item
              v-for="v in higherEduVacancies"
              :key="v.id"
              :title="`${v.title} (${v.employer_name})`"
              :subtitle="`Зарплата: ${v.salary} ₽ • ${v.is_open ? 'Открыта' : 'Закрыта'}`"
            />
          </v-list>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" md="4">
      <v-card class="h-100">
        <v-card-subtitle class="pt-3">Запрос 1 • Профессии соискателей без вакансий</v-card-subtitle>
        <v-card-text>
          <div class="text-h3 text-amber-darken-3 font-weight-bold mb-2">{{ unmatchedProfessions.length }}</div>
          <div class="text-caption text-medium-emphasis mb-2">
            Есть у соискателей, но отсутствуют в таблице «Вакансии»
          </div>
          <div class="d-flex flex-wrap ga-1">
            <v-chip
              v-for="p in unmatchedProfessions"
              :key="p.id"
              color="amber-darken-3"
              variant="tonal"
              size="small"
            >
              {{ p.title }}
            </v-chip>
            <span v-if="!unmatchedProfessions.length" class="text-body-2 text-medium-emphasis">
              Все профессии востребованы в вакансиях
            </span>
          </div>
        </v-card-text>
      </v-card>
    </v-col>

    <!-- Запрос 3: Дни с момента подачи открытых вакансий -->
    <v-col cols="12" md="6">
      <v-card class="h-100">
        <v-card-title class="text-subtitle-1">
          Запрос 3 • Количество дней с момента подачи открытых вакансий ({{ openVacanciesDays.length }})
        </v-card-title>
        <v-data-table
          :headers="daysHeaders"
          :items="openVacanciesDays"
          density="compact"
          :items-per-page="5"
        >
          <template #item.days_open="{ item }">
            <v-chip size="small" color="info" variant="tonal">{{ item.days_open }} дн.</v-chip>
          </template>
        </v-data-table>
      </v-card>
    </v-col>

    <!-- Запрос 2: Все возможные варианты открытых вакансий для соискателей -->
    <v-col cols="12" md="6">
      <v-card class="h-100">
        <v-card-title class="d-flex align-center text-subtitle-1">
          <span>Запрос 2 • Подбор открытых вакансий для соискателей</span>
          <v-spacer />
          <v-chip size="small" color="primary">Всего пар: {{ totalMatches }}</v-chip>
        </v-card-title>
        <v-card-text>
          <v-expansion-panels variant="accordion">
            <v-expansion-panel v-for="m in vacancyMatches" :key="m.seeker_id">
              <v-expansion-panel-title>
                <span>{{ m.seeker_name }}</span>
                <v-spacer />
                <v-chip
                  size="x-small"
                  :color="m.matching_vacancies_count > 0 ? 'success' : 'grey'"
                  class="mr-2"
                >
                  Подходит: {{ m.matching_vacancies_count }}
                </v-chip>
              </v-expansion-panel-title>
              <v-expansion-panel-text>
                <v-list v-if="m.matching_vacancies.length" density="compact">
                  <v-list-item
                    v-for="vac in m.matching_vacancies"
                    :key="vac.id"
                    :title="`${vac.title} — ${vac.salary} ₽`"
                    :subtitle="`Образование: ${vac.required_education_display} • Стаж: ${vac.required_experience} л. • Разряд: ${vac.required_rank ?? 'не треб.'}`"
                  />
                </v-list>
                <div v-else class="text-caption text-medium-emphasis">
                  Нет подходящих открытых вакансий.
                </div>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </v-card-text>
      </v-card>
    </v-col>

    <!-- Запрос 6: Отчёт по предприятиям -->
    <v-col cols="12">
      <v-card>
        <v-card-title class="d-flex align-center">
          <span>Отчёт • Открытые вакансии по каждому предприятию</span>
          <v-spacer />
          <v-chip color="primary" size="small">Предприятий: {{ employersCount }}</v-chip>
        </v-card-title>
        <v-card-text>
          <v-expansion-panels variant="accordion">
            <v-expansion-panel v-for="rep in employerReport" :key="rep.employer_id">
              <v-expansion-panel-title>
                <strong>{{ rep.employer_name }}</strong>
                <v-spacer />
                <v-chip
                  size="small"
                  :color="rep.open_vacancies_count > 0 ? 'primary' : 'grey'"
                  variant="tonal"
                  class="mr-2"
                >
                  Открытых вакансий: {{ rep.open_vacancies_count }}
                </v-chip>
              </v-expansion-panel-title>
              <v-expansion-panel-text>
                <v-table v-if="rep.open_vacancies.length" density="compact">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Вакансия</th>
                      <th>Требуемые профессии</th>
                      <th>Образование</th>
                      <th>Зарплата</th>
                      <th>Дата подачи</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="vac in rep.open_vacancies" :key="vac.id">
                      <td>{{ vac.id }}</td>
                      <td>{{ vac.title }}</td>
                      <td>{{ vac.professions?.map((p) => p.title).join(', ') || '—' }}</td>
                      <td>{{ vac.required_education_display }}</td>
                      <td>{{ vac.salary }} ₽</td>
                      <td>{{ vac.submitted_at }}</td>
                    </tr>
                  </tbody>
                </v-table>
                <div v-else class="text-body-2 text-medium-emphasis">
                  Открытых вакансий нет.
                </div>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import api, { extractErrorMessage } from '@/api/client'

const daysHeaders = [
  { title: 'ID', key: 'vacancy_id', width: '60px' },
  { title: 'Вакансия', key: 'title' },
  { title: 'Предприятие', key: 'employer' },
  { title: 'Дата подачи', key: 'submitted_at' },
  { title: 'Открыта', key: 'days_open' },
]

const loading = ref(false)
const pageError = ref('')
const asOfDate = ref('')
const activeBenefitsCount = ref(0)
const activeBenefits = ref([])
const higherEduCount = ref(0)
const higherEduVacancies = ref([])
const unmatchedProfessions = ref([])
const openVacanciesDays = ref([])
const totalMatches = ref(0)
const vacancyMatches = ref([])
const employersCount = ref(0)
const employerReport = ref([])

async function loadAll() {
  loading.value = true
  pageError.value = ''
  try {
    const [uRes, mRes, dRes, bRes, hRes, rRes] = await Promise.all([
      api.get('/api/analytics/unmatched-professions/'),
      api.get('/api/analytics/vacancy-matches/'),
      api.get('/api/analytics/open-vacancies-days/'),
      api.get('/api/analytics/active-benefits-count/'),
      api.get('/api/analytics/higher-edu-salary-vacancies/'),
      api.get('/api/analytics/employer-open-vacancies-report/'),
    ])

    unmatchedProfessions.value = uRes.data.professions || []
    totalMatches.value = mRes.data.total_matches ?? 0
    vacancyMatches.value = mRes.data.results || []
    openVacanciesDays.value = dRes.data.vacancies || []
    asOfDate.value = bRes.data.as_of_date || new Date().toISOString().slice(0, 10)
    activeBenefitsCount.value = bRes.data.active_benefits_count ?? 0
    activeBenefits.value = bRes.data.benefits || []
    higherEduCount.value = hRes.data.count ?? 0
    higherEduVacancies.value = hRes.data.vacancies || []
    employersCount.value = rRes.data.employers_count ?? 0
    employerReport.value = rRes.data.report || []
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}

onMounted(loadAll)
</script>
