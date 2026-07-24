<template>
  <div class="config-deploy">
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

    <div class="deploy-content">
      <div class="deploy-form-section luxury-card">
        <div class="deploy-form-header">
          <h2 class="deploy-form-title">创建下发任务</h2>
          <p class="deploy-form-subtitle">配置设备并执行命令</p>
        </div>

        <div class="deploy-form-body">
          <div class="deploy-form-group">
            <label class="deploy-form-label">选择设备</label>
            <div class="deploy-device-select">
              <div class="deploy-device-dropdown" ref="dropdownRef">
                <div 
                  class="deploy-device-dropdown-toggle"
                  @click="toggleDropdown"
                >
                  <span v-if="form.device_ids.length === 0">选择要下发的设备</span>
                  <span v-else class="deploy-device-selected-names">
                    {{ selectedDeviceNames }}
                  </span>
                  <span class="deploy-device-dropdown-arrow" :class="{ 'deploy-device-dropdown-arrow-open': dropdownOpen }">&#9662;</span>
                </div>
                <div v-if="dropdownOpen" class="deploy-device-dropdown-menu">
                  <div class="deploy-device-dropdown-item deploy-device-dropdown-item-header" @click="toggleSelectAll">
                    <span class="deploy-device-checkbox">
                      <span v-if="allSelected" class="deploy-device-checkbox-checked">✓</span>
                    </span>
                    <span class="deploy-device-name">全选</span>
                  </div>
                  <div 
                    v-for="device in devices" 
                    :key="device.id"
                    class="deploy-device-dropdown-item"
                    :class="{ 'deploy-device-dropdown-item-selected': form.device_ids.includes(device.id) }"
                    @click="toggleDevice(device.id)"
                  >
                    <span class="deploy-device-checkbox">
                      <span v-if="form.device_ids.includes(device.id)" class="deploy-device-checkbox-checked">✓</span>
                    </span>
                    <span class="deploy-device-name">{{ device.name }} ({{ device.ip }} - {{ device.manufacturer?.name || '未知厂商' }})</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="deploy-form-group">
            <label class="deploy-form-label">执行命令</label>
            <div class="deploy-command-editor">
              <textarea 
                v-model="form.commands" 
                class="deploy-command-input"
                placeholder="输入要执行的命令，每行一条命令&#10;例如：&#10;interface GigabitEthernet0/1&#10;description Uplink to Core&#10;no shutdown"
                rows="8"
              ></textarea>
              <div class="deploy-command-actions">
                <button class="luxury-button luxury-button-ghost luxury-button-sm" @click="clearCommands">
                  清空
                </button>
                <button class="luxury-button luxury-button-ghost luxury-button-sm" @click="loadTemplate">
                  加载模板
                </button>
              </div>
            </div>
          </div>

          <div class="deploy-form-group">
            <label class="deploy-form-label">命令预览</label>
            <div class="deploy-command-preview">
              <div v-if="commandLines.length === 0" class="deploy-preview-empty">
                <span class="deploy-preview-empty-icon">📝</span>
                <span class="deploy-preview-empty-text">暂无命令</span>
              </div>
              <div v-else class="deploy-preview-list">
                <div 
                  v-for="(line, index) in commandLines" 
                  :key="index" 
                  class="deploy-preview-item"
                >
                  <span class="deploy-preview-line-number">{{ index + 1 }}</span>
                  <span class="deploy-preview-line-content">{{ line }}</span>
                </div>
              </div>
            </div>
          </div>

          <div class="deploy-form-actions">
            <button class="luxury-button luxury-button-ghost" @click="resetForm">
              重置
            </button>
            <button class="luxury-button luxury-button-accent" @click="deployConfig">
              <span class="deploy-action-icon">→</span>
              执行下发
            </button>
          </div>
        </div>
      </div>

      <div class="deploy-right-section">
        <div class="deploy-stats-section">
          <div class="deploy-stats">
            <div class="deploy-stat-item">
              <span class="deploy-stat-value">{{ totalCommands }}</span>
              <span class="deploy-stat-label">总命令</span>
            </div>
            <div class="deploy-stat-item">
              <span class="deploy-stat-value">{{ successCommands }}</span>
              <span class="deploy-stat-label">成功</span>
            </div>
          </div>
        </div>

        <div class="deploy-recent-section">
          <div class="deploy-recent-header">
            <h3 class="deploy-recent-title">最近下发</h3>
            <button class="luxury-button luxury-button-ghost luxury-button-sm" @click="router.push('/history')">
              查看全部
            </button>
          </div>

          <div class="deploy-recent-list">
            <div 
              v-for="deploy in recentDeploys" 
              :key="deploy.id" 
              class="deploy-recent-item luxury-card luxury-hover-lift"
            >
              <div class="deploy-recent-icon">
                <span class="deploy-recent-icon-symbol">⚙️</span>
              </div>
              <div class="deploy-recent-info">
                <h4 class="deploy-recent-name">{{ deploy.device }}</h4>
                <p class="deploy-recent-commands">{{ deploy.commands_count }} 条命令</p>
              </div>
              <div class="deploy-recent-meta">
                <span class="deploy-recent-time">{{ deploy.time }}</span>
                <span class="luxury-badge" :class="getDeployStatusClass(deploy.status)">
                  {{ deploy.status }}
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
  commands: ''
})

const commandLines = computed(() => {
  return form.value.commands.split('\n').filter(line => line.trim())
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
  await loadDeployHistory()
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

const toggleDevice = (deviceId) => {
  const index = form.value.device_ids.indexOf(deviceId)
  if (index === -1) {
    form.value.device_ids.push(deviceId)
  } else {
    form.value.device_ids.splice(index, 1)
  }
}



const totalCommands = ref(0)
const successCommands = ref(0)

const recentDeploys = ref([])
const deployHistoryData = ref([])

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

const loadDeployHistory = async () => {
  try {
    // 获取操作历史
    const response = await api.get('/history')
    const history = response.data.items || []
    
    // 过滤出下发操作（包含单个下发和批量下发）
    deployHistoryData.value = history.filter(item => item.operation_type === '下发' || item.operation_type === '批量下发')
    
    // 计算总命令数和成功命令数
    totalCommands.value = deployHistoryData.value.length
    successCommands.value = deployHistoryData.value.filter(item => item.status === '成功').length
    
    // 加载最近下发记录
    loadRecentDeploys()
  } catch (error) {
    console.error('加载下发历史失败:', error)
  }
}

const loadRecentDeploys = async () => {
  try {
    // 使用已获取的下发历史数据
    const deployHistory = deployHistoryData.value
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
      .slice(0, 5) // 取最近5条
    
    // 转换为前端需要的格式
    recentDeploys.value = deployHistory.map(item => ({
      id: item.id,
      device: item.device_name,
      commands_count: item.operation_name.includes('_') ? item.operation_name.split('_').length : 1,
      time: getRelativeTime(item.created_at),
      status: item.status
    }))
  } catch (error) {
    console.error('加载最近下发失败:', error)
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

const deployConfig = async () => {
  if (form.value.device_ids.length === 0) {
    showErrorMessage('请选择设备')
    return
  }
  
  if (!form.value.commands.trim()) {
    showErrorMessage('请输入命令')
    return
  }
  
  
  try {
    // 根据设备数量判断使用单个下发还是批量下发
    const commands = form.value.commands.split('\n').filter(line => line.trim())
    
    if (form.value.device_ids.length === 1) {
      // 单个设备下发
      const deviceId = form.value.device_ids[0]
      const requestData = {
        device_id: deviceId,
        commands: commands,
        execution_time: 'now'
      }
      showSuccessMessage('执行下发操作成功，请稍后...')
      await api.post('/deploy', requestData)
    } else {
      // 批量设备下发
      const batchDeployForm = {
        device_ids: form.value.device_ids,
        commands: commands,
        execution_time: 'now'
      }
      await api.post('/deploy/batch', batchDeployForm)
      showSuccessMessage('批量下发任务已创建，请在"操作历史"中查看进度')
    }
    
    // 重新加载下发历史
    await loadDeployHistory()
  } catch (error) {
    console.error('下发处理失败:', error)
    showErrorMessage('下发处理失败，请稍后重试')
  } finally {
    // 无论成功还是失败，都重置表单
    resetForm()
  }
}

const resetForm = () => {
  form.value = {
    device_ids: [],
    commands: ''
  }
}

const clearCommands = () => {
  form.value.commands = ''
}

const loadTemplate = () => {
  form.value.commands = `interface GigabitEthernet0/1
description Uplink to Core
no shutdown
interface GigabitEthernet0/2
description Access Switch
no shutdown`
}

const getDeployStatusClass = (status) => {
  return status === '成功' ? 'luxury-badge-success' : 'luxury-badge-danger'
}

onMounted(async () => {
  await loadDevices()
  await loadDeployHistory()
})
</script>

<style scoped>
.config-deploy {
  max-width: 1200px;
  margin: 0 auto;
}

.deploy-content {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: var(--spacing-lg);
}

.deploy-form-section {
  padding: var(--spacing-xl);
  height: fit-content;
}

.deploy-right-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.deploy-stats {
  display: flex;
  gap: var(--spacing-md);
  justify-content: center;
}

.deploy-stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--spacing-md);
  background: var(--color-bg-elevated);
  border-radius: var(--radius-lg);
  min-width: 100px;
  border: 1px solid var(--color-border-light);
}

.deploy-stat-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-accent);
  line-height: 1;
}

.deploy-stat-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-top: var(--spacing-xs);
}

.deploy-form-header {
  margin-bottom: var(--spacing-xl);
  padding-bottom: var(--spacing-lg);
  border-bottom: 1px solid var(--color-border-light);
}

.deploy-form-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0 0 var(--spacing-xs) 0;
}

.deploy-form-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.deploy-form-group {
  margin-bottom: var(--spacing-lg);
}

.deploy-form-label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.deploy-command-editor {
  position: relative;
}

.deploy-command-input {
  width: 100%;
  padding: var(--spacing-md);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  font-family: monospace;
  font-size: var(--font-size-sm);
  line-height: 1.5;
  resize: vertical;
  background: var(--color-bg-primary);
  transition: all var(--transition-base);
}

.deploy-command-input:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(201, 169, 98, 0.1);
}

.deploy-command-actions {
  display: flex;
  gap: var(--spacing-sm);
  margin-top: var(--spacing-sm);
  justify-content: flex-end;
}

.deploy-command-preview {
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  min-height: 120px;
  overflow: hidden;
}

.deploy-preview-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-sm);
  height: 120px;
  color: var(--color-text-tertiary);
  font-size: var(--font-size-sm);
}

.deploy-preview-empty-icon {
  font-size: var(--font-size-lg);
}

.deploy-preview-list {
  max-height: 200px;
  overflow-y: auto;
}

.deploy-preview-item {
  display: flex;
  align-items: center;
  padding: var(--spacing-xs) var(--spacing-md);
  border-bottom: 1px solid var(--color-border-light);
  font-family: monospace;
  font-size: var(--font-size-sm);
}

.deploy-preview-item:hover {
  background: var(--color-bg-tertiary);
}

.deploy-preview-line-number {
  width: 40px;
  text-align: right;
  color: var(--color-text-tertiary);
  margin-right: var(--spacing-md);
  font-size: var(--font-size-xs);
  flex-shrink: 0;
}

.deploy-preview-line-content {
  flex: 1;
  white-space: pre-wrap;
  word-break: break-all;
}

.deploy-form-actions {
  display: flex;
  gap: var(--spacing-md);
  justify-content: flex-end;
  margin-top: var(--spacing-2xl);
  padding-top: var(--spacing-lg);
  border-top: 1px solid var(--color-border-light);
}

.deploy-action-icon {
  font-weight: bold;
  transition: transform var(--transition-base);
}

.luxury-button-accent:hover .deploy-action-icon {
  transform: translateX(2px);
}

.deploy-recent-section {
  height: fit-content;
}

.deploy-recent-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-lg);
}

.deploy-recent-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.deploy-recent-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.deploy-recent-item {
  padding: var(--spacing-lg);
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  transition: all var(--transition-base);
}

.deploy-recent-item:hover {
  transform: translateX(4px);
  box-shadow: var(--shadow-md);
}

.luxury-hover-lift {
  transition: all var(--transition-base);
}

.luxury-hover-lift:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.deploy-recent-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-accent) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.deploy-recent-icon-symbol {
  font-size: var(--font-size-lg);
  color: white;
}

.deploy-recent-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.deploy-recent-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 150px;
}

.deploy-recent-commands {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 150px;
}

.deploy-recent-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: var(--spacing-xs);
  flex-shrink: 0;
}

.deploy-recent-time {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
}

@media (max-width: 768px) {
  .deploy-content {
    grid-template-columns: 1fr;
  }
}

/* 下拉框多选设备样式 - 与设备管理页面保持一致 */
.deploy-device-dropdown {
  position: relative;
  width: 100%;
}

.deploy-device-dropdown-toggle {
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

.deploy-device-dropdown-toggle:hover {
  border-color: var(--color-accent);
  background: var(--color-bg-tertiary);
}

.deploy-device-dropdown-arrow {
  font-size: var(--font-size-xs);
  transition: transform var(--transition-base);
}

.deploy-device-dropdown-arrow-open {
  transform: rotate(180deg);
}

.deploy-device-dropdown-menu {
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

.deploy-device-dropdown-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm) var(--spacing-md);
  cursor: pointer;
  transition: all var(--transition-base);
}

.deploy-device-dropdown-item:hover {
  background: var(--color-bg-tertiary);
}

.deploy-device-dropdown-item-selected {
  background: rgba(201, 169, 98, 0.1);
}

.deploy-device-dropdown-item-header {
  border-bottom: 1px solid var(--color-border-light);
  font-weight: var(--font-weight-medium);
}

.deploy-device-checkbox {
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

.deploy-device-dropdown-item-selected .deploy-device-checkbox {
  background: var(--color-accent);
  border-color: var(--color-accent);
  color: white;
}

.deploy-device-checkbox-checked {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
}

.deploy-device-name {
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  flex: 1;
}

.deploy-device-selected-names {
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 成功提示框样式 - 与设备管理页面保持一致 */
.success-toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 3000;
  animation: slideDown 0.3s ease-out;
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

/* 错误提示框样式 - 与设备管理页面保持一致 */
.error-toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 3000;
  animation: slideDown 0.3s ease-out;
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

/* 按钮样式 - 与设备管理页面保持一致 */
.luxury-button-ghost {
  background: transparent;
  border: 1px solid var(--color-border-light);
  color: var(--color-text-primary);
  transition: all var(--transition-base);
}

.luxury-button-ghost:hover {
  background: var(--color-bg-tertiary);
  border-color: var(--color-accent);
}

.luxury-button-accent {
  background: var(--color-accent);
  color: white;
  transition: all var(--transition-base);
}

.luxury-button-accent:hover {
  background: #c9a962;
  box-shadow: var(--shadow-sm);
}

.luxury-button-sm {
  padding: var(--spacing-xs) var(--spacing-sm);
  font-size: var(--font-size-xs);
}

/* 卡片样式 - 与设备管理页面保持一致 */
.luxury-card {
  background: var(--color-bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--color-border-light);
}

.luxury-card-elevated {
  box-shadow: var(--shadow-md);
}

/* 徽章样式 - 与设备管理页面保持一致 */
.luxury-badge {
  padding: 2px 8px;
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
}

.luxury-badge-success {
  background: #7ba38a;
  color: white;
}

.luxury-badge-danger {
  background: #b85c5c;
  color: white;
}

</style>
