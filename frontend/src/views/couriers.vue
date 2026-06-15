<template>
  <div>
    <el-header class="header">
      <h3>🚚 Курьеры</h3>
      <el-button @click="$router.push('/dashboard')">
        <el-icon><Back /></el-icon>
        Назад
      </el-button>
    </el-header>
    <el-main>
      <el-card shadow="always">
        <el-empty v-if="!couriers.length" description="Нет доступных курьеров" />
        <el-table v-else :data="couriers" stripe>
          <el-table-column prop="user.username" label="Логин" />
          <el-table-column prop="user.first_name" label="Имя" />
          <el-table-column prop="user.last_name" label="Фамилия" />
          <el-table-column prop="vehicle_type" label="Транспорт" />
          <el-table-column prop="is_available" label="Статус" width="120">
            <template #default="{ row }">
              <el-tag :type="row.is_available ? 'success' : 'info'">
                {{ row.is_available ? '🟢 Свободен' : '🔴 Занят' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="rating" label="Рейтинг" width="100">
            <template #default="{ row }">
              <el-rate v-model="row.rating" disabled />
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const Couriers = ref([])

const fetchCouriers = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/couriers/')
    couriers.value = response.data
  } catch (error) {
    console.error('Ошибка загрузки курьеров:', error)
  }
}

onMounted(() => {
  fetchCouriers()
})
</script>

<style scoped>
.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
}

.header h3 {
  margin: 0;
}

:deep(.el-main) {
  padding: 25px;
}
</style>