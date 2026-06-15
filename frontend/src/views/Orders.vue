<template>
  <div class="orders-page">
    <el-header class="header">
      <h3>📦 Управление заказами</h3>
      <div class="header-actions">
        <el-button 
          type="primary" 
          @click="showCreateDialog = true" 
          v-if="authStore.userRole === 'client' || authStore.userRole === 'admin' || authStore.userRole === 'dispatcher'"
        >
          <el-icon><Plus /></el-icon>
          Создать заказ
        </el-button>
        <el-button @click="$router.push('/dashboard')">
          <el-icon><Back /></el-icon>
          Назад
        </el-button>
      </div>
    </el-header>
    
    <el-main>
      <el-card class="filter-card">
        <el-input
          v-model="searchQuery"
          placeholder="Поиск по номеру заказа..."
          prefix-icon="Search"
          clearable
          style="max-width: 400px"
        />
      </el-card>
      
      <el-card>
        <el-table :data="filteredOrders" style="width: 100%" v-loading="loading" stripe>
          <el-table-column prop="order_number" label="№ заказа" width="150" />
          <el-table-column prop="status" label="Статус" width="130">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" effect="dark">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="Откуда забрать" min-width="200">
            <template #default="{ row }">
              <div class="address-info">
                <div>{{ row.pickup_address }}</div>
                <div class="contact">📞 {{ row.pickup_contact }}: {{ row.pickup_phone }}</div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="Куда доставить" min-width="200">
            <template #default="{ row }">
              <div class="address-info">
                <div>{{ row.delivery_address }}</div>
                <div class="contact"> {{ row.delivery_contact }}: {{ row.delivery_phone }}</div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="Действия" width="200" fixed="right">
            <template #default="{ row }">
              <div class="action-buttons">
                <el-button 
                  v-if="authStore.userRole === 'courier' && row.status === 'pending'"
                  type="success" 
                  size="small" 
                  @click="takeOrder(row)"
                >
                  ✅ Взять заказ
                </el-button>
                
                <el-button 
                  v-if="authStore.userRole === 'courier' && row.courier && row.courier.user.id === authStore.user.id && row.status !== 'delivered'"
                  type="warning" 
                  size="small" 
                  @click="showStatusDialog(row)"
                >
                  🔄 Изменить статус
                </el-button>
                
                <el-button 
                  v-if="authStore.userRole === 'client' && row.status === 'pending'"
                  type="danger" 
                  size="small" 
                  @click="cancelOrder(row)"
                >
                  ❌ Отменить
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </el-main>
    
    <el-dialog v-model="showCreateDialog" title="Создание нового заказа" width="600px">
      <el-form :model="newOrder" label-width="140px">
        <el-divider content-position="left">📍 Откуда забрать</el-divider>
        <el-form-item label="Адрес" required>
          <el-input v-model="newOrder.pickup_address" type="textarea" :rows="2" placeholder="Город, улица, дом, квартира" />
        </el-form-item>
        <el-form-item label="Контактное лицо" required>
          <el-input v-model="newOrder.pickup_contact" placeholder="Имя" />
        </el-form-item>
        <el-form-item label="Телефон" required>
          <el-input v-model="newOrder.pickup_phone" placeholder="+7 (999) 999-99-99" />
        </el-form-item>
        
        <el-divider content-position="left">🏁 Куда доставить</el-divider>
        <el-form-item label="Адрес" required>
          <el-input v-model="newOrder.delivery_address" type="textarea" :rows="2" placeholder="Город, улица, дом, квартира" />
        </el-form-item>
        <el-form-item label="Контактное лицо" required>
          <el-input v-model="newOrder.delivery_contact" placeholder="Имя получателя" />
        </el-form-item>
        <el-form-item label="Телефон" required>
          <el-input v-model="newOrder.delivery_phone" placeholder="+7 (999) 999-99-99" />
        </el-form-item>
        
        <el-divider content-position="left">📦 Описание груза</el-divider>
        <el-form-item label="Вес (кг)">
          <el-input-number v-model="newOrder.weight" :min="0" :max="1000" :step="0.1" />
        </el-form-item>
        <el-form-item label="Описание">
          <el-input v-model="newOrder.description" type="textarea" :rows="2" placeholder="Что перевозим?" />
        </el-form-item>
        <el-form-item label="Особые указания">
          <el-input v-model="newOrder.special_instructions" type="textarea" :rows="2" placeholder="Домофон, этаж, комментарии" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">Отмена</el-button>
        <el-button type="primary" @click="createOrder" :loading="loading">Создать заказ</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="statusDialogVisible" title="Изменение статуса заказа" width="400px">
      <el-form label-width="120px">
        <el-form-item label="Новый статус">
          <el-select v-model="newStatus" style="width: 100%">
            <el-option label="Забран" value="picked_up" />
            <el-option label="В пути" value="in_transit" />
            <el-option label="Доставлен" value="delivered" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="statusDialogVisible = false">Отмена</el-button>
        <el-button type="primary" @click="updateStatus">Обновить статус</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '../stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'

const authStore = useAuthStore()
const orders = ref([])
const loading = ref(false)
const showCreateDialog = ref(false)
const statusDialogVisible = ref(false)
const searchQuery = ref('')
const selectedOrder = ref(null)
const newStatus = ref('')

const newOrder = ref({
  pickup_address: '',
  pickup_contact: '',
  pickup_phone: '',
  delivery_address: '',
  delivery_contact: '',
  delivery_phone: '',
  weight: null,
  description: '',
  special_instructions: ''
})

const filteredOrders = computed(() => {
  if (!searchQuery.value) return orders.value
  const query = searchQuery.value.toLowerCase()
  return orders.value.filter(order => 
    order.order_number.toLowerCase().includes(query)
  )
})

const fetchOrders = async () => {
  loading.value = true
  try {
    const res = await axios.get('http://127.0.0.1:8000/api/orders/')
    orders.value = res.data.results || res.data
  } catch (e) {
    ElMessage.error('Ошибка загрузки заказов')
  }
  loading.value = false
}

const createOrder = async () => {
  if (!newOrder.value.pickup_address || !newOrder.value.pickup_contact || 
      !newOrder.value.pickup_phone || !newOrder.value.delivery_address || 
      !newOrder.value.delivery_contact || !newOrder.value.delivery_phone) {
    ElMessage.warning('Заполните все обязательные поля')
    return
  }
  
  try {
    await axios.post('http://127.0.0.1:8000/api/orders/', newOrder.value)
    ElMessage.success('Заказ успешно создан!')
    showCreateDialog.value = false
    newOrder.value = {
      pickup_address: '',
      pickup_contact: '',
      pickup_phone: '',
      delivery_address: '',
      delivery_contact: '',
      delivery_phone: '',
      weight: null,
      description: '',
      special_instructions: ''
    }
    fetchOrders()
  } catch (e) {
    ElMessage.error('Ошибка создания заказа')
  }
}

const takeOrder = async (order) => {
  try {
    await ElMessageBox.confirm('Взять этот заказ в работу?', 'Подтверждение', {
      type: 'info'
    })
    await axios.post(`http://127.0.0.1:8000/api/orders/${order.id}/take_order/`)
    ElMessage.success('Заказ принят в работу')
    fetchOrders()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('Не удалось взять заказ')
  }
}

const showStatusDialog = (order) => {
  selectedOrder.value = order
  newStatus.value = ''
  statusDialogVisible.value = true
}

const updateStatus = async () => {
  if (!newStatus.value) {
    ElMessage.warning('Выберите статус')
    return
  }
  
  try {
    await axios.post(`http://127.0.0.1:8000/api/orders/${selectedOrder.value.id}/update_status/`, {
      status: newStatus.value
    })
    ElMessage.success('Статус обновлен')
    statusDialogVisible.value = false
    fetchOrders()
  } catch (e) {
    ElMessage.error('Ошибка обновления статуса')
  }
}

const cancelOrder = async (order) => {
  try {
    await ElMessageBox.confirm('Отменить этот заказ?', 'Подтверждение', {
      type: 'warning'
    })
    await axios.post(`http://127.0.0.1:8000/api/orders/${order.id}/update_status/`, {
      status: 'cancelled'
    })
    ElMessage.success('Заказ отменен')
    fetchOrders()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('Ошибка отмены заказа')
  }
}

const getStatusType = (status) => {
  const types = {
    'pending': 'warning',
    'assigned': 'info',
    'picked_up': '',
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
    'picked_up': 'Забран',
    'in_transit': 'В пути',
    'delivered': 'Доставлен',
    'cancelled': 'Отменен'
  }
  return texts[status] || status
}

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.orders-page {
  min-height: 100vh;
  background: #f5f7fa;
}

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

.header-actions {
  display: flex;
  gap: 10px;
}

:deep(.el-main) {
  padding: 25px;
}

.filter-card {
  margin-bottom: 20px;
}

.address-info {
  font-size: 13px;
}

.address-info .contact {
  margin-top: 5px;
  color: #909399;
  font-size: 12px;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

:deep(.el-divider__text) {
  background-color: white;
  padding: 0 10px;
  font-weight: bold;
  color: #667eea;
}
</style>