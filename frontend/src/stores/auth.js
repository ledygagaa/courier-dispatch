import { defineStore } from 'pinia'
import axios from 'axios'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('access_token'),
    errors: null
  }),
  
  getters: {
    isAuthenticated: (state) => !!state.token,
    userRole: (state) => state.user?.role,
    userName: (state) => state.user?.username || ''
  },
  
  actions: {
    async login(username, password) {
      try {
        const response = await axios.post('http://127.0.0.1:8000/api/auth/login/', { 
          username, 
          password 
        })
        
        this.token = response.data.access
        this.user = response.data.user
        localStorage.setItem('access_token', response.data.access)
        axios.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
        this.errors = null
        return { success: true }
      } catch (error) {
        this.errors = 'Ошибка входа. Проверьте логин и пароль'
        return { success: false }
      }
    },
    
    async register(data) {
      try {
        const response = await axios.post('http://127.0.0.1:8000/api/register/', data)
        this.errors = null
        return { success: true }
      } catch (error) {
        this.errors = 'Ошибка регистрации. Проверьте введенные данные'
        return { success: false }
      }
    },
    
    // Новый метод: регистрация + автоматический вход
    async registerAndLogin(data) {
      try {
        // 1. Регистрируем пользователя
        await this.register(data)
        
        // 2. Автоматически входим
        const loginResult = await this.login(data.username, data.password)
        
        if (loginResult.success) {
          return { success: true }
        } else {
          return { success: false, error: 'Регистрация успешна, но не удалось войти' }
        }
      } catch (error) {
        this.errors = 'Ошибка регистрации. Проверьте введенные данные'
        return { success: false }
      }
    },
    
    logout() {
      this.user = null
      this.token = null
      localStorage.removeItem('access_token')
      delete axios.defaults.headers.common['Authorization']
    }
  }
})