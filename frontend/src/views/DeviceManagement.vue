<template>
  <div class="device-management">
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

    <!-- 确认对话框 -->
    <div v-if="confirmDialogVisible" class="device-dialog-overlay">
      <div class="device-dialog luxury-card-elevated delete-confirm-dialog" @click.stop>
        <div class="device-dialog-header">
          <div>
            <h2 class="device-dialog-title">确认删除</h2>
            <p class="device-dialog-subtitle">确定要删除这个设备吗？</p>
          </div>
          <button class="device-dialog-close" @click="closeConfirmDialog">×</button>
        </div>
        
        <div class="device-dialog-footer">
          <button class="luxury-button luxury-button-outline" @click="closeConfirmDialog">
            取消
          </button>
          <button class="luxury-button luxury-button-danger" @click="confirmDeleteDevice">
            确认删除
          </button>
        </div>
      </div>
    </div>

    <div class="device-header">
      <div class="device-header-buttons">
        <button class="luxury-button luxury-button-accent" @click="openAddDialog">
          <span class="luxury-button-icon">+</span>
          新建设备
        </button>
        <button class="luxury-button luxury-button-outline" @click="openImportDialog">
          <span class="luxury-button-icon">📤</span>
          批量导入
        </button>
      </div>
    </div>

    <div class="device-list-container">
      <div class="device-list-header luxury-card">
        <div class="device-list-header-brand">厂商</div>
        <div class="device-list-header-name">设备名称</div>
        <div class="device-list-header-ip">IP地址</div>
        <div class="device-list-header-protocol">连接协议</div>
        <div class="device-list-header-username">用户名</div>
        <div class="device-list-header-actions">操作</div>
      </div>

      <div class="device-list">
        <div 
          v-for="device in devices" 
          :key="device.id" 
          class="device-list-item luxury-card luxury-fade-in"
        >
          <div class="device-list-item-brand">
            <div class="device-brand-icon" :class="getBrandClass(device.manufacturer?.name)">{{ getBrandInitial(device.manufacturer?.name) }}</div>
            <span class="device-brand-text">{{ device.manufacturer?.name || '未知厂商' }}</span>
          </div>
          <div class="device-list-item-name">{{ device.name }}</div>
          <div class="device-list-item-ip">{{ device.ip }}</div>
          <div class="device-list-item-protocol">
            <span :class="['protocol-badge', `protocol-${device.protocol}`]">{{ device.protocol === 'ssh' ? 'SSH' : 'Telnet' }}</span>
          </div>
          <div class="device-list-item-username">{{ device.username }}</div>
          <div class="device-list-item-actions">
            <button class="luxury-button luxury-button-green luxury-button-sm" @click="openEditDialog(device)">
              编辑
            </button>
            <button class="luxury-button luxury-button-danger luxury-button-sm" @click="deleteDevice(device.id)">
              删除
            </button>
          </div>
        </div>
        
        <div v-if="devices.length === 0" class="device-empty">
          <div class="device-empty-icon"></div>
          <p class="device-empty-text">暂无设备</p>
        </div>
      </div>
    </div>

    <!-- 设备添加/编辑对话框 -->
    <div v-if="dialogVisible" class="device-dialog-overlay">
      <div class="device-dialog luxury-card-elevated" @click.stop>
        <div class="device-dialog-header">
          <h2 class="device-dialog-title">{{ isEdit ? '编辑设备' : '新建设备' }}</h2>
          <button class="device-dialog-close" @click="closeDialog">×</button>
        </div>
        
        <div class="device-dialog-body">
          <div class="device-form-group">
            <label class="device-form-label">
              <span class="device-form-label-required">*</span>
              设备名称
            </label>
            <input 
              v-model="form.name" 
              type="text" 
              class="luxury-input"
              placeholder="请输入设备名称"
            >
          </div>
          
          <div class="device-form-group">
            <label class="device-form-label">
              <span class="device-form-label-required">*</span>
              IP地址
            </label>
            <input 
              v-model="form.ip" 
              type="text" 
              class="luxury-input"
              placeholder="请输入设备IP地址"
            >
          </div>
          
          <div class="device-form-group">
            <label class="device-form-label">
              <span class="device-form-label-required">*</span>
              厂商
            </label>
            <div class="custom-select" @click="toggleManufacturerDropdown">
              <div class="custom-select-value">{{ getManufacturerName(form.manufacturer_id) || '请选择厂商' }}</div>
              <div class="custom-select-icon">▼</div>
              <div :class="['custom-select-dropdown', { open: manufacturerDropdownOpen }]">
                <div 
                  v-for="manufacturer in manufacturers" 
                  :key="manufacturer.id" 
                  class="custom-select-option"
                  @click.stop="selectManufacturer(manufacturer.id)"
                >
                  {{ manufacturer.name }}
                </div>
              </div>
            </div>
          </div>
          
          <div class="device-form-group">
            <label class="device-form-label">连接协议</label>
            <div class="custom-select" @click="toggleProtocolDropdown">
              <div class="custom-select-value">{{ form.protocol === 'ssh' ? 'SSH' : form.protocol === 'telnet' ? 'Telnet' : '请选择协议' }}</div>
              <div class="custom-select-icon">▼</div>
              <div :class="['custom-select-dropdown', { open: protocolDropdownOpen }]">
                <div 
                  class="custom-select-option"
                  @click.stop="selectProtocol('ssh')"
                >
                  SSH
                </div>
                <div 
                  class="custom-select-option"
                  @click.stop="selectProtocol('telnet')"
                >
                  Telnet
                </div>
              </div>
            </div>
          </div>
          
          <div class="device-form-group">
            <label class="device-form-label">
              <span class="device-form-label-required">*</span>
              用户名
            </label>
            <input 
              v-model="form.username" 
              type="text" 
              class="luxury-input"
              placeholder="请输入登录用户名"
            >
          </div>
          
          <div class="device-form-group">
            <label class="device-form-label">
              <span class="device-form-label-required">*</span>
              密码
            </label>
            <input 
              v-model="form.password" 
              type="password" 
              class="luxury-input"
              placeholder="请输入登录密码"
            >
          </div>
          
          <div class="device-form-actions">
            <button class="luxury-button luxury-button-ghost" @click="closeDialog">
              取消
            </button>
            <button class="luxury-button luxury-button-accent" @click="saveDevice">
              保存
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 批量导入设备对话框 -->
    <div v-if="importDialogVisible" class="device-dialog-overlay">
      <div class="device-dialog luxury-card-elevated" @click.stop>
        <div class="device-dialog-header">
          <h2 class="device-dialog-title">批量导入设备</h2>
          <button class="device-dialog-close" @click="closeImportDialog">×</button>
        </div>
        
        <div class="device-dialog-body">
          <div class="device-form-group">
            <label class="device-form-label">上传Excel文件</label>
            <div class="device-import-area">
              <input 
                type="file" 
                ref="fileInput" 
                accept=".xlsx, .xls, .csv" 
                @change="handleFileChange"
                class="device-import-file"
              >
              <div class="device-import-content" @click="triggerFileInput">
                <div class="device-import-icon">📁</div>
                <p class="device-import-text">点击或拖拽文件到此处上传</p>
                <p class="device-import-hint">支持 .xlsx、.xls 和 .csv 格式</p>
              </div>
            </div>
            <div v-if="selectedFile" class="device-import-selected">
              <span class="device-import-filename">{{ selectedFile.name }}</span>
              <button class="device-import-remove" @click.stop="removeFile" @mousedown.stop @touchstart.stop>×</button>
            </div>
          </div>
          
          <div class="device-form-group">
            <p class="device-import-template">
              <a href="#" @click.prevent="downloadTemplate">下载模板</a>
            </p>
          </div>
          
          <div class="device-form-actions">
            <button class="luxury-button luxury-button-ghost" @click="closeImportDialog">
              取消
            </button>
            <button class="luxury-button luxury-button-accent" @click="importDevices" :disabled="!selectedFile">
              导入设备
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 导入结果对话框 -->
    <div v-if="importResultDialogVisible" class="device-dialog-overlay">
      <div class="device-dialog luxury-card-elevated" @click.stop>
        <div class="device-dialog-header">
          <h2 class="device-dialog-title">导入结果</h2>
          <button class="device-dialog-close" @click="closeImportResultDialog">×</button>
        </div>
        
        <div class="device-dialog-body">
          <div class="import-result-summary">
            <div class="import-result-success">
              <span class="import-result-count">{{ importResult.success_count }}</span>
              <span class="import-result-label">成功</span>
            </div>
            <div class="import-result-failed">
              <span class="import-result-count">{{ importResult.failed_count }}</span>
              <span class="import-result-label">失败</span>
            </div>
          </div>
          
          <div v-if="importResult.failed_devices.length > 0" class="import-result-list">
            <h3 class="import-result-list-title">失败设备列表</h3>
            <div class="import-result-table">
              <table>
                <thead>
                  <tr>
                    <th>设备名称</th>
                    <th>IP地址</th>
                    <th>厂商</th>
                    <th>失败原因</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(device, index) in importResult.failed_devices" :key="index">
                    <td>{{ device.name }}</td>
                    <td>{{ device.ip }}</td>
                    <td>{{ device.brand }}</td>
                    <td class="import-result-error">{{ device.error }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          
          <div class="device-form-actions">
            <button class="luxury-button luxury-button-accent" @click="closeImportResultDialog">
              确定
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../utils/api'
import { getBrandInitial, getBrandLabel, getBrandClass } from '../utils/brandUtils'

const devices = ref([])
const manufacturers = ref([])
const dialogVisible = ref(false)
const confirmDialogVisible = ref(false)
const importDialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({
  id: '',
  name: '',
  ip: '',
  manufacturer_id: '',
  protocol: 'ssh',
  username: '',
  password: ''
})

// 自定义下拉框相关
const manufacturerDropdownOpen = ref(false)
const protocolDropdownOpen = ref(false)

// 切换厂商下拉框
const toggleManufacturerDropdown = () => {
  manufacturerDropdownOpen.value = !manufacturerDropdownOpen.value
  protocolDropdownOpen.value = false
}

// 切换协议下拉框
const toggleProtocolDropdown = () => {
  protocolDropdownOpen.value = !protocolDropdownOpen.value
  manufacturerDropdownOpen.value = false
}

// 获取厂商名称
const getManufacturerName = (manufacturerId) => {
  if (!manufacturerId) return ''
  const manufacturer = manufacturers.value.find(m => m.id === manufacturerId)
  return manufacturer ? manufacturer.name : ''
}

// 选择厂商
const selectManufacturer = (manufacturerId) => {
  form.value.manufacturer_id = manufacturerId
  manufacturerDropdownOpen.value = false
}

// 选择协议
const selectProtocol = (protocol) => {
  form.value.protocol = protocol
  protocolDropdownOpen.value = false
}

// 点击外部关闭下拉框
const closeDropdowns = () => {
  manufacturerDropdownOpen.value = false
  protocolDropdownOpen.value = false
}

// 成功提示框相关
const successMessageVisible = ref(false)
const successMessage = ref('')
const deviceToDelete = ref(null)

// 错误提示框相关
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

// 批量导入相关
const fileInput = ref(null)
const selectedFile = ref(null)

const loadDevices = async () => {
  try {
    const response = await api.get('/devices')
    devices.value = response.data
  } catch (error) {
    console.error('加载设备失败:', error)
  }
}

const loadManufacturers = async () => {
  try {
    const response = await api.get('/manufacturers')
    manufacturers.value = response.data
  } catch (error) {
    console.error('加载厂商失败:', error)
  }
}

const openAddDialog = () => {
  isEdit.value = false
  form.value = {
    id: '',
    name: '',
    ip: '',
    manufacturer_id: '',
    protocol: 'ssh',
    username: '',
    password: ''
  }
  dialogVisible.value = true
}

const openEditDialog = (device) => {
  isEdit.value = true
  form.value = { ...device }
  form.value.password = '********'
  dialogVisible.value = true
}

const closeDialog = () => {
  dialogVisible.value = false
}

const saveDevice = async () => {
  // 表单验证
  if (!form.value.name) {
    showErrorMessage('设备名称不能为空')
    return
  }
  if (!form.value.ip) {
    showErrorMessage('IP地址不能为空')
    return
  }
  if (!form.value.manufacturer_id) {
    showErrorMessage('厂商不能为空')
    return
  }
  if (!form.value.username) {
    showErrorMessage('用户名不能为空')
    return
  }
  if (!form.value.password) {
    showErrorMessage('密码不能为空')
    return
  }
  
  try {
    if (isEdit.value) {
      const updateData = { ...form.value }
      if (updateData.password === '********') {
        delete updateData.password
      }
      await api.post(`/devices/${form.value.id}/update`, updateData)
      showSuccessMessage('设备编辑成功')
    } else {
      await api.post('/devices', form.value)
      showSuccessMessage('设备添加成功')
    }
    loadDevices()
    closeDialog()
  } catch (error) {
    console.error('保存设备失败:', error)
    if (error.response && error.response.data && error.response.data.detail) {
      showErrorMessage(error.response.data.detail)
    } else {
      showErrorMessage('保存设备失败，请检查网络连接')
    }
  }
}

const deleteDevice = (id) => {
  deviceToDelete.value = id
  confirmDialogVisible.value = true
}

const closeConfirmDialog = () => {
  confirmDialogVisible.value = false
  deviceToDelete.value = null
}

const confirmDeleteDevice = async () => {
  try {
    await api.post(`/devices/${deviceToDelete.value}/delete`)
    loadDevices()
    closeConfirmDialog()
    showSuccessMessage('设备删除成功')
  } catch (error) {
    console.error('删除设备失败:', error)
  }
}

// 批量导入相关函数
const openImportDialog = () => {
  importDialogVisible.value = true
  selectedFile.value = null
}

const closeImportDialog = () => {
  importDialogVisible.value = false
  selectedFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const triggerFileInput = () => {
  if (fileInput.value) {
    fileInput.value.click()
  }
}

const handleFileChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    selectedFile.value = file
  }
}

const removeFile = () => {
  selectedFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const downloadTemplate = () => {
  // 创建模板数据，使用中文列名匹配后端
  const templateData = [
    ['设备名称', 'IP地址', '厂商', '用户名', '密码'],
    ['设备1', '192.168.1.1', 'cisco', 'admin', 'password123'],
    ['设备2', '192.168.1.2', 'huawei', 'admin', 'password123']
  ]
  
  // 创建CSV内容
  const csvContent = templateData.map(row => row.join(',')).join('\n')
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)
  link.setAttribute('href', url)
  link.setAttribute('download', '设备导入模板.csv')
  link.style.visibility = 'hidden'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const importDevices = async () => {
  if (!selectedFile.value) return
  
  const formData = new FormData()
  formData.append('file', selectedFile.value)
  closeImportDialog()
  showSuccessMessage('正在导入设备...')
  try {
    const response = await api.post('/devices/batch', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    loadDevices()
  } catch (error) {
    console.error('导入设备失败:', error)
  }
}

// 导入结果相关
const importResultDialogVisible = ref(false)
const importResult = ref({
  success_count: 0,
  failed_count: 0,
  failed_devices: []
})

const closeImportResultDialog = () => {
  importResultDialogVisible.value = false
}

onMounted(async () => {
  await loadManufacturers()
  await loadDevices()
})
</script>

<style scoped>
.device-management {
  max-width: 1200px;
  margin: 0 auto;
}

.device-header {
  display: flex;
  justify-content: flex-end;
  margin-bottom: var(--spacing-2xl);
}

.device-header-buttons {
  display: flex;
  gap: var(--spacing-md);
}

.luxury-button-icon {
  margin-right: var(--spacing-xs);
}

.device-list-container {
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.device-list-header {
  display: grid;
  grid-template-columns: 120px 1fr 100px 100px 150px 120px;
  gap: var(--spacing-lg);
  padding: var(--spacing-lg);
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border-light);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.device-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.device-list-item {
  display: grid;
  grid-template-columns: 120px 1fr 100px 100px 150px 120px;
  gap: var(--spacing-lg);
  align-items: center;
  padding: var(--spacing-lg);
  transition: all var(--transition-base);
}

.device-list-item:hover {
  background: var(--color-bg-tertiary);
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
}

.device-list-item-brand {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.device-brand-icon {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-md);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: var(--font-size-sm);
  font-weight: bold;
}

.device-brand-icon.brand-cisco {
  background: linear-gradient(135deg, #00bceb 0%, #005073 100%);
}

.device-brand-icon.brand-huawei {
  background: linear-gradient(135deg, #c7000b 0%, #8b0000 100%);
}

.device-brand-icon.brand-h3c {
  background: linear-gradient(135deg, #0066cc 0%, #003366 100%);
}

.device-brand-icon.brand-juniper {
  background: linear-gradient(135deg, #6b3fa0 0%, #4a2b70 100%);
}

.device-brand-icon.brand-ruijie {
  background: linear-gradient(135deg, #0096dc 0%, #006699 100%);
}

.device-brand-icon.brand-default {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.device-brand-text {
    font-size: var(--font-size-sm);
    font-weight: var(--font-weight-medium);
    color: var(--color-text-primary);
  }

.device-list-item-name {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.device-list-item-ip {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  font-family: monospace;
}

.device-list-item-username {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.device-list-item-protocol {
  display: flex;
  align-items: center;
}

.protocol-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  text-transform: uppercase;
}

.protocol-ssh {
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
  color: white;
}

.protocol-telnet {
  background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%);
  color: white;
}

.device-list-item-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.luxury-button-sm {
  padding: var(--spacing-xs) var(--spacing-sm);
  font-size: var(--font-size-xs);
}

.device-empty {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  background: var(--color-bg-primary);
  border-radius: var(--radius-xl);
  border: 2px dashed var(--color-border-light);
  margin: var(--spacing-lg);
}

.device-empty-icon {
  width: 64px;
  height: 64px;
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
  margin-bottom: var(--spacing-lg);
  position: relative;
}

.device-empty-icon::before {
  content: '📋';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: var(--font-size-3xl);
  opacity: 0.5;
}

.device-empty-text {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-lg);
}

.device-dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: var(--spacing-lg);
  animation: fadeIn 0.3s ease-out;
}

.device-dialog {
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  animation: slideInUp 0.3s ease-out;
  border: 1px solid var(--color-border-light);
  background: var(--color-bg-primary);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.device-dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-lg);
  background: var(--color-bg-secondary);
  border-radius: var(--radius-xl) var(--radius-xl) 0 0;
}

.device-dialog-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.device-dialog-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.device-dialog-close {
  background: none;
  border: none;
  font-size: var(--font-size-xl);
  color: var(--color-text-secondary);
  cursor: pointer;
  padding: 4px;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  line-height: 1;
}

.device-dialog-close:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  transform: scale(1.1);
}

.device-dialog-body {
  padding: var(--spacing-lg);
  overflow-y: auto;
  flex: 1;
}

.device-dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  background: var(--color-bg-secondary);
  border-radius: 0 0 var(--radius-xl) var(--radius-xl);
}

.luxury-button-danger {
    background: var(--color-danger);
    color: white;
}
.luxury-button-danger:hover {
    background: #a84a4a;
    box-shadow: var(--shadow-sm);
}

.luxury-button-green {
    background: var(--color-success);
    color: white;
}
.luxury-button-green:hover {
    background: #7ba38a;
    box-shadow: var(--shadow-sm);
}

.delete-confirm-dialog {
  max-width: 500px;
}

.device-form-group {
  margin-bottom: var(--spacing-md);
}

.device-form-label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.device-form-label-required {
  color: var(--color-danger);
  margin-right: 4px;
  font-weight: var(--font-weight-semibold);
}

.device-form-actions {
  display: flex;
  gap: var(--spacing-md);
  justify-content: flex-end;
  margin-top: var(--spacing-lg);
}

.luxury-input {
  width: 100%;
  padding: var(--spacing-md);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  transition: all var(--transition-base);
  background: var(--color-bg-primary);
}

.luxury-input:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(var(--color-accent-rgb), 0.1);
  background: var(--color-bg-secondary);
}

.luxury-fade-in {
  animation: luxuryFadeIn var(--transition-slow) ease-out;
}

@keyframes luxuryFadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 1024px) {
  .device-list-header,
  .device-list-item {
    grid-template-columns: 100px 1fr 120px 120px 120px;
  }
}

/* 成功提示框样式 */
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

/* 错误提示框样式 */
.error-toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 9999;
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
  font-weight: bold;
  font-size: 16px;
}

.success-toast-icon {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
}

.success-toast-message {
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
  .device-header {
    justify-content: center;
  }
  
  .device-list-container {
    overflow-x: auto;
  }
  
  .device-list-header,
  .device-list-item {
    min-width: 800px;
  }
}

/* 批量导入相关样式 */
.device-import-area {
  position: relative;
  margin-top: var(--spacing-sm);
}

.device-import-file {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
  z-index: 2;
  pointer-events: auto;
}

.device-import-content {
  border: 2px dashed var(--color-border-light);
  border-radius: var(--radius-lg);
  padding: var(--spacing-2xl);
  text-align: center;
  transition: all var(--transition-base);
  cursor: pointer;
  position: relative;
  z-index: 1;
}

.device-import-content:hover {
  border-color: var(--color-accent);
  background: rgba(201, 169, 98, 0.05);
}

.device-import-icon {
  font-size: var(--font-size-3xl);
  margin-bottom: var(--spacing-lg);
  opacity: 0.5;
}

.device-import-text {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-xs);
}

.device-import-hint {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.device-import-selected {
  margin-top: var(--spacing-lg);
  padding: var(--spacing-sm);
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-md);
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
  z-index: 5;
}

.device-import-filename {
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  margin-right: var(--spacing-sm);
}

.device-import-remove {
  background: none;
  border: none;
  font-size: var(--font-size-lg);
  color: var(--color-text-secondary);
  cursor: pointer;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  z-index: 10;
  pointer-events: auto;
  outline: none;
  user-select: none;
  -webkit-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
}

.device-import-remove:hover {
  background: var(--color-bg-primary);
  color: var(--color-danger);
}

.device-import-template {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.device-import-template a {
  color: var(--color-accent);
  text-decoration: none;
}

.device-import-template a:hover {
  text-decoration: underline;
}

/* 导入结果对话框样式 */
.import-result-summary {
  display: flex;
  justify-content: center;
  gap: var(--spacing-2xl);
  padding: var(--spacing-lg);
  margin-bottom: var(--spacing-lg);
}

.import-result-success,
.import-result-failed {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--spacing-lg) var(--spacing-2xl);
  border-radius: var(--radius-lg);
  min-width: 100px;
}

.import-result-success {
  background: rgba(123, 163, 138, 0.1);
  border: 1px solid #7ba38a;
}

.import-result-failed {
  background: rgba(184, 92, 92, 0.1);
  border: 1px solid #b85c5c;
}

.import-result-count {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
}

.import-result-success .import-result-count {
  color: #7ba38a;
}

.import-result-failed .import-result-count {
  color: #b85c5c;
}

.import-result-label {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-top: var(--spacing-xs);
}

.import-result-list {
  margin-top: var(--spacing-lg);
}

.import-result-list-title {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-md);
}

.import-result-table {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
}

.import-result-table table {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--font-size-sm);
}

.import-result-table th,
.import-result-table td {
  padding: var(--spacing-sm) var(--spacing-md);
  text-align: left;
  border-bottom: 1px solid var(--color-border-light);
}

.import-result-table th {
  background: var(--color-bg-tertiary);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
  position: sticky;
  top: 0;
}

.import-result-table td {
  color: var(--color-text-primary);
}

.import-result-error {
  color: #b85c5c;
}

/* 按钮禁用状态 */
.luxury-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  pointer-events: none;
}

/* 自定义下拉框样式 */
.custom-select {
  position: relative;
  width: 100%;
  cursor: pointer;
}

.custom-select-value {
  padding: var(--spacing-sm) var(--spacing-md);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  background: var(--color-bg-primary);
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 40px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
}

.custom-select-icon {
  position: absolute;
  right: var(--spacing-md);
  top: 50%;
  transform: translateY(-50%);
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  pointer-events: none;
}

.custom-select-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  width: 100%;
  max-height: 160px;
  overflow-y: auto;
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-light);
  border-top: none;
  border-radius: 0 0 var(--radius-md) var(--radius-md);
  box-shadow: var(--shadow-md);
  z-index: 1000;
  margin-top: -1px;
  opacity: 0;
  transform: translateY(-8px);
  visibility: hidden;
  transition: all var(--transition-base);
}

.custom-select-dropdown.open {
  opacity: 1;
  transform: translateY(0);
  visibility: visible;
}

.custom-select-option {
  padding: var(--spacing-sm) var(--spacing-md);
  height: 32px;
  display: flex;
  align-items: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  transition: background var(--transition-fast);
}

.custom-select-option:hover {
  background: var(--color-bg-tertiary);
}

/* 自定义下拉框滚动条样式 */
.custom-select-dropdown::-webkit-scrollbar {
  width: 8px;
}

.custom-select-dropdown::-webkit-scrollbar-track {
  background: var(--color-bg-secondary);
  border-radius: 0 0 var(--radius-md) 0;
}

.custom-select-dropdown::-webkit-scrollbar-thumb {
  background: var(--color-border-light);
  border-radius: 4px;
}

.custom-select-dropdown::-webkit-scrollbar-thumb:hover {
  background: var(--color-text-secondary);
}
</style>
