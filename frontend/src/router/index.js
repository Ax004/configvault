import { createRouter, createWebHistory } from 'vue-router'
import DeviceManagement from '../views/DeviceManagement.vue'
import ConfigBackup from '../views/ConfigBackup.vue'
import ConfigManagement from '../views/ConfigManagement.vue'
import ConfigDeploy from '../views/ConfigDeploy.vue'
import OperationHistory from '../views/OperationHistory.vue'
import ManufacturerManagement from '../views/ManufacturerManagement.vue'
import UserManagement from '../views/UserManagement.vue'
import SystemSettings from '../views/SystemSettings.vue'
import Login from '../views/Login.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/',
    redirect: '/devices'
  },
  {
    path: '/devices',
    name: 'DeviceManagement',
    component: DeviceManagement,
    meta: { requiresAuth: true }
  },
  {
    path: '/backup',
    name: 'ConfigBackup',
    component: ConfigBackup,
    meta: { requiresAuth: true }
  },
  {
    path: '/config',
    name: 'ConfigManagement',
    component: ConfigManagement,
    meta: { requiresAuth: true }
  },
  {
    path: '/deploy',
    name: 'ConfigDeploy',
    component: ConfigDeploy,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/history',
    name: 'OperationHistory',
    component: OperationHistory,
    meta: { requiresAuth: true }
  },
  {
    path: '/manufacturers',
    name: 'ManufacturerManagement',
    component: ManufacturerManagement,
    meta: { requiresAuth: true }
  },
  {
    path: '/users',
    name: 'UserManagement',
    component: UserManagement,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/settings',
    name: 'SystemSettings',
    component: SystemSettings,
    meta: { requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

let isAdmin = false
let userChecked = false

const checkUserRole = async () => {
  if (userChecked) return isAdmin
  const token = localStorage.getItem('token')
  if (token) {
    try {
      const response = await fetch('/api/users/me', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      if (response.ok) {
        const user = await response.json()
        isAdmin = user.is_admin
      }
    } catch (error) {
      console.error('获取用户信息失败:', error)
    }
  }
  userChecked = true
  return isAdmin
}

router.beforeEach(async (to, from) => {
  const token = localStorage.getItem('token')
  
  if (to.meta.requiresAuth && !token) {
    return '/login'
  } else if (to.path === '/login' && token) {
    return '/devices'
  } else if (to.meta.requiresAdmin) {
    const admin = await checkUserRole()
    if (!admin) {
      return '/devices'
    }
  }
})

export default router