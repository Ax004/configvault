<template>
  <div class="config-backup">
    <!-- 成功提示框 -->
    <div v-if="successMessageVisible" class="success-toast">
      <div class="success-toast-content">
        <span class="success-toast-message">{{ successMessage }}</span>
      </div>
    </div>

    <!-- 错误提示框 -->
    <div v-if="errorMessageVisible" class="error-toast">
      <div class="error-toast-content">
        <span class="error-toast-message">{{ errorMessage }}</span>
      </div>
    </div>

    <div class="backup-content">
      <div class="backup-form-section luxury-card">
        <div class="backup-form-header">
          <h2 class="backup-form-title">创建新备份</h2>
          <p class="backup-form-subtitle">选择设备并配置备份选项</p>
        </div>

        <div class="backup-form-body">
          <div class="backup-form-group">
          <label class="backup-form-label">选择设备</label>
          <div class="backup-device-select">
            <div class="backup-device-dropdown" ref="dropdownRef">
              <div 
                class="backup-device-dropdown-toggle"
                @click="toggleDropdown"
              >
                <span v-if="form.device_ids.length === 0">选择要备份的设备</span>
                <span v-else class="backup-device-selected-names">
                  {{ selectedDeviceNames }}
                </span>
                <span class="backup-device-dropdown-arrow" :class="{ 'backup-device-dropdown-arrow-open': dropdownOpen }">&#9662;</span>
              </div>
              <div v-if="dropdownOpen" class="backup-device-dropdown-menu">
                <div class="backup-device-dropdown-item backup-device-dropdown-item-header" @click="toggleSelectAll">
                  <span class="backup-device-checkbox">
                    <span v-if="allSelected" class="backup-device-checkbox-checked">✓</span>
                  </span>
                  <span class="backup-device-name">全选</span>
                </div>
                <div 
                  v-for="device in devices" 
                  :key="device.id"
                  class="backup-device-dropdown-item"
                  :class="{ 'backup-device-dropdown-item-selected': form.device_ids.includes(device.id) }"
                  @click="toggleDevice(device.id)"
                >
                  <span class="backup-device-checkbox">
                    <span v-if="form.device_ids.includes(device.id)" class="backup-device-checkbox-checked">✓</span>
                  </span>
                  <span class="backup-device-name">{{ device.name }} ({{ device.ip }})</span>
                </div>
              </div>
            </div>
          </div>
        </div>

          <div class="backup-form-group">
            <label class="backup-form-label">备份名称</label>
            <input 
              v-model="backupName" 
              type="text" 
              class="luxury-input"
              placeholder="自动生成备份名称"
              readonly
            >
          </div>

          <div class="backup-form-group">
            <label class="backup-form-label">备份时间</label>
            <div class="backup-time-options">
              <button 
                v-for="option in timeOptions" 
                :key="option.value"
                class="backup-time-option"
                :class="{ 'backup-time-option-active': form.backup_time === option.value }"
                @click="selectBackupTime(option.value)"
              >
                <span class="backup-time-option-icon">{{ option.icon }}</span>
                <span class="backup-time-option-label">{{ option.label }}</span>
              </button>
            </div>
          </div>

          <!-- 定时备份时间选择 -->
          <div v-if="form.backup_time === 'scheduled'" class="backup-form-group">
            <label class="backup-form-label">选择备份时间</label>
            <input 
              v-model="form.scheduled_time" 
              type="datetime-local" 
              class="luxury-input"
            >
          </div>



          <div class="backup-form-actions">
            <button class="luxury-button luxury-button-ghost" @click="resetForm">
              重置
            </button>
            <button class="luxury-button luxury-button-accent" @click="backupConfig">
              <span class="backup-action-icon">→</span>
              {{ getBackupButtonText() }}
            </button>
          </div>
        </div>
      </div>

      <div class="backup-right-section">
        <div class="backup-stats-section">
          <div class="backup-stats">
            <div class="backup-stat-item">
              <span class="backup-stat-value">{{ totalBackups }}</span>
              <span class="backup-stat-label">总备份</span>
            </div>
            <div class="backup-stat-item">
              <span class="backup-stat-value">{{ recentBackups }}</span>
              <span class="backup-stat-label">本周备份</span>
            </div>
          </div>
        </div>

        <div class="backup-recent-section">
          <div class="backup-recent-header">
            <h3 class="backup-recent-title">最近备份</h3>
            <button class="luxury-button luxury-button-ghost luxury-button-sm">
              查看全部
            </button>
          </div>

          <div class="backup-recent-list">
            <div 
              v-for="backup in recentBackupsList" 
              :key="backup.id" 
              class="backup-recent-item luxury-card"
            >
              <div class="backup-recent-icon">
                <span class="backup-recent-icon-symbol">📄</span>
              </div>
              <div class="backup-recent-info">
                <h4 class="backup-recent-name">{{ backup.name }}</h4>
                <p class="backup-recent-device">{{ backup.device }}</p>
              </div>
              <div class="backup-recent-meta">
                <span class="backup-recent-time">{{ backup.time }}</span>
                <span class="luxury-badge" :class="getBackupStatusClass(backup.status)">
                  {{ backup.status }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import api from '../utils/api'
import { useRouter } from 'vue-router'

const router = useRouter()

const devices = ref([])
const form = ref({
  device_ids: [],
  backup_time: 'now',
  scheduled_time: ''
})

// 下拉框相关
const dropdownOpen = ref(false)
const dropdownRef = ref(null)

const allSelected = computed(() => {
  return devices.value.length > 0 && form.value.device_ids.length === devices.value.length
})

const toggleDropdown = () => {
  dropdownOpen.value = !dropdownOpen.value
}

// 点击外部区域收起下拉框
const handleClickOutside = (event) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target)) {
    dropdownOpen.value = false
  }
}

onMounted(async () => {
  await loadDevices()
  await loadBackups()
  // 添加全局点击事件监听器
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  // 移除全局点击事件监听器
  document.removeEventListener('click', handleClickOutside)
})

const toggleSelectAll = () => {
  if (allSelected.value) {
    form.value.device_ids = []
  } else {
    form.value.device_ids = devices.value.map(device => device.id)
  }
}

const selectedDeviceNames = computed(() => {
  if (form.value.device_ids.length === 0) return ''
  
  const selectedDevices = devices.value.filter(device => form.value.device_ids.includes(device.id))
  const names = selectedDevices.map(device => device.name)
  
  if (names.length > 3) {
    return `${names.slice(0, 3).join(', ')} 等 ${names.length} 台设备`
  } else {
    return names.join(', ')
  }
})

const backupName = computed(() => {
  if (form.value.device_ids.length === 0) return '自动生成备份名称'
  
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const hours = String(now.getHours()).padStart(2, '0')
  const minutes = String(now.getMinutes()).padStart(2, '0')
  const seconds = String(now.getSeconds()).padStart(2, '0')
  
  if (form.value.device_ids.length === 1) {
    const device = devices.value.find(d => d.id === form.value.device_ids[0])
    return `${device.name}_backup_${year}${month}${day}_${hours}${minutes}${seconds}`
  } else {
    return `batch_backup_${year}${month}${day}_${hours}${minutes}${seconds}`
  }
})

const toggleDevice = (deviceId) => {
  const index = form.value.device_ids.indexOf(deviceId)
  if (index === -1) {
    form.value.device_ids.push(deviceId)
  } else {
    form.value.device_ids.splice(index, 1)
  }
}

const totalBackups = ref(0)
const recentBackups = ref(0)

const timeOptions = [
  { value: 'now', label: '立即备份', icon: '⏱' },
  { value: 'scheduled', label: '定时备份', icon: '⏰' }
]

const recentBackupsList = ref([])

// 提示框相关
const successMessageVisible = ref(false)
const successMessage = ref('')
const errorMessageVisible = ref(false)
const errorMessage = ref('')

// 显示成功提示
const showSuccessMessage = (message) => {
  successMessage.value = message
  successMessageVisible.value = true
  // 2秒后自动隐藏
  setTimeout(() => {
    successMessageVisible.value = false
  }, 2000)
}

// 显示错误提示
const showErrorMessage = (message) => {
  errorMessage.value = message
  errorMessageVisible.value = true
  // 2秒后自动隐藏
  setTimeout(() => {
    errorMessageVisible.value = false
  }, 2000)
}

const loadDevices = async () => {
  try {
    const response = await api.get('/devices')
    devices.value = response.data
  } catch (error) {
    console.error('加载设备失败:', error)
  }
}

const backupHistoryData = ref([])

const loadBackups = async () => {
  try {
    // 获取操作历史，因为历史记录包含了备份状态
    const response = await api.get('/history')
    const history = response.data.items || []
    
    // 过滤出备份操作（包含单个备份和批量备份）
    backupHistoryData.value = history.filter(item => item.operation_type === '备份' || item.operation_type === '批量备份')
    
    // 计算总备份数（所有备份操作）
    totalBackups.value = backupHistoryData.value.length
    
    // 计算本周备份数（所有备份操作）
    const now = new Date()
    const weekStart = new Date(now.getFullYear(), now.getMonth(), now.getDate() - now.getDay() + 1)
    recentBackups.value = backupHistoryData.value.filter(backup => {
      const backupDate = new Date(backup.created_at)
      return backupDate >= weekStart
    }).length
    
    // 加载最近备份
    loadRecentBackups()
  } catch (error) {
    console.error('加载备份数据失败:', error)
  }
}

const loadRecentBackups = async () => {
  try {
    // 使用已获取的备份历史数据
    const backupHistory = backupHistoryData.value
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
      .slice(0, 5) // 取最近5条
    
    // 转换为前端需要的格式
    recentBackupsList.value = backupHistory.map(item => ({
      id: item.id,
      name: item.operation_name,
      device: item.device_name,
      time: getRelativeTime(item.created_at),
      status: item.status
    }))
  } catch (error) {
    console.error('加载最近备份失败:', error)
  }
}

const getRelativeTime = (dateString) => {
  const date = new Date(dateString)
  // 确保时间是本地时间
  const localDate = new Date(date)
  const now = new Date()
  const diff = now - localDate
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) {
    return '刚刚'
  } else if (minutes < 60) {
    return `${minutes}分钟前`
  } else if (hours < 24) {
    return `${hours}小时前`
  } else {
    return `${days}天前`
  }
}

const selectBackupTime = (value) => {
  form.value.backup_time = value
}

const getBackupButtonText = () => {
  switch (form.value.backup_time) {
    case 'now':
      return '执行备份'
    case 'scheduled':
      return '设置定时备份'
    default:
      return '执行备份'
  }
}

const backupConfig = async () => {
  if (form.value.device_ids.length === 0) {
    showErrorMessage('请选择设备')
    return
  }
  
  if (form.value.backup_time === 'scheduled' && !form.value.scheduled_time) {
    showErrorMessage('请选择定时备份时间')
    return
  }
  
  try {
    if (form.value.device_ids.length === 1) {
      const deviceId = form.value.device_ids[0]
      const backupForm = {
        device_id: deviceId,
        backup_time: form.value.backup_time,
        scheduled_time: form.value.scheduled_time
      }
      showSuccessMessage('执行备份操作成功，请稍后...')
      await api.post('/backups', backupForm)
      
    } else {
      const batchBackupForm = {
        device_ids: form.value.device_ids,
        backup_time: form.value.backup_time,
        scheduled_time: form.value.scheduled_time
      }
      await api.post('/backups/batch', batchBackupForm)
      showSuccessMessage('批量备份任务已创建，请在"操作历史"中查看进度')
    }
    
    // 重置表单
    resetForm()
    // 重新加载备份数据
    await loadBackups()
  } catch (error) {
    console.warn('备份处理警告:', error)
  }
}

const resetForm = () => {
  form.value = {
    device_ids: [],
    backup_time: 'now',
    scheduled_time: ''
  }
}

const getBackupStatusClass = (status) => {
  return status === '成功' ? 'luxury-badge-success' : 'luxury-badge-danger'
}

onMounted(async () => {
  await loadDevices()
  await loadBackups()
})
</script>

<style scoped>
.config-backup {
  max-width: 1200px;
  margin: 0 auto;
}

.backup-content {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: var(--spacing-lg);
}

.backup-form-section {
  padding: var(--spacing-xl);
  height: fit-content;
}

.backup-right-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

/* .backup-stats-section {
  padding: var(--spacing-lg);
} */

.backup-stats {
  display: flex;
  gap: var(--spacing-md);
  justify-content: center;
}

.backup-stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--spacing-md);
  background: var(--color-bg-elevated);
  border-radius: var(--radius-lg);
  min-width: 100px;
  border: 1px solid var(--color-border-light);
}

.backup-stat-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-accent);
  line-height: 1;
}

.backup-stat-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-top: var(--spacing-xs);
}

.backup-form-header {
  margin-bottom: var(--spacing-xl);
  padding-bottom: var(--spacing-lg);
  border-bottom: 1px solid var(--color-border-light);
}

.backup-form-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0 0 var(--spacing-xs) 0;
}

.backup-form-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.backup-form-group {
  margin-bottom: var(--spacing-lg);
}


.backup-form-label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.backup-time-options {
  display: flex;
  gap: var(--spacing-sm);
}

.backup-time-option {
  flex: 1;
  padding: var(--spacing-md);
  border: 1px solid var(--color-border-light);
  background: var(--color-bg-primary);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-base);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-xs);
}

.backup-time-option:hover {
  border-color: var(--color-accent);
  background: rgba(201, 169, 98, 0.05);
}

.backup-time-option-active {
  border-color: var(--color-accent);
  background: rgba(201, 169, 98, 0.1);
  color: var(--color-accent);
}

.backup-time-option-icon {
  font-size: var(--font-size-lg);
}

.backup-time-option-label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
}



.backup-form-actions {
  display: flex;
  gap: var(--spacing-md);
  justify-content: flex-end;
  margin-top: var(--spacing-2xl);
  padding-top: var(--spacing-lg);
  border-top: 1px solid var(--color-border-light);
}

.backup-action-icon {
  font-weight: bold;
  transition: transform var(--transition-base);
}

.luxury-button-accent:hover .backup-action-icon {
  transform: translateX(2px);
}

.backup-recent-section {
  height: fit-content;
}

.backup-recent-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-lg);
}

.backup-recent-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.luxury-button-sm {
  padding: var(--spacing-xs) var(--spacing-sm);
  font-size: var(--font-size-xs);
}

.backup-recent-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.backup-recent-item {
  padding: var(--spacing-lg);
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  transition: all var(--transition-base);
}

.backup-recent-item:hover {
  transform: translateX(4px);
  box-shadow: var(--shadow-md);
}

.backup-recent-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-accent) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.backup-recent-icon-symbol {
  font-size: var(--font-size-lg);
  color: white;
}

.backup-recent-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.backup-recent-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 150px;
}

.backup-recent-device {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 150px;
}

.backup-recent-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: var(--spacing-xs);
  flex-shrink: 0;
}

.backup-recent-time {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
}

/* 成功提示框样式 */
.success-toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 3000;
  animation: slideInDown 0.3s ease-out;
}

.success-toast-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-md) var(--spacing-lg);
  background: #7ba38a;
  color: white;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  min-width: 200px;
  justify-content: center;
}

.success-toast-icon {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
}

.success-toast-message {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
}

/* 错误提示框样式 */
.error-toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 3000;
  animation: slideInDown 0.3s ease-out;
}

.error-toast-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-md) var(--spacing-lg);
  background: #b85c5c;
  color: white;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  min-width: 200px;
  justify-content: center;
}

.error-toast-icon {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
}

.error-toast-message {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translate(-50%, -20px);
  }
  to {
    opacity: 1;
    transform: translate(-50%, 0);
  }
}

@media (max-width: 768px) {
  .backup-content {
    grid-template-columns: 1fr;
  }
  
  .backup-time-options {
    flex-direction: column;
  }
}

/* 下拉框多选设备样式 */
.backup-device-dropdown {
  position: relative;
  width: 100%;
}

.backup-device-dropdown-toggle {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-md);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  background: var(--color-bg-primary);
  cursor: pointer;
  transition: all var(--transition-base);
}

.backup-device-dropdown-toggle:hover {
  border-color: var(--color-accent);
  background: var(--color-bg-tertiary);
}

.backup-device-dropdown-arrow {
  font-size: var(--font-size-xs);
  transition: transform var(--transition-base);
}

.backup-device-dropdown-arrow-open {
  transform: rotate(180deg);
}

.backup-device-dropdown-menu {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  max-height: 250px;
  overflow-y: auto;
  border: 1px solid var(--color-border-light);
  border-radius: 0 0 var(--radius-md) var(--radius-md);
  background: var(--color-bg-primary);
  box-shadow: var(--shadow-md);
  z-index: 1000;
  margin-top: 2px;
  animation: dropdownSlideDown 0.25s ease-out;
}

@keyframes dropdownSlideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
    max-height: 0;
  }
  to {
    opacity: 1;
    transform: translateY(0);
    max-height: 250px;
  }
}

.backup-device-dropdown-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm) var(--spacing-md);
  cursor: pointer;
  transition: all var(--transition-base);
}

.backup-device-dropdown-item:hover {
  background: var(--color-bg-tertiary);
}

.backup-device-dropdown-item-selected {
  background: rgba(201, 169, 98, 0.1);
}

.backup-device-dropdown-item-header {
  border-bottom: 1px solid var(--color-border-light);
  font-weight: var(--font-weight-medium);
}

.backup-device-checkbox {
  width: 20px;
  height: 20px;
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all var(--transition-base);
}

.backup-device-dropdown-item-selected .backup-device-checkbox {
  background: var(--color-accent);
  border-color: var(--color-accent);
  color: white;
}

.backup-device-checkbox-checked {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
}

.backup-device-name {
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  flex: 1;
}

.backup-device-selected-names {
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
