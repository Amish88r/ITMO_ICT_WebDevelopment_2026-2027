<template>
  <div>
    <h1>Портал информации о воинах в онлайн РПГ</h1>
    <button class="btn" @click="fetchWarriors">Получить список воинов</button>
    <warrior-form @created="addLocalWarrior" />
    <warrior-list :warriors="warriors" />
  </div>
</template>

<script>
import axios from 'axios'
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'

export default {
  name: 'WarriorsView',
  components: {
    WarriorForm,
    WarriorList,
  },
  data() {
    return {
      warriors: [],
    }
  },
  mounted() {
    this.fetchWarriors()
  },
  methods: {
    async fetchWarriors() {
      const url = import.meta.env.VITE_WARRIORS_LIST_URL || 'http://127.0.0.1:8000/war/warriors/'
      try {
        const response = await axios.get(url)
        this.warriors = response.data.Warriors || response.data.results || response.data
      } catch {
        console.warn('Сервер воинов не запущен, отображается пустой список')
      }
    },
    addLocalWarrior(w) {
      this.warriors.push(w)
    },
  },
}
</script>

<style scoped>
.btn {
  padding: 8px 16px;
  background: #00897b;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}
</style>
