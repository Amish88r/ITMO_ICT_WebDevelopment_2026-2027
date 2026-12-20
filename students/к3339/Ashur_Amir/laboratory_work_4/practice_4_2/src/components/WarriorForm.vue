<template>
  <form class="form" @submit.prevent="createWarrior">
    <h2>Создание воина</h2>
    <input v-model="warrior.name" class="input" type="text" placeholder="Имя" required />
    <select v-model="warrior.race" class="input">
      <option value="s">Студент (s)</option>
      <option value="d">Разработчик (d)</option>
      <option value="t">Тимлид (t)</option>
    </select>
    <button class="btn" type="submit">Создать</button>
  </form>
</template>

<script>
import axios from 'axios'

export default {
  name: 'WarriorForm',
  emits: ['created'],
  data() {
    return {
      warrior: {
        name: '',
        race: 'd',
      },
    }
  },
  methods: {
    async createWarrior() {
      const apiUrl = import.meta.env.VITE_WARRIORS_CREATE_URL || 'http://62.109.28.95:8890/warrior/create/'
      try {
        await axios.post(apiUrl, {
          name: this.warrior.name,
          race: this.warrior.race,
        })
      } catch {
        // Если учебный сервер недоступен, добавляем локально для демонстрации связки компонентов
      }
      this.$emit('created', { ...this.warrior, id: Date.now() })
      this.warrior.name = ''
    },
  },
}
</script>

<style scoped>
.form {
  background: #fff;
  border: 1px solid #d0d7de;
  border-radius: 8px;
  padding: 16px;
  margin: 16px 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.input {
  padding: 8px 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
}
.btn {
  align-self: flex-start;
  padding: 8px 16px;
  background: #1565c0;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}
</style>
