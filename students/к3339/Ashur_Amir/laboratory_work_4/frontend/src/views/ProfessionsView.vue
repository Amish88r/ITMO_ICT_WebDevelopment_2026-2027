<template>
  <v-card>
    <v-card-title class="d-flex align-center flex-wrap ga-2">
      <span>Справочник профессий</span>
      <v-spacer />
      <v-text-field
        v-model="search"
        prepend-inner-icon="mdi-magnify"
        label="Поиск профессии"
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
        <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(item)" />
        <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="remove(item.id)" />
      </template>
    </v-data-table>

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>{{ edited.id ? 'Редактировать профессию' : 'Новая профессия' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-text-field
            v-model="edited.title"
            label="Название профессии"
            variant="outlined"
            density="comfortable"
            required
          />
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
  { title: 'ID', key: 'id', width: '80px' },
  { title: 'Название профессии', key: 'title' },
  { title: 'Действия', key: 'actions', sortable: false, width: '120px' },
]

const items = ref([])
const search = ref('')
const loading = ref(false)
const saving = ref(false)
const dialog = ref(false)
const pageError = ref('')
const formError = ref('')
const edited = reactive({ id: null, title: '' })

async function load() {
  loading.value = true
  try {
    const { data } = await api.get('/api/professions/')
    items.value = data.results || data
  } catch (err) {
    pageError.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function openDialog(item = null) {
  formError.value = ''
  edited.id = item?.id || null
  edited.title = item?.title || ''
  dialog.value = true
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    if (edited.id) {
      await api.put(`/api/professions/${edited.id}/`, { title: edited.title })
    } else {
      await api.post('/api/professions/', { title: edited.title })
    }
    dialog.value = false
    await load()
  } catch (err) {
    formError.value = extractErrorMessage(err, 'Не удалось сохранить профессию.')
  } finally {
    saving.value = false
  }
}

async function remove(id) {
  pageError.value = ''
  try {
    await api.delete(`/api/professions/${id}/`)
    await load()
  } catch (err) {
    pageError.value = extractErrorMessage(
      err,
      'Невозможно удалить профессию, так как она используется соискателями, вакансиями или курсами.',
    )
  }
}

onMounted(load)
</script>
