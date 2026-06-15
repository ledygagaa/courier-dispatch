<template>
  <div class="dashboard">
    <el-header class="header">
      <div class="header-left">
        <div class="logo"> CourierDispatch</div>
      </div>
      <div class="user-info">
        <el-tag :type="getRoleTag(authStore.userRole)" size="large">
          {{ getRoleName(authStore.userRole) }}
        </el-tag>
        <span class="username">{{ authStore.userName }}</span>
        <el-button type="danger" size="small" @click="logout">
          <el-icon><SwitchButton /></el-icon>
          Выйти
        </el-button>
      </div>
    </el-header>
    
    <el-container class="main-container">
      <el-aside width="220px" class="sidebar">
        <el-menu :default-active="activeMenu" router class="sidebar-menu">
          <el-menu-item index="/dashboard">
            <el-icon><Home /></el-icon>
            <span>Главная</span>
          </el-menu-item>
          <el-menu-item index="/orders">
            <el-icon><List /></el-icon>
            <span>Заказы</span>
          </el-menu-item>
          <el-menu-item index="/couriers" v-if="authStore.userRole === 'admin' || authStore.userRole === 'dispatcher'">
            <el-icon><Van /></el-icon>
            <span>Курьеры</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <el-main class="content">
        <el-row :gutter="20">
          <el-col :span="6" v-for="stat in statistics" :key="stat.label">
            <el-card class="stat-card" shadow="hover">
              <div class="stat-content">
                <div class="stat-icon" :class="stat.color">
                  <el-icon :size="32"><component :is="stat.icon" /></el-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-value">{{ stat.value }}</div>
                  <div class="stat-label">{{ stat.label }}</div>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
        
        <el-card style="margin-top: 20px" shadow="always">
          <template #header>
            <div class="card-header">
              <h4>📦 Последние заказы</h4>
              <el-button type="primary" size="small" @click="$router.push('/orders')">
                Все заказы
              </el-button>
            </div>
          </template>
          <el-table :data="recentOrders" style="width: 100%" stripe>
            <el-table-column prop="order_number" label="№ заказа" width="150" />
            <el-table-column prop="status" label="Статус" width="140">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" effect="dark">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="pickup_address" label="Откуда" show-overflow-tooltip />
            <el-table-column prop="delivery_address" label="Куда" show-overflow-tooltip />
            <el-table-column prop="created_at" label="Создан" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { useAuthStore } from '../stores/auth'
import dayjs from 'dayjs'

const router = useRouter()
const authStore = useAuthStore()
const activeMenu = ref('/dashboard')
const statistics = ref([])
const recentOrders = ref([])

const fetchStatistics = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/orders/statistics/')
    statistics.value = [
      { label: 'Всего заказов', value: response.data.total, icon: 'List', color: 'blue' },
      { label: 'Ожидают', value: response.data.pending, icon: 'Clock', color: 'yellow' },
      { label: 'В пути', value: response.data.in_transit, icon: 'Van', color: 'orange' },
      { label: 'Доставлены', value: response.data.delivered, icon: 'SuccessFilled', color: 'green' }
    ]
  } catch (error) {
    console.error('Ошибка получения статистики:', error)
  }
}

const fetchRecentOrders = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:8000/api/orders/?ordering=-created_at')
    recentOrders.value = (response.data.results || response.data).slice(0, 5)
  } catch (error) {
    console.error('Ошибка получения заказов:', error)
  }
}

const getStatusType = (status) => {
  const types = {
    'pending': 'warning',
    'assigned': 'info',
    'in_transit': '',
    'delivered': 'success',
    'cancelled': 'danger'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    'pending': 'Ожидает',
    'assigned': 'Назначен',
    'in_transit': 'В пути',
    'delivered': 'Доставлен',
    'cancelled': 'Отменен'
  }
  return texts[status] || status
}

const getRoleName = (role) => {
  const names = {
    'admin': 'Администратор',
    'dispatcher': 'Диспетчер',
    'courier': 'Курьер',
    'client': 'Клиент'
  }
  return names[role] || role
}

const getRoleTag = (role) => {
  const types = {
    'admin': 'danger',
    'dispatcher': '',
    'courier': 'success',
    'client': 'primary'
  }
  return types[role] || 'info'
}

const formatDate = (date) => {
  return dayjs(date).format('DD.MM.YYYY HH:mm')
}

const logout = () => {
  authStore.logout()
  router.push('/')
}

onMounted(() => {
  fetchStatistics()
  fetchRecentOrders()
})
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  background: #f0f2f5;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.header-left .logo {
  font-size: 24px;
  font-weight: bold;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  font-weight: 500;
}

.main-container {
  height: calc(100vh - 60px);
}

.sidebar {
  background: white;
  border-right: 1px solid #e6e6e6;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.05);
}

.sidebar-menu {
  border-right: none;
}

.content {
  padding: 25px;
}

.stat-card {
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 65px;
  height: 65px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-icon.blue { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.stat-icon.yellow { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
.stat-icon.orange { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }
.stat-icon.green { background: linear-gradient(135deg, #30cfd0 0%, #330867 100%); }

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #333;
  line-height: 1;
}

.stat-label {
  color: #999;
  font-size: 14px;
  margin-top: 5px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h4 {
  margin: 0;
  font-size: 18px;
}
</style>