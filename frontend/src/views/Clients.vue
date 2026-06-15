<template>
  <div>
    <el-header class="header">
      <h3>👥 Клиенты</h3>
      <el-button @click="$router.push('/dashboard')">
        <el-icon><Back /></el-icon>
        Назад
      </el-button>
    </el-header>
    <el-main>
      <el-card shadow="always">
        <el-table :data="clients" stripe>
          <el-table-column prop="user.username" label="Логин" />
          <el-table-column prop="user.first_name" label="Имя" />
          <el-table-column prop="user.last_name" label="Фамилия" />
          <el-table-column prop="user.email" label="Email" />
          <el-table-column prop="user.phone" label="Телефон" />
        </el-table>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const clients = ref([])

const fetchClients = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/clients/')
    clients.value = response.data
  } catch (error) {
    console.error('Ошибка загрузки клиентов:', error)
  }
}

onMounted(() => {
  fetchClients()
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