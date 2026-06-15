<template>
  <div class="login-container">
    <div class="login-card-wrapper">
      <div class="logo-section">
        <div class="logo-icon">🚚</div>
        <h1>CourierDispatch</h1>
        <p class="subtitle">Система управления доставкой</p>
      </div>
      
      <el-card class="login-card" shadow="always">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="Вход" name="login">
            <el-form :model="loginForm" label-width="100px">
              <el-form-item label="Логин">
                <el-input v-model="loginForm.username" placeholder="Введите логин" prefix-icon="User" />
              </el-form-item>
              <el-form-item label="Пароль">
                <el-input v-model="loginForm.password" type="password" placeholder="Введите пароль" prefix-icon="Lock" show-password />
              </el-form-item>
              <div v-if="loginError" class="error-alert">
                <el-icon><Warning /></el-icon>
                <span>{{ loginError }}</span>
              </div>
              <el-form-item>
                <el-button type="primary" style="width: 100%" @click="handleLogin" :loading="loading" size="large">Войти</el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
          
          <el-tab-pane label="Регистрация" name="register">
            <el-form :model="registerForm" label-width="120px">
              <el-form-item label="Логин">
                <el-input v-model="registerForm.username" placeholder="Придумайте логин" />
              </el-form-item>
              <el-form-item label="Пароль">
                <el-input v-model="registerForm.password" type="password" placeholder="Минимум 8 символов" show-password />
              </el-form-item>
              <el-form-item label="Повтор пароля">
                <el-input v-model="registerForm.password_confirm" type="password" placeholder="Повторите пароль" show-password />
              </el-form-item>
              <el-form-item label="Роль">
                <el-select v-model="registerForm.role" style="width: 100%">
                  <el-option label="Клиент (создавать заказы)" value="client" />
                  <el-option label="Курьер (выполнять заказы)" value="courier" />
                </el-select>
              </el-form-item>
              <div v-if="authStore.errors" class="error-alert">
                <el-icon><Warning /></el-icon>
                <span>{{ authStore.errors }}</span>
              </div>
              <el-form-item>
                <el-button type="success" style="width: 100%" @click="handleRegister" :loading="loading" size="large">Зарегистрироваться</el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const activeTab = ref('login')
const loading = ref(false)
const loginError = ref('')

const loginForm = reactive({ username: '', password: '' })
const registerForm = reactive({ 
  username: '', password: '', password_confirm: '', role: 'client' 
})

const handleLogin = async () => {
  if (!loginForm.username || !loginForm.password) {
    loginError.value = 'Заполните все поля'
    return
  }
  
  loading.value = true
  loginError.value = ''
  const res = await authStore.login(loginForm.username, loginForm.password)
  loading.value = false
  
  if (res.success) {
    ElMessage.success('Добро пожаловать!')
    router.push('/dashboard')
  } else {
    loginError.value = authStore.errors
  }
}

const handleRegister = async () => {
  if (!registerForm.username || !registerForm.password || !registerForm.password_confirm) {
    authStore.errors = 'Заполните все обязательные поля'
    return
  }
  
  if (registerForm.password !== registerForm.password_confirm) {
    authStore.errors = 'Пароли не совпадают'
    return
  }
  
  if (registerForm.password.length < 8) {
    authStore.errors = 'Пароль должен содержать минимум 8 символов'
    return
  }
  
  loading.value = true
  
  // Используем новый метод registerAndLogin
  const res = await authStore.registerAndLogin(registerForm)
  loading.value = false
  
  if (res.success) {
    ElMessage.success('Регистрация успешна! Добро пожаловать!')
    router.push('/dashboard')
  } else {
    ElMessage.error(res.error || 'Ошибка регистрации')
  }
}
  
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.login-card-wrapper {
  width: 100%;
  max-width: 450px;
}

.logo-section {
  text-align: center;
  margin-bottom: 30px;
  color: white;
}

.logo-icon {
  font-size: 80px;
  margin-bottom: 15px;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-20px); }
  60% { transform: translateY(-10px); }
}

.logo-section h1 {
  font-size: 36px;
  margin: 0 0 10px 0;
  font-weight: 700;
}

.subtitle {
  font-size: 16px;
  opacity: 0.9;
  margin: 0;
}

.login-card {
  border-radius: 15px;
}

.error-alert {
  background: #fef0f0;
  border: 1px solid #fde2e2;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 10px;
  color: #f56c6c;
  font-size: 14px;
}

.error-alert .el-icon {
  font-size: 18px;
}
</style>