<template>
  <div class="luxury-app">
    <div v-if="route.path === '/login'" class="login-page">
      <router-view />
    </div>
    <div v-else class="luxury-layout">
      <aside class="luxury-sidebar">
        <div class="luxury-sidebar-header">
          <div class="luxury-brand">
            <div class="luxury-brand-icon">
              <img 
                v-if="systemSettings.system_icon" 
                :src="systemSettings.system_icon" 
                alt="系统图标"
                class="brand-icon-img"
              >
              <svg v-else class="brand-icon-default" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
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
            <span class="luxury-brand-text">{{ systemSettings.system_name || 'ConfigVault' }}</span>
          </div>
        </div>
        <nav class="luxury-sidebar-menu">
          <router-link 
            v-for="item in navItems" 
            :key="item.path" 
            :to="item.path"
            class="luxury-sidebar-item"
            :class="{ 'luxury-sidebar-item-active': route.path === item.path }"
          >
            <span class="luxury-sidebar-item-icon">{{ item.icon }}</span>
            <span class="luxury-sidebar-item-text">{{ item.label }}</span>
            <span class="luxury-sidebar-item-indicator"></span>
          </router-link>
        </nav>
      </aside>
      <div class="luxury-main-container">
        <header class="luxury-content-header">
          <h1 class="luxury-content-title">{{ currentPageTitle }}</h1>
          <div class="user-dropdown-wrapper" @click="toggleDropdown">
            <div class="user-avatar">
              {{ userInitial }}
            </div>
            <span class="user-name">{{ username }}</span>
            <div v-if="showDropdown" class="user-dropdown" @click.stop>
              <div class="dropdown-header">
                <div class="dropdown-avatar">
                  {{ userInitial }}
                </div>
                <div class="dropdown-user-info">
                  <span class="dropdown-username">{{ username }}</span>
                  <span class="dropdown-role">{{ isAdmin ? '管理员' : '普通用户' }}</span>
                </div>
              </div>
              <div class="dropdown-divider"></div>
              <button v-if="isAdmin" class="dropdown-item" @click="goToUsers">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M17 21V19C17 17.9391 16.5786 16.9217 15.8284 16.1716C15.0783 15.4214 14.0609 15 13 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <circle cx="9" cy="7" r="4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M23 21V19C22.9993 18.1137 22.7044 17.2528 22.1614 16.5523C21.6184 15.8519 20.8581 15.3516 20 15.13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M16 3.13C16.8604 3.35031 17.623 3.85071 18.1676 4.55232C18.7122 5.25392 19.0078 6.11683 19.0078 7.005C19.0078 7.89318 18.7122 8.75608 18.1676 9.45769C17.623 10.1593 16.8604 10.6597 16 10.88" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                用户管理
              </button>
              <button class="dropdown-item" @click="openProfileDialog">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M11 4H4C3.46957 4 2.96086 4.21071 2.58579 4.58579C2.21071 4.96086 2 5.46957 2 6V20C2 20.5304 2.21071 21.0391 2.58579 21.4142C2.96086 21.7893 3.46957 22 4 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M18.5 2.50001C18.8978 2.10219 19.4374 1.87869 20 1.87869C20.5626 1.87869 21.1022 2.10219 21.5 2.50001C21.8978 2.89784 22.1213 3.4374 22.1213 4.00001C22.1213 4.56262 21.8978 5.10219 21.5 5.50001L12 15L8 16L9 12L18.5 2.50001Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                修改密码
              </button>
              <button class="dropdown-item dropdown-item-danger" @click="handleLogout">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M9 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <polyline points="16,17 21,12 16,7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <line x1="21" y1="12" x2="9" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                退出登录
              </button>
            </div>
          </div>
        </header>
        
        <!-- 修改密码对话框 -->
        <div v-if="showProfileDialog" class="dialog-overlay" @click="closeProfileDialog">
          <div class="dialog-card" @click.stop>
            <div class="dialog-header">
              <h2 class="dialog-title">修改密码</h2>
              <button class="dialog-close" @click="closeProfileDialog">×</button>
            </div>
            <div class="dialog-body">
              <div class="form-group">
                <label class="form-label">旧密码</label>
                <input v-model="profileForm.oldPassword" type="password" class="luxury-input" placeholder="请输入旧密码">
              </div>
              <div class="form-group">
                <label class="form-label">新密码</label>
                <input v-model="profileForm.password" type="password" class="luxury-input" placeholder="请输入新密码">
              </div>
              <div class="form-group">
                <label class="form-label">确认密码</label>
                <input v-model="profileForm.confirmPassword" type="password" class="luxury-input" placeholder="请再次输入新密码">
              </div>
            </div>
            <div class="dialog-footer">
              <button class="luxury-button luxury-button-ghost" @click="closeProfileDialog">取消</button>
              <button class="luxury-button luxury-button-accent" @click="saveProfile">保存</button>
            </div>
          </div>
        </div>
        
        <!-- 消息提示 -->
        <div v-if="profileMessage" :class="['message-toast', profileMessageType]">
          {{ profileMessage }}
        </div>
        
        <main class="luxury-content-body">
          <router-view v-slot="{ Component }">
            <transition name="luxury-fade" mode="out-in">
              <component :is="Component" />
            </transition>
          </router-view>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const isAdmin = ref(false)
const username = ref('')
const userChecked = ref(false)
const showDropdown = ref(false)
const showProfileDialog = ref(false)
const profileMessage = ref('')
const profileMessageType = ref('success')
const profileForm = reactive({
  username: '',
  email: '',
  oldPassword: '',
  password: '',
  confirmPassword: ''
})

const systemSettings = reactive({
  system_name: 'ConfigVault',
  system_icon: ''
})

const checkAdmin = async (force = false) => {
  if (userChecked.value && !force) return
  
  const token = localStorage.getItem('token')
  username.value = localStorage.getItem('username') || ''
  if (token) {
    try {
      const response = await fetch('/api/users/me', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      if (response.ok) {
        const user = await response.json()
        isAdmin.value = user.is_admin
        username.value = user.username
        userChecked.value = true
      }
    } catch (error) {
      console.error('获取用户信息失败:', error)
    }
  }
}

watch(
  () => route.path,
  (newPath, oldPath) => {
    if (newPath !== oldPath && localStorage.getItem('token')) {
      checkAdmin()
      loadSystemSettings()
    }
  }
)

const toggleDropdown = () => {
  showDropdown.value = !showDropdown.value
}

const closeDropdown = () => {
  showDropdown.value = false
}

const goToUsers = () => {
  showDropdown.value = false
  router.push('/users')
}

const openProfileDialog = async () => {
  showDropdown.value = false
  await checkAdmin(true)
  profileForm.username = username.value || ''
  profileForm.email = ''
  profileForm.password = ''
  profileForm.oldPassword = ''
  profileForm.confirmPassword = ''
  showProfileDialog.value = true
}

const closeProfileDialog = () => {
  showProfileDialog.value = false
  profileForm.oldPassword = ''
  profileForm.password = ''
  profileForm.confirmPassword = ''
}

const saveProfile = async () => {
  if (!profileForm.oldPassword) {
    showProfileMessage('请输入旧密码', 'error')
    return
  }
  
  if (!profileForm.password) {
    showProfileMessage('请输入新密码', 'error')
    return
  }
  
  if (profileForm.password && profileForm.password.length < 8) {
    showProfileMessage('密码长度不能少于8位', 'error')
    return
  }
  
  if (profileForm.password !== profileForm.confirmPassword) {
    showProfileMessage('两次输入的密码不一致', 'error')
    return
  }
  
  const token = localStorage.getItem('token')
  if (!token) return
  
  try {
    const verifyResponse = await fetch('/api/users/me/verify-password', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        old_password: profileForm.oldPassword,
        new_password: profileForm.password
      })
    })
    if (!verifyResponse.ok) {
      const data = await verifyResponse.json()
      showProfileMessage(data.detail || '旧密码不正确', 'error')
      return
    }
    
    const updateData = {
      password: profileForm.password
    }
    
    const response = await fetch('/api/users/me', {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(updateData)
    })
    
    if (response.ok) {
      const user = await response.json()
      username.value = user.username
      localStorage.setItem('username', user.username)
      showProfileMessage('修改成功', 'success')
      setTimeout(() => {
        closeProfileDialog()
      }, 1000)
    } else {
      const data = await response.json()
      showProfileMessage(data.detail || '修改失败', 'error')
    }
  } catch (error) {
    console.error('保存失败:', error)
    showProfileMessage('保存失败', 'error')
  }
}

const showProfileMessage = (msg, type = 'success') => {
  profileMessage.value = msg
  profileMessageType.value = type
  setTimeout(() => {
    profileMessage.value = ''
  }, 3000)
}

const handleLogout = () => {
  showDropdown.value = false
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  userChecked.value = false
  isAdmin.value = false
  username.value = ''
  router.push('/login')
}

const handleClickOutside = (event) => {
  const dropdownWrapper = document.querySelector('.user-dropdown-wrapper')
  if (dropdownWrapper && !dropdownWrapper.contains(event.target)) {
    showDropdown.value = false
  }
}

onMounted(() => {
  showDropdown.value = false
  checkAdmin()
  loadSystemSettings()
  document.addEventListener('click', handleClickOutside)
})

const loadSystemSettings = async () => {
  try {
    const response = await fetch('/api/settings/')
    if (response.ok) {
      const data = await response.json()
      const name = data.system_name || 'ConfigVault'
      systemSettings.system_name = name
      systemSettings.system_icon = data.system_icon || ''
      document.title = name
      // 同步更新标签页图标
      const favicon = document.getElementById('favicon')
      if (favicon && data.system_icon) {
        favicon.href = data.system_icon
      }
    }
  } catch (error) {
    console.error('加载系统设置失败:', error)
  }
}

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

const navItems = computed(() => {
  const items = [
    { path: '/devices', label: '设备管理', icon: '📋' },
    { path: '/manufacturers', label: '厂商管理', icon: '🏭' },
    { path: '/backup', label: '配置备份', icon: '💾' },
    { path: '/config', label: '配置管理', icon: '⚙️' },
  ]
  
  if (isAdmin.value) {
    items.push({ path: '/deploy', label: '配置下发', icon: '🚀' })
  }
  
  items.push({ path: '/history', label: '操作历史', icon: '📊' })
  
  if (isAdmin.value) {
    items.push({ path: '/users', label: '用户管理', icon: '👤' })
    items.push({ path: '/settings', label: '系统设置', icon: '⚙️' })
  }
  return items
})

const userInitial = computed(() => {
  if (username.value) {
    return username.value.charAt(0).toUpperCase()
  }
  return '?'
})

const currentPageTitle = computed(() => {
  const currentItem = navItems.value.find(item => item.path === route.path)
  return currentItem ? currentItem.label : '网络设备配置备份系统'
})
</script>

<style scoped>
.luxury-app {
  min-height: 100vh;
  background: var(--color-bg-secondary);
}

.luxury-layout {
  display: flex;
  min-height: 100vh;
}

.luxury-sidebar {
  width: 260px;
  background: var(--color-bg-elevated);
  border-right: 1px solid var(--color-border-light);
  box-shadow: var(--shadow-md);
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  z-index: 1000;
  transition: all var(--transition-base);
}

.luxury-sidebar-header {
  padding: var(--spacing-xl);
  border-bottom: 1px solid var(--color-border-light);
}

.luxury-brand {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.luxury-brand-icon {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.brand-icon-img,
.brand-icon-default {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
}

.brand-icon-img {
  object-fit: contain;
}

.luxury-brand-text {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  letter-spacing: -0.01em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
  min-width: 0;
}

.luxury-sidebar-menu {
  flex: 1;
  padding: var(--spacing-lg) 0;
  overflow-y: auto;
}

.luxury-sidebar-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md) var(--spacing-xl);
  text-decoration: none;
  color: var(--color-text-secondary);
  transition: all var(--transition-base);
  border-left: 3px solid transparent;
}

.luxury-sidebar-item:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  border-left-color: var(--color-accent);
}

.luxury-sidebar-item-active {
  background: rgba(201, 169, 98, 0.1);
  color: var(--color-accent);
  border-left-color: var(--color-accent);
}

.luxury-sidebar-item-icon {
  font-size: 18px;
  flex-shrink: 0;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.luxury-sidebar-item-text {
  flex-shrink: 0;
  width: calc(100% - 68px);
  font-size: 14px;
  font-weight: var(--font-weight-medium);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.luxury-sidebar-item-indicator {
  width: 6px;
  height: 6px;
  border-radius: var(--radius-full);
  background: var(--color-accent);
  opacity: 0;
  transition: opacity var(--transition-base);
  flex-shrink: 0;
}

.luxury-sidebar-item-active .luxury-sidebar-item-indicator {
  opacity: 1;
}

.luxury-main-container {
  flex: 1;
  margin-left: 260px;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.luxury-content-header {
  padding: var(--spacing-xl);
  background: var(--color-bg-elevated);
  border-bottom: 1px solid var(--color-border-light);
  box-shadow: var(--shadow-sm);
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.luxury-content-title {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
  letter-spacing: -0.01em;
}

.user-dropdown-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  cursor: pointer;
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-md);
  transition: background var(--transition-base);
}

.user-dropdown-wrapper:hover {
  background: var(--color-bg-tertiary);
}

.user-avatar {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #c9a962 0%, #d4bc7a 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  user-select: none;
}

.user-name {
  font-size: var(--font-size-sm);
  font-weight: 500;
  color: var(--color-text-primary);
}

.user-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  width: 220px;
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  z-index: 200;
  animation: dropdownFadeIn 0.2s ease;
}

@keyframes dropdownFadeIn {
  from {
    opacity: 0;
    transform: translateY(-8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.dropdown-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md);
}

.dropdown-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #c9a962 0%, #d4bc7a 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  user-select: none;
}

.dropdown-user-info {
  display: flex;
  flex-direction: column;
}

.dropdown-username {
  font-size: var(--font-size-sm);
  font-weight: 600;
  color: var(--color-text-primary);
}

.dropdown-role {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
}

.dropdown-divider {
  height: 1px;
  background: var(--color-border-light);
  margin: 0;
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm) var(--spacing-md);
  background: none;
  border: none;
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  cursor: pointer;
  transition: background var(--transition-base);
  text-align: left;
}

.dropdown-item:hover {
  background: var(--color-bg-tertiary);
}

.dropdown-item svg {
  width: 16px;
  height: 16px;
}

.dropdown-item-danger:hover {
  background: rgba(184, 92, 92, 0.1);
  color: var(--color-danger);
}

.luxury-content-body {
  flex: 1;
  padding: var(--spacing-2xl);
  overflow-y: auto;
}

.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.dialog-card {
  width: 100%;
  max-width: 400px;
  background: var(--color-bg-elevated);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
}

.dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--color-border-light);
}

.dialog-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0;
}

.dialog-close {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-tertiary);
  border: none;
  border-radius: 6px;
  font-size: 18px;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.dialog-close:hover {
  background: var(--color-border-light);
}

.dialog-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-primary);
}

.luxury-input {
  width: 100%;
  padding: 10px 12px;
  font-size: 14px;
  color: var(--color-text-primary);
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  outline: none;
  transition: all var(--transition-base);
  box-sizing: border-box;
}

.luxury-input:focus {
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(201, 169, 98, 0.1);
}

.luxury-input::placeholder {
  color: var(--color-text-tertiary);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 14px 20px;
  border-top: 1px solid var(--color-border-light);
}

.luxury-button {
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 500;
  border: none;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-base);
}

.luxury-button-ghost {
  background: transparent;
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border-light);
}

.luxury-button-ghost:hover {
  background: var(--color-bg-tertiary);
}

.luxury-button-accent {
  background: linear-gradient(135deg, #c9a962 0%, #d4bc7a 100%);
  color: #fff;
}

.luxury-button-accent:hover {
  opacity: 0.9;
}

.message-toast {
  position: fixed;
  top: 24px;
  left: 50%;
  transform: translateX(-50%);
  padding: 12px 20px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  z-index: 2000;
}

.message-toast.success {
  background: var(--color-success);
  color: white;
}

.message-toast.error {
  background: var(--color-danger);
  color: white;
}

.luxury-fade-enter-active,
.luxury-fade-leave-active {
  transition: opacity var(--transition-slow), transform var(--transition-slow);
}

.luxury-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.luxury-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

@media (max-width: 1024px) {
  .luxury-sidebar {
    width: 240px;
  }
  
  .luxury-main-container {
    margin-left: 240px;
  }
  
  .luxury-sidebar-item-icon {
    font-size: 16px;
    width: 24px;
    height: 24px;
  }
  
  .luxury-sidebar-item-text {
    width: calc(100% - 60px);
    font-size: 13px;
  }
  
  .luxury-brand-icon {
    width: 28px;
    height: 28px;
  }
  
  .brand-icon-img,
  .brand-icon-default {
    width: 28px;
    height: 28px;
  }
  
  .luxury-brand-text {
    font-size: 17px;
  }
}

@media (max-width: 768px) {
  .luxury-sidebar {
    transform: translateX(-100%);
    transition: transform var(--transition-base);
  }
  
  .luxury-sidebar.open {
    transform: translateX(0);
  }
  
  .luxury-main-container {
    margin-left: 0;
  }
}
</style>
