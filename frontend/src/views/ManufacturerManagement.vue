<template>
  <div class="manufacturer-management">
    <div class="manufacturer-header">
      <button class="luxury-button luxury-button-accent" @click="showAddDialog = true">
        <span class="action-icon">+</span>
        新增厂商
      </button>
    </div>

    <!-- 新增厂商对话框 -->
    <div v-if="showAddDialog" class="dialog-overlay">
      <div class="dialog luxury-card-elevated" @click.stop>
        <div class="dialog-header">
          <h2 class="dialog-title">新增厂商</h2>
          <button class="dialog-close" @click="showAddDialog = false">×</button>
        </div>
        <div class="dialog-body">
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              厂商名称
            </label>
            <input 
              v-model="newManufacturer.name" 
              type="text" 
              class="luxury-input dialog-input"
              placeholder="请输入厂商名称（例如：huawei）"
              required
            >
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              设备类型
            </label>
            <div class="custom-select" @click="toggleNewDeviceTypeDropdown">
              <div class="custom-select-value">{{ getDeviceTypeName(newManufacturer.device_type) || '请选择设备类型' }}</div>
              <div class="custom-select-icon">▼</div>
              <div :class="['custom-select-dropdown', { open: newDeviceTypeDropdownOpen }]">
                <div 
                  v-for="type in deviceTypes" 
                  :key="type.value" 
                  class="custom-select-option"
                  @click.stop="selectNewDeviceType(type.value)"
                >
                  {{ type.label }}
                </div>
              </div>
            </div>
            <div class="form-hint">
              <span class="form-hint-required">*</span>
              如果没有对应的设备类型，请选择 Generic
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              进入配置模式命令
            </label>
            <textarea 
              v-model="newManufacturer.enter_config_command" 
              class="luxury-input dialog-input"
              placeholder="请输入进入配置模式的命令，每行一条命令"
              rows="3"
              required
            ></textarea>
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              保存配置命令
            </label>
            <textarea 
              v-model="newManufacturer.save_config_command" 
              class="luxury-input dialog-input"
              placeholder="请输入保存配置的命令，每行一条命令"
              rows="3"
              required
            ></textarea>
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              备份配置命令
            </label>
            <textarea 
              v-model="newManufacturer.backup_command" 
              class="luxury-input dialog-input"
              placeholder="请输入备份配置的命令，每行一条命令"
              rows="3"
              required
            ></textarea>
          </div>
        </div>
        <div class="dialog-footer">
          <button class="luxury-button luxury-button-outline dialog-button" @click="showAddDialog = false">
            取消
          </button>
          <button class="luxury-button luxury-button-accent dialog-button" @click="addManufacturer">
            保存
          </button>
        </div>
      </div>
    </div>

    <!-- 编辑厂商对话框 -->
    <div v-if="showEditDialog" class="dialog-overlay">
      <div class="dialog luxury-card-elevated" @click.stop>
        <div class="dialog-header">
          <h2 class="dialog-title">编辑厂商</h2>
          <button class="dialog-close" @click="showEditDialog = false">×</button>
        </div>
        <div class="dialog-body">
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              厂商名称
            </label>
            <input 
              v-model="editManufacturer.name" 
              type="text" 
              class="luxury-input dialog-input"
              placeholder="请输入厂商名称（例如：huawei）"
              required
            >
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              设备类型
            </label>
            <div class="custom-select" @click="toggleEditDeviceTypeDropdown">
              <div class="custom-select-value">{{ getDeviceTypeName(editManufacturer.device_type) || '请选择设备类型' }}</div>
              <div class="custom-select-icon">▼</div>
              <div :class="['custom-select-dropdown', { open: editDeviceTypeDropdownOpen }]">
                <div 
                  v-for="type in deviceTypes" 
                  :key="type.value" 
                  class="custom-select-option"
                  @click.stop="selectEditDeviceType(type.value)"
                >
                  {{ type.label }}
                </div>
              </div>
            </div>
            <div class="form-hint">
              <span class="form-hint-required">*</span>
              如果没有对应的设备类型，请选择 Generic
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              进入配置模式命令
            </label>
            <textarea 
              v-model="editManufacturer.enter_config_command" 
              class="luxury-input dialog-input"
              placeholder="请输入进入配置模式的命令，每行一条命令"
              rows="3"
              required
            ></textarea>
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              保存配置命令
            </label>
            <textarea 
              v-model="editManufacturer.save_config_command" 
              class="luxury-input dialog-input"
              placeholder="请输入保存配置的命令，每行一条命令"
              rows="3"
              required
            ></textarea>
          </div>
          <div class="form-group">
            <label class="form-label">
              <span class="form-label-required">*</span>
              备份配置命令
            </label>
            <textarea 
              v-model="editManufacturer.backup_command" 
              class="luxury-input dialog-input"
              placeholder="请输入备份配置的命令，每行一条命令"
              rows="3"
              required
            ></textarea>
          </div>
        </div>
        <div class="dialog-footer">
          <button class="luxury-button luxury-button-outline dialog-button" @click="showEditDialog = false">
            取消
          </button>
          <button class="luxury-button luxury-button-accent dialog-button" @click="updateManufacturer">
            保存
          </button>
        </div>
      </div>
    </div>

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

    <!-- 确认删除对话框 -->
    <div v-if="confirmDialogVisible" class="manufacturer-dialog-overlay">
      <div class="manufacturer-dialog luxury-card-elevated delete-confirm-dialog" @click.stop>
        <div class="manufacturer-dialog-header">
          <div>
            <h2 class="manufacturer-dialog-title">确认删除</h2>
            <p class="manufacturer-dialog-subtitle">确定要删除这个厂商吗？</p>
          </div>
          <button class="manufacturer-dialog-close" @click="closeConfirmDialog">×</button>
        </div>
        
        <div class="manufacturer-dialog-footer">
          <button class="luxury-button luxury-button-outline" @click="closeConfirmDialog">
            取消
          </button>
          <button class="luxury-button luxury-button-danger" @click="confirmDeleteManufacturer">
            确认删除
          </button>
        </div>
      </div>
    </div>

    <div class="manufacturer-list-container">
      <div class="manufacturer-list-header luxury-card">
        <div>厂商名称</div>
        <div>设备类型</div>
        <div>配置模式</div>
        <div>保存配置</div>
        <div>备份配置</div>
        <div>操作</div>
      </div>
      <div class="manufacturer-list">
        <div v-if="manufacturers.length === 0" class="manufacturer-empty">
          <div class="manufacturer-empty-icon"></div>
          <p class="manufacturer-empty-text">暂无厂商</p>
        </div>
        <div 
          v-for="manufacturer in manufacturers" 
          :key="manufacturer.id" 
          class="manufacturer-list-item luxury-card luxury-fade-in"
        >
          <div class="manufacturer-list-item-brand">
            <div class="manufacturer-brand-icon" :class="getBrandClass(manufacturer.name)">{{ getBrandInitial(manufacturer.name) }}</div>
            <span class="manufacturer-brand-text">{{ manufacturer.name }}</span>
          </div>
          <div class="manufacturer-list-item-device-type">{{ manufacturer.device_type }}</div>
          <div class="manufacturer-list-item-command">{{ manufacturer.enter_config_command }}</div>
          <div class="manufacturer-list-item-command">{{ manufacturer.save_config_command }}</div>
          <div class="manufacturer-list-item-command">{{ manufacturer.backup_command }}</div>
          <div class="manufacturer-list-item-actions">
            <button class="luxury-button luxury-button-green luxury-button-sm" @click="editManufacturerDialog(manufacturer)">
              编辑
            </button>
            <button class="luxury-button luxury-button-danger luxury-button-sm" @click="openConfirmDelete(manufacturer.id)">
              删除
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
import { getBrandInitial, getBrandClass } from '../utils/brandUtils'

const manufacturers = ref([])
const showAddDialog = ref(false)
const showEditDialog = ref(false)

// 常见设备类型列表
const deviceTypes = ref([
  { value: 'huawei', label: 'Huawei' },
  { value: 'hp_comware', label: 'H3C Comware' },
  { value: 'ruijie_os', label: 'Ruijie OS' },
  { value: 'hillstone_stoneos', label: 'Hillstone StoneOS' },
  { value: 'juniper_junos', label: 'Juniper Junos' },
  { value: 'generic', label: 'Generic' }
])

const newManufacturer = ref({
  name: '',
  device_type: 'huawei',
  enter_config_command: '',
  save_config_command: '',
  backup_command: 'display current-configuration'
})

const editManufacturer = ref({
  id: '',
  name: '',
  device_type: 'huawei',
  enter_config_command: '',
  save_config_command: '',
  backup_command: 'display current-configuration'
})

// 自定义下拉框相关
const newDeviceTypeDropdownOpen = ref(false)
const editDeviceTypeDropdownOpen = ref(false)

// 获取设备类型名称
const getDeviceTypeName = (deviceType) => {
  if (!deviceType) return ''
  const type = deviceTypes.value.find(t => t.value === deviceType)
  return type ? type.label : ''
}

// 切换新增设备类型下拉框
const toggleNewDeviceTypeDropdown = () => {
  newDeviceTypeDropdownOpen.value = !newDeviceTypeDropdownOpen.value
  editDeviceTypeDropdownOpen.value = false
}

// 切换编辑设备类型下拉框
const toggleEditDeviceTypeDropdown = () => {
  editDeviceTypeDropdownOpen.value = !editDeviceTypeDropdownOpen.value
  newDeviceTypeDropdownOpen.value = false
}

// 选择新增设备类型
const selectNewDeviceType = (deviceType) => {
  newManufacturer.value.device_type = deviceType
  newDeviceTypeDropdownOpen.value = false
}

// 选择编辑设备类型
const selectEditDeviceType = (deviceType) => {
  editManufacturer.value.device_type = deviceType
  editDeviceTypeDropdownOpen.value = false
}

// 成功提示框相关
const successMessageVisible = ref(false)
const successMessage = ref('')
const errorMessageVisible = ref(false)
const errorMessage = ref('')
const confirmDialogVisible = ref(false)
const manufacturerToDelete = ref(null)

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

const loadManufacturers = async () => {
  try {
    const response = await api.get('/manufacturers')
    manufacturers.value = response.data
  } catch (error) {
    console.error('加载厂商列表失败:', error)
  }
}

const addManufacturer = async () => {
  // 表单验证
  if (!newManufacturer.value.name) {
    showErrorMessage('厂商名称不能为空')
    return
  }
  if (!newManufacturer.value.enter_config_command) {
    showErrorMessage('进入配置模式命令不能为空')
    return
  }
  if (!newManufacturer.value.save_config_command) {
    showErrorMessage('保存配置命令不能为空')
    return
  }
  if (!newManufacturer.value.backup_command) {
    showErrorMessage('备份配置命令不能为空')
    return
  }
  
  try {
    await api.post('/manufacturers', newManufacturer.value)
    showSuccessMessage('厂商添加成功')
    showAddDialog.value = false
    newManufacturer.value = {
      name: '',
      enter_config_command: '',
      save_config_command: '',
      backup_command: 'show running-config'
    }
    await loadManufacturers()
  } catch (error) {
    console.error('添加厂商失败:', error)
    showErrorMessage('添加厂商失败: ' + (error.response?.data?.detail || '未知错误'))
  }
}

const editManufacturerDialog = (manufacturer) => {
  editManufacturer.value = {
    id: manufacturer.id,
    name: manufacturer.name,
    device_type: manufacturer.device_type || 'huawei',
    enter_config_command: manufacturer.enter_config_command,
    save_config_command: manufacturer.save_config_command,
    backup_command: manufacturer.backup_command || 'display current-configuration'
  }
  showEditDialog.value = true
}

const updateManufacturer = async () => {
  // 表单验证
  if (!editManufacturer.value.name) {
    showErrorMessage('厂商名称不能为空')
    return
  }
  if (!editManufacturer.value.enter_config_command) {
    showErrorMessage('进入配置模式命令不能为空')
    return
  }
  if (!editManufacturer.value.save_config_command) {
    showErrorMessage('保存配置命令不能为空')
    return
  }
  if (!editManufacturer.value.backup_command) {
    showErrorMessage('备份配置命令不能为空')
    return
  }
  
  try {
    await api.post(`/manufacturers/${editManufacturer.value.id}/update`, editManufacturer.value)
    showSuccessMessage('厂商更新成功')
    showEditDialog.value = false
    await loadManufacturers()
  } catch (error) {
    console.error('更新厂商失败:', error)
    showErrorMessage('更新厂商失败: ' + (error.response?.data?.detail || '未知错误'))
  }
}

const openConfirmDelete = (id) => {
  manufacturerToDelete.value = id
  confirmDialogVisible.value = true
}

const closeConfirmDialog = () => {
  confirmDialogVisible.value = false
  manufacturerToDelete.value = null
}

const confirmDeleteManufacturer = async () => {
  try {
    await api.post(`/manufacturers/${manufacturerToDelete.value}/delete`)
    showSuccessMessage('厂商删除成功')
    closeConfirmDialog()
    await loadManufacturers()
  } catch (error) {
    console.error('删除厂商失败:', error)
    showErrorMessage('删除厂商失败: ' + (error.response?.data?.detail || '未知错误'))
  }
}

onMounted(async () => {
  await loadManufacturers()
})
</script>

<style scoped>
.manufacturer-management {
  max-width: 1200px;
  margin: 0 auto;
}

.manufacturer-header {
  display: flex;
  justify-content: right;
  align-items: center;
  margin-bottom: var(--spacing-lg);
}

.manufacturer-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.manufacturer-list-container {
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  margin-top: var(--spacing-lg);
}

.manufacturer-list-header {
  display: grid;
  grid-template-columns: 120px 120px 1fr 1fr 1fr 120px;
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

.manufacturer-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.manufacturer-empty {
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

.manufacturer-empty-icon {
  width: 64px;
  height: 64px;
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
  margin-bottom: var(--spacing-lg);
  position: relative;
}

.manufacturer-empty-icon::before {
  content: '🏭';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: var(--font-size-2xl);
  opacity: 0.5;
}

.manufacturer-empty-text {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  margin: 0;
}

.manufacturer-list-item {
  display: grid;
  grid-template-columns: 120px 120px 1fr 1fr 1fr 120px;
  gap: var(--spacing-lg);
  align-items: center;
  padding: var(--spacing-lg);
  transition: all var(--transition-base);
  background: var(--color-bg-primary);
}

.manufacturer-list-item:hover {
  background: var(--color-bg-tertiary);
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
}

.manufacturer-list-item-brand {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.manufacturer-brand-icon {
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



.manufacturer-brand-icon.brand-huawei {
  background: linear-gradient(135deg, #c7000b 0%, #8b0000 100%);
}

.manufacturer-brand-icon.brand-h3c {
  background: linear-gradient(135deg, #0066cc 0%, #003366 100%);
}

.manufacturer-brand-icon.brand-juniper {
  background: linear-gradient(135deg, #6b3fa0 0%, #4a2b70 100%);
}

.manufacturer-brand-icon.brand-ruijie {
  background: linear-gradient(135deg, #0096dc 0%, #006699 100%);
}

.manufacturer-brand-icon.brand-default {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.manufacturer-brand-text {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.manufacturer-list-item-device-type {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.manufacturer-list-item-command {
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
  font-family: monospace;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.manufacturer-list-item-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.luxury-button-sm {
  padding: var(--spacing-xs) var(--spacing-sm);
  font-size: var(--font-size-xs);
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

.form-group {
  margin-bottom: var(--spacing-md);
}

.form-label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.form-label-required {
  color: var(--color-danger);
  margin-right: 4px;
  font-weight: var(--font-weight-semibold);
}

.form-hint {
  font-size: var(--font-size-xs);
  color: var(--color-danger);
  margin-top: var(--spacing-xs);
  font-style: italic;
}

.form-hint-required {
  color: var(--color-danger);
  margin-right: 4px;
  font-weight: var(--font-weight-semibold);
}

/* 对话框样式 */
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
  animation: fadeIn 0.3s ease-out;
}

.dialog {
  background: var(--color-bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  animation: slideInUp 0.3s ease-out;
  border: 1px solid var(--color-border-light);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-lg);
  border-bottom: 1px solid var(--color-border-light);
  background: var(--color-bg-secondary);
  border-radius: var(--radius-xl) var(--radius-xl) 0 0;
}

.dialog-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.dialog-close {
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

.dialog-close:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  transform: scale(1.1);
}

.dialog-body {
  padding: var(--spacing-lg);
  overflow-y: auto;
  flex: 1;
}

.dialog-input {
  width: 100%;
  padding: var(--spacing-md);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  transition: all var(--transition-base);
  background: var(--color-bg-primary);
}

.dialog-input:focus {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(var(--color-accent-rgb), 0.1);
  background: var(--color-bg-secondary);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  border-top: 1px solid var(--color-border-light);
  background: var(--color-bg-secondary);
  border-radius: 0 0 var(--radius-xl) var(--radius-xl);
}

.dialog-button {
  min-width: 80px;
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--radius-md);
  font-weight: var(--font-weight-medium);
  transition: all var(--transition-base);
  cursor: pointer;
}

.dialog-button:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
}

/* 动画效果 */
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

/* 响应式设计 */
@media (max-width: 768px) {
  .dialog {
    width: 95%;
    margin: 20px;
  }
  
  .dialog-header,
  .dialog-body,
  .dialog-footer {
    padding: var(--spacing-md);
  }
  
  .dialog-footer {
    flex-direction: column;
  }
  
  .dialog-button {
    width: 100%;
    text-align: center;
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
  background: rgba(184, 92, 92, 0.9);
  color: white;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  backdrop-filter: blur(10px);
}

.error-toast-icon {
  font-size: var(--font-size-lg);
  font-weight: bold;
}

.error-toast-message {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
}

/* 确认删除对话框样式 */
.manufacturer-dialog-overlay {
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
}

.manufacturer-dialog {
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.manufacturer-dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-xl);
}

.manufacturer-dialog-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0 0 var(--spacing-xs) 0;
}

.manufacturer-dialog-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.manufacturer-dialog-close {
  background: none;
  border: none;
  font-size: var(--font-size-2xl);
  color: var(--color-text-secondary);
  cursor: pointer;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.manufacturer-dialog-close:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
}

.manufacturer-dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-md);
  padding: var(--spacing-xl);
}

.delete-confirm-dialog {
  max-width: 500px;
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

@media (max-width: 1200px) {
  .manufacturer-list-header,
  .manufacturer-list-item {
    grid-template-columns: 100px 100px 1fr 1fr 1fr 100px;
  }
}

@media (max-width: 768px) {
  .manufacturer-list-container {
    overflow-x: auto;
  }
  
  .manufacturer-list-header,
  .manufacturer-list-item {
    min-width: 800px;
  }
  
  .manufacturer-header {
    flex-direction: column;
    align-items: stretch;
    gap: var(--spacing-md);
  }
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