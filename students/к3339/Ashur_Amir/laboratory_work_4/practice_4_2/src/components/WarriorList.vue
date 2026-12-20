<template>
  <div>
    <div v-for="warrior in warriors" :key="warrior.id || warrior.name" class="warrior">
      <div><strong>Имя:</strong> {{ warrior.name }}</div>
      <div><strong>Раса:</strong> {{ warrior.race }}</div>
      <div v-if="warrior.level !== undefined"><strong>Уровень:</strong> {{ warrior.level }}</div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'WarriorList',
  props: {
    warriors: {
      type: Array,
      required: true,
    },
  },
}
</script>

<style scoped>
.warrior {
  background: #fff;
  border: 1px solid #d0d7de;
  border-radius: 8px;
  padding: 12px 16px;
  margin-top: 10px;
}
</style>
