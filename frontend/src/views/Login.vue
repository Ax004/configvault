<template>
  <div class="login-wrapper">
    <div class="login-card">
      <div class="login-brand">
        <div class="login-brand-icon">
          <img 
            v-if="systemSettings.system_icon" 
            :src="systemSettings.system_icon" 
            alt="系统图标"
            class="brand-icon-img"
          >
          <svg v-else viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" class="brand-icon-default">
            <rect width="32" height="32" rx="6" fill="#c9a962"/>
            <path d="M8 11.5C8 10.6716 8.67157 10 9.5 10H13.5C14.3284 10 15 10.6716 15 11.5V22.5C15 23.3284 14.3284 24 13.5 24H9.5C8.67157 24 8 23.3284 8 22.5V11.5Z" fill="#fff"/>
            <path d="M16 8.5C16 7.67157 16.6716 7 17.5 7H22.5C23.3284 7 24 7.67157 24 8.5V22.5C24 23.3284 23.3284 24 22.5 24H17.5C16.6716 24 16 23.3284 16 22.5V8.5Z" fill="#fff" fill-opacity="0.6"/>
            <rect x="9" y="14" width="6" height="1.5" rx="0.75" fill="#c9a962"/>
            <rect x="17" y="10" width="6" height="1.5" rx="0.75" fill="#c9a962"/>
            <rect x="9" y="17" width="6" height="1.5" rx="0.75" fill="#c9a962"/>
            <rect x="17" y="13" width="6" height="1.5" rx="0.75" fill="#c9a962"/>
            <rect x="17" y="16" width="6" height="1.5" rx="0.75" fill="#c9a962"/>
          </svg>
        </div>
        <h1 class="login-brand-title">{{ systemSettings.system_name || 'ConfigVault' }}</h1>
      </div>
      
      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-item">
          <label class="form-label">用户名</label>
          <div class="input-wrapper">
            <span class="input-icon">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M20 21V19C20 17.9391 19.5786 16.9217 18.8284 16.1716C18.0783 15.4214 17.0609 15 16 15H8C6.93913 15 5.92172 15.4214 5.17157 16.1716C4.42143 16.9217 4 17.9391 4 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <circle cx="12" cy="7" r="4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </span>
            <input 
              v-model="username" 
              type="text" 
              class="form-input"
              placeholder="请输入用户名"
              autocomplete="username"
            >
          </div>
        </div>
        
        <div class="form-item">
          <label class="form-label">密码</label>
          <div class="input-wrapper">
            <span class="input-icon">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="3" y="11" width="18" height="11" rx="2" stroke="currentColor" stroke-width="2"/>
                <path d="M7 11V7C7 4.23858 9.23858 2 12 2C14.7614 2 17 4.23858 17 7V11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </span>
            <input 
              v-model="password" 
              :type="showPassword ? 'text' : 'password'" 
              class="form-input"
              placeholder="请输入密码"
              autocomplete="current-password"
            >
            <button type="button" class="password-toggle" @click="showPassword = !showPassword">
              <svg v-if="!showPassword" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M1 12C1 12 5 4 12 4C19 4 23 12 23 12C23 12 19 20 12 20C5 20 1 12 1 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2"/>
              </svg>
              <svg v-else viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M17.94 17.94C16.2306 19.243 14.1491 19.9649 12 20C5 20 1 12 1 12C2.24389 9.68192 3.96914 7.65663 6.06 6.06M9.9 4.24C10.5883 4.0789 11.2931 3.99836 12 4C19 4 23 12 23 12C22.393 13.1356 21.6691 14.2048 20.84 15.19M14.12 14.12C13.8454 14.4148 13.5141 14.6512 13.1462 14.8151C12.7782 14.9791 12.3809 15.0673 11.9781 15.0744C11.5753 15.0815 11.1752 15.0074 10.8016 14.8565C10.4281 14.7056 10.0887 14.4811 9.80385 14.1962C9.51897 13.9113 9.29439 13.572 9.14351 13.1984C8.99262 12.8249 8.91853 12.4247 8.92563 12.0219C8.93274 11.6191 9.02091 11.2218 9.18488 10.8538C9.34884 10.4859 9.58525 10.1546 9.88 9.88" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <line x1="1" y1="1" x2="23" y2="23" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
          </div>
        </div>
        
        <button type="submit" class="submit-button" :disabled="loading">
          <span v-if="!loading" class="button-text">登 录</span>
          <span v-else class="button-loader"></span>
        </button>
      </form>
    </div>
    
    <!-- 消息提示 -->
    <Transition name="toast">
      <div v-if="message" :class="['toast', messageType]">
        <div class="toast-icon">
          <svg v-if="messageType === 'success'" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <polyline points="22,4 12,14.01 9,11.01" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <svg v-else viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <line x1="12" y1="8" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="12" y1="16" x2="12.01" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <span class="toast-text">{{ message }}</span>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../utils/api'

const router = useRouter()

const username = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const message = ref('')
const messageType = ref('success')

const systemSettings = reactive({
  system_name: 'ConfigVault',
  system_icon: ''
})

const showMessage = (msg, type = 'success') => {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    message.value = ''
  }, 3000)
}

onMounted(() => {
  const errorMsg = sessionStorage.getItem('loginError')
  if (errorMsg) {
    showMessage(errorMsg, 'error')
    sessionStorage.removeItem('loginError')
  }
  
  loadSystemSettings()
})

const loadSystemSettings = async () => {
  try {
    const response = await api.get('/settings/')
    const data = response.data
    const name = data.system_name || 'ConfigVault'
    systemSettings.system_name = name
    systemSettings.system_icon = data.system_icon || ''
    document.title = name
    // 同步更新标签页图标
    const favicon = document.getElementById('favicon')
    if (favicon && data.system_icon) {
      favicon.href = data.system_icon
    }
  } catch (error) {
    console.error('加载系统设置失败:', error)
  }
}

const handleLogin = async () => {
  if (!username.value || !password.value) {
    showMessage('请输入用户名和密码', 'error')
    return
  }
  
  loading.value = true
  try {
    const formData = new FormData()
    formData.append('username', username.value)
    formData.append('password', password.value)
    
    const response = await api.post('/token', formData)
    
    localStorage.setItem('token', response.data.access_token)
    localStorage.setItem('username', username.value)
    showMessage('登录成功', 'success')
    router.push('/devices')
  } catch (error) {
    console.error('登录失败:', error)
    if (error.response && error.response.data && error.response.data.detail) {
      showMessage(error.response.data.detail, 'error')
    } else {
      showMessage('登录失败，请检查用户名或密码', 'error')
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: ghostwhite;
  padding: 20px;
  position: relative;
  overflow: hidden;
}

.login-wrapper::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(circle at 30% 20%, rgba(201, 169, 98, 0.12) 0%, transparent 50%),
    radial-gradient(circle at 70% 80%, rgba(201, 169, 98, 0.08) 0%, transparent 40%);
}

.login-card {
  width: 100%;
  max-width: 420px;
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
  padding: 48px 40px;
  position: relative;
  z-index: 1;
}

.login-brand {
  text-align: center;
  margin-bottom: 36px;
}

.login-brand-icon {
  width: 64px;
  height: 64px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
}

.brand-icon-img,
.brand-icon-default {
  width: 48px;
  height: 48px;
}

.brand-icon-img {
  object-fit: contain;
}

.login-brand-title {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 8px 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.login-brand-tagline {
  font-size: 14px;
  color: #6b6b6b;
  margin: 0;
}

.form-header {
  margin-bottom: 32px;
}

.form-title {
  font-size: 28px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.form-subtitle {
  font-size: 15px;
  color: #6b6b6b;
  margin: 0;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #1a1a1a;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 16px;
  width: 20px;
  height: 20px;
  color: #999;
  pointer-events: none;
  transition: color 0.3s ease;
}

.input-wrapper:focus-within .input-icon {
  color: #c9a962;
}

.form-input {
  width: 100%;
  padding: 14px 48px 14px 48px;
  font-size: 15px;
  color: #1a1a1a;
  background: #fff;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  outline: none;
  transition: all 0.3s ease;
  box-sizing: border-box;
}

.form-input::placeholder {
  color: #999;
}

.form-input:focus {
  border-color: #c9a962;
  box-shadow: 0 0 0 3px rgba(201, 169, 98, 0.1);
}

.form-input::-ms-reveal {
  display: none;
}

.form-input::-webkit-credentials-auto-fill-button {
  display: none;
}

.password-toggle {
  position: absolute;
  right: 16px;
  width: 20px;
  height: 20px;
  background: none;
  border: none;
  color: #999;
  cursor: pointer;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 0.3s ease;
}

.password-toggle:hover {
  color: #6b6b6b;
}

.submit-button {
  width: 100%;
  padding: 14px 24px;
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #c9a962 0%, #d4bc7a 100%);
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.submit-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(201, 169, 98, 0.3);
}

.submit-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.button-loader {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Toast Styles */
.toast {
  position: fixed;
  top: 24px;
  left: 50%;
  transform: translateX(-50%);
  padding: 14px 20px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  z-index: 2000;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
}

.toast.success {
  background: #5c8d6d;
  color: #fff;
}

.toast.error {
  background: #b85c5c;
  color: #fff;
}

.toast-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.toast-icon svg {
  width: 100%;
  height: 100%;
}

/* Transitions */
.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(-20px);
}

/* Responsive */
@media (max-width: 480px) {
  .login-card {
    padding: 36px 24px;
  }
  
  .login-brand-icon {
    width: 56px;
    height: 56px;
  }
  
  .login-brand-icon svg {
    width: 32px;
    height: 32px;
  }
  
  .login-brand-title {
    font-size: 24px;
  }
  
  .form-title {
    font-size: 24px;
  }
  
  .form-input {
    padding: 12px 42px 12px 42px;
  }
  
  .submit-button {
    padding: 12px 24px;
  }
}
</style>
