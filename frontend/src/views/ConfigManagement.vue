<template>
  <div class="config-management">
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
    
    <div class="config-list-container">
      <div class="config-list-header luxury-card">
        <div class="config-list-header-brand">厂商</div>
        <div class="config-list-header-name">设备名称</div>
        <div class="config-list-header-ip">IP地址</div>
        <div class="config-list-header-backups">备份数量</div>
        <div class="config-list-header-actions">操作</div>
      </div>

      <div class="config-list">
        <div v-if="devices.length === 0" class="config-empty">
          <div class="config-empty-icon"></div>
          <p class="config-empty-text">暂无配置</p>
        </div>
        <div 
          v-else
          v-for="device in devices" 
          :key="device.id" 
          class="config-list-item luxury-card luxury-fade-in"
        >
          <div class="config-list-item-brand">
            <div class="config-device-icon" :class="getBrandClass(device.manufacturer?.name)">{{ getBrandInitial(device.manufacturer?.name) }}</div>
            <span class="config-brand-text">{{ device.manufacturer?.name || '未知厂商' }}</span>
          </div>
          <div class="config-list-item-name">{{ device.name }}</div>
          <div class="config-list-item-ip">{{ device.ip }}</div>
          <div class="config-list-item-backups">
            <span class="luxury-tag luxury-tag-accent">{{ getBackupCount(device.id) }} 个备份</span>
          </div>
          <div class="config-list-item-actions">
            <button class="luxury-button luxury-button-accent luxury-button-sm" @click="openConfigCompare(device)">
              <span class="config-action-icon">⚡</span>
              配置对比
            </button>
            <button class="luxury-button luxury-button-green luxury-button-sm" @click="viewBackups(device)">
              <span class="config-action-icon">📋</span>
              查看备份
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 配置对比对话框 -->
    <div v-if="compareDialogVisible" class="config-dialog-overlay" @click="closeCompareDialog">
      <div class="config-dialog luxury-card-elevated" @click.stop>
        <div class="config-dialog-header">
          <div>
            <h2 class="config-dialog-title">配置对比</h2>
            <p class="config-dialog-subtitle">{{ currentDevice?.name }}</p>
          </div>
          <button class="config-dialog-close" @click="closeCompareDialog">×</button>
        </div>
        
        <div class="config-dialog-body">
          <div class="config-compare-selectors">
            <div class="config-compare-selector">
              <label class="config-compare-label">版本 1</label>
              <div class="custom-select" @click="toggleDropdown('version1')">
                <div class="custom-select-value">{{ getBackupName(compareForm.version1) || '选择版本' }}</div>
                <div class="custom-select-icon">▼</div>
                <div v-if="dropdownOpen === 'version1'" class="custom-select-dropdown">
                  <div 
                    v-for="backup in backups" 
                    :key="backup.id" 
                    class="custom-select-option"
                    @click.stop="selectBackup('version1', backup.id)"
                  >
                    {{ backup.backup_name }}
                  </div>
                </div>
              </div>
            </div>
            
            <div class="config-compare-divider">
              <span class="config-compare-divider-icon">↔</span>
            </div>
            
            <div class="config-compare-selector">
              <label class="config-compare-label">版本 2</label>
              <div class="custom-select" @click="toggleDropdown('version2')">
                <div class="custom-select-value">{{ getBackupName(compareForm.version2) || '选择版本' }}</div>
                <div class="custom-select-icon">▼</div>
                <div v-if="dropdownOpen === 'version2'" class="custom-select-dropdown">
                  <div 
                    v-for="backup in backups" 
                    :key="backup.id" 
                    class="custom-select-option"
                    @click.stop="selectBackup('version2', backup.id)"
                  >
                    {{ backup.backup_name }}
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <div class="config-compare-actions">
            <button class="luxury-button luxury-button-accent" @click="compareConfig">
              开始对比
            </button>
          </div>
          
          <div v-if="compareResult" class="config-compare-result">
            <div class="config-compare-result-header">
              <h3 class="config-compare-result-title">对比结果</h3>
              <div class="config-compare-stats">
                <span class="config-compare-stat config-compare-stat-added">
                  + {{ getStatCount('added') }} 新增
                </span>
                <span class="config-compare-stat config-compare-stat-removed">
                  - {{ getStatCount('removed') }} 删除
                </span>
              </div>
            </div>
            
            <div class="config-compare-content github-style">
              <div class="config-compare-header">
                <div class="config-compare-version">
                  {{ compareResult.version1.name }}
                </div>
                <div class="config-compare-version">
                  {{ compareResult.version2.name }}
                </div>
              </div>
              <div class="config-compare-panels">
                <!-- 左侧：配置一 -->
                <div class="config-compare-panel config-compare-panel-left">
                  <div class="config-panel-header">
                    <h4>版本 1</h4>
                  </div>
                  <div class="config-panel-content" ref="panelLeft" @scroll="syncScroll('left')">
                    <div 
                      v-for="(line, index) in compareResult.version1.content" 
                      :key="'v1-' + index" 
                      class="config-line"
                      :class="getLineClass(index, 'v1')"
                      @click="scrollToLine(index, 'v1')"
                      :style="{ cursor: getLineClass(index, 'v1') !== 'config-line-unchanged' ? 'pointer' : 'default' }"
                      :data-line-index="`v1-${index}`"
                    >
                      <span class="config-line-number">{{ index + 1 }}</span>
                      <span class="config-line-content">{{ line }}</span>
                    </div>
                  </div>
                </div>
                
                <!-- 右侧：配置二 -->
                <div class="config-compare-panel config-compare-panel-right">
                  <div class="config-panel-header">
                    <h4>版本 2</h4>
                  </div>
                  <div class="config-panel-content" ref="panelRight" @scroll="syncScroll('right')">
                    <div 
                      v-for="(line, index) in compareResult.version2.content" 
                      :key="'v2-' + index" 
                      class="config-line"
                      :class="getLineClass(index, 'v2')"
                      @click="scrollToLine(index, 'v2')"
                      :style="{ cursor: getLineClass(index, 'v2') !== 'config-line-unchanged' ? 'pointer' : 'default' }"
                      :data-line-index="`v2-${index}`"
                    >
                      <span class="config-line-number">{{ index + 1 }}</span>
                      <span class="config-line-content">{{ line }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 查看备份对话框 -->
    <div v-if="viewBackupDialogVisible" class="config-dialog-overlay" @click="closeViewBackupDialog">
      <div class="config-dialog luxury-card-elevated" @click.stop>
        <div class="config-dialog-header">
          <div>
            <h2 class="config-dialog-title">备份列表</h2>
            <p class="config-dialog-subtitle">{{ currentDevice?.name }}</p>
          </div>
          <button class="config-dialog-close" @click="closeViewBackupDialog">×</button>
        </div>
        
        <!-- 备份列表操作栏 -->
        <div class="backup-list-header">
          <template v-if="!isDeleteMode && !isExportMode">
            <div class="backup-list-header-left"></div>
            <div class="backup-list-header-actions">
              <button 
                class="luxury-button luxury-button-sm luxury-button-outline" 
                @click="enterExportMode"
              >
                <span class="config-action-icon">📥</span>
                导出备份
              </button>
              <button 
                class="luxury-button luxury-button-sm luxury-button-danger" 
                @click="enterDeleteMode"
              >
                <span class="config-action-icon">🗑️</span>
                删除备份
              </button>
            </div>
          </template>
          <template v-else-if="isDeleteMode">
            <label class="backup-list-select-all">
              <input 
                type="checkbox" 
                :checked="allSelected" 
                @change="toggleSelectAll"
                class="backup-list-checkbox"
              />
              <span>全选</span>
            </label>
            <div class="backup-list-header-actions">
              <button 
                class="luxury-button luxury-button-sm" 
                @click="exitDeleteMode"
              >
                <span class="config-action-icon">✖️</span>
                取消
              </button>
              <button 
                class="luxury-button luxury-button-sm luxury-button-danger" 
                @click="openBatchDeleteDialog"
                :disabled="selectedBackups.length === 0"
              >
                <span class="config-action-icon">🗑️</span>
                删除 ({{ selectedBackups.length }})
              </button>
            </div>
          </template>
          <template v-else>
            <label class="backup-list-select-all">
              <input 
                type="checkbox" 
                :checked="allSelected" 
                @change="toggleSelectAll"
                class="backup-list-checkbox"
              />
              <span>全选</span>
            </label>
            <div class="backup-list-header-actions">
              <button 
                class="luxury-button luxury-button-sm" 
                @click="exitExportMode"
              >
                <span class="config-action-icon">✖️</span>
                取消
              </button>
              <button 
                class="luxury-button luxury-button-sm luxury-button-accent" 
                @click="exportSelectedBackups"
                :disabled="selectedBackups.length === 0"
              >
                <span class="config-action-icon">📥</span>
                导出 ({{ selectedBackups.length }})
              </button>
            </div>
          </template>
        </div>
        
        <div class="config-dialog-body">
          <div class="backup-list">
            <div v-if="deviceBackupsList.length === 0" class="backup-list-empty">
              <div class="backup-list-empty-icon">📄</div>
              <div class="backup-list-empty-text">暂无备份</div>
              <div class="backup-list-empty-subtext">执行备份操作后将显示在此处</div>
            </div>
            <div v-else>
              <div class="backup-list-items">
                <div 
                  v-for="(backup, index) in deviceBackupsList" 
                  :key="backup.id" 
                  class="backup-list-item luxury-card luxury-hover-lift"
                  :class="{ 'selection-mode': isDeleteMode || isExportMode }"
                  :style="{ animationDelay: `${index * 50}ms` }"
                >
                  <label v-if="isDeleteMode || isExportMode" class="backup-list-item-checkbox">
                    <input 
                      type="checkbox" 
                      :checked="selectedBackups.includes(backup.id)"
                      @change="toggleSelectBackup(backup.id)"
                      class="backup-list-checkbox"
                    />
                  </label>
                  <div class="backup-list-item-icon">
                    <span class="backup-icon">💾</span>
                  </div>
                  <div class="backup-list-item-info">
                    <h4 class="backup-list-item-name">{{ backup.backup_name }}</h4>
                    <div class="backup-list-item-meta">
                      <span class="backup-list-item-time">{{ formatBackupTime(backup.backup_time) }}</span>
                      <span class="backup-list-item-size">{{ getBackupSize(backup.backup_content) }}</span>
                    </div>
                  </div>
                  <div class="backup-list-item-actions">
                    <button class="luxury-button luxury-button-sm luxury-button-green" @click="viewBackupContent(backup)">
                      <span class="config-action-icon">📄</span>
                      查看内容
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 备份内容对话框 -->
    <div v-if="backupContentDialogVisible" class="config-dialog-overlay" @click="closeBackupContentDialog">
      <div class="config-dialog luxury-card-elevated backup-content-dialog" @click.stop>
        <div class="config-dialog-header">
          <div>
            <h2 class="config-dialog-title">备份内容</h2>
            <p class="config-dialog-subtitle">{{ selectedBackup?.backup_name }}</p>
          </div>
          <div class="config-dialog-header-actions">
            <button class="luxury-button luxury-button-sm luxury-button-outline" @click="copyBackupContent">
              <span class="config-action-icon">📋</span>
              {{ copySuccess ? '已复制' : '复制内容' }}
            </button>
            <button class="config-dialog-close" @click="closeBackupContentDialog">×</button>
          </div>
        </div>
        
        <div class="config-dialog-body">
          <div class="backup-content">
            <div class="backup-content-header">
              <div class="backup-content-meta">
                <span class="backup-content-size">{{ getBackupSize(backupContent) }}</span>
                <span class="backup-content-line-count">{{ getLineCount(backupContent) }} 行</span>
              </div>
            </div>
            <pre class="backup-content-code">{{ backupContent }}</pre>
          </div>
        </div>
      </div>
    </div>

    <!-- 删除确认对话框 -->
    <div v-if="deleteConfirmDialogVisible" class="config-dialog-overlay" @click="closeDeleteConfirmDialog">
      <div class="config-dialog luxury-card-elevated delete-confirm-dialog" @click.stop>
        <div class="config-dialog-header">
          <div>
            <h2 class="config-dialog-title">确认删除</h2>
            <p class="config-dialog-subtitle">{{ deleteConfirmMessage }}</p>
          </div>
          <button class="config-dialog-close" @click="closeDeleteConfirmDialog">×</button>
        </div>
        
        <div class="config-dialog-footer">
          <button class="luxury-button luxury-button-outline" @click="closeDeleteConfirmDialog">
            取消
          </button>
          <button class="luxury-button luxury-button-danger" @click="confirmDelete">
            确认删除
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import api from '../utils/api'
import { getBrandInitial, getBrandLabel, getBrandClass } from '../utils/brandUtils'

const devices = ref([])
const backups = ref([])
const deviceBackups = ref({})
const compareDialogVisible = ref(false)
const currentDevice = ref(null)
const compareForm = ref({
  version1: '',
  version2: ''
})
const compareResult = ref(null)
const panelLeft = ref(null)
const panelRight = ref(null)

// 自定义下拉框相关
const dropdownOpen = ref(null)

// 切换下拉框显示/隐藏
const toggleDropdown = (version) => {
  if (dropdownOpen.value === version) {
    dropdownOpen.value = null
  } else {
    dropdownOpen.value = version
  }
}

// 选择备份
const selectBackup = (version, backupId) => {
  compareForm.value[version] = backupId
  dropdownOpen.value = null
}

// 根据备份ID获取备份名称
const getBackupName = (backupId) => {
  if (!backupId) return ''
  const backup = backups.value.find(b => b.id === backupId)
  return backup ? backup.backup_name : ''
}

// 查看备份相关
const viewBackupDialogVisible = ref(false)
const backupContentDialogVisible = ref(false)
const deviceBackupsList = ref([])
const selectedBackup = ref(null)
const backupContent = ref('')
const copySuccess = ref(false)

// 批量操作相关
const isDeleteMode = ref(false)
const isExportMode = ref(false)
const selectedBackups = ref([])
const allSelected = computed(() => {
  return deviceBackupsList.value.length > 0 && 
         selectedBackups.value.length === deviceBackupsList.value.length
})

const enterDeleteMode = () => {
  isDeleteMode.value = true
  isExportMode.value = false
  selectedBackups.value = []
}

const exitDeleteMode = () => {
  isDeleteMode.value = false
  selectedBackups.value = []
}

const enterExportMode = () => {
  isExportMode.value = true
  isDeleteMode.value = false
  selectedBackups.value = []
}

const exitExportMode = () => {
  isExportMode.value = false
  selectedBackups.value = []
}

const toggleSelectBackup = (backupId) => {
  const index = selectedBackups.value.indexOf(backupId)
  if (index > -1) {
    selectedBackups.value.splice(index, 1)
  } else {
    selectedBackups.value.push(backupId)
  }
}

const toggleSelectAll = () => {
  if (allSelected.value) {
    selectedBackups.value = []
  } else {
    selectedBackups.value = deviceBackupsList.value.map(backup => backup.id)
  }
}

// 删除确认对话框相关
const deleteConfirmDialogVisible = ref(false)
const deleteConfirmMessage = ref('')
const backupToDelete = ref(null)
const isBatchDelete = ref(false)

const loadDevices = async () => {
  try {
    const response = await api.get('/devices')
    devices.value = response.data
    // 为每个设备加载备份数据
    for (const device of devices.value) {
      await loadDeviceBackups(device.id)
    }
  } catch (error) {
    console.error('加载设备失败:', error)
  }
}

const loadDeviceBackups = async (deviceId) => {
  try {
    const response = await api.get(`/backups?device_id=${deviceId}`)
    deviceBackups.value[deviceId] = response.data
  } catch (error) {
    console.error('加载设备备份失败:', error)
    deviceBackups.value[deviceId] = []
  }
}

const getBackupCount = (deviceId) => {
  return deviceBackups.value[deviceId]?.length || 0
}

const openConfigCompare = (device) => {
  currentDevice.value = device
  compareForm.value = {
    version1: '',
    version2: ''
  }
  compareResult.value = null
  compareDialogVisible.value = true
  
  loadBackups(device.id)
}

const closeCompareDialog = () => {
  compareDialogVisible.value = false
  currentDevice.value = null
  compareResult.value = null
}

const loadBackups = async (deviceId) => {
  try {
    const response = await api.get(`/backups?device_id=${deviceId}`)
    // 按照备份时间倒序排序，显示所有备份
    backups.value = response.data
      .sort((a, b) => new Date(b.backup_time) - new Date(a.backup_time))
  } catch (error) {
    console.error('加载备份失败:', error)
  }
}

const compareConfig = async () => {
  if (!compareForm.value.version1 || !compareForm.value.version2) {
    alert('请选择两个版本进行对比')
    return
  }
  
  try {
    const response = await api.post('/compare', compareForm.value)
    compareResult.value = response.data
  } catch (error) {
    console.error('对比失败:', error)
  }
}

const getLineClass = (index, version) => {
  if (!compareResult.value || !compareResult.value.diff) {
    return ''
  }
  
  for (const diff of compareResult.value.diff) {
    if (version === 'v1' && diff.line1 === index) {
      return `config-line-${diff.type}`
    } else if (version === 'v2' && diff.line2 === index) {
      return `config-line-${diff.type}`
    }
  }
  
  return 'config-line-unchanged'
}

const scrollToLine = (index, version) => {
  // 只处理新增或删除的行
  const lineClass = getLineClass(index, version)
  if (lineClass === 'config-line-unchanged') {
    return
  }
  
  // 找到对应的行元素
  const lineElement = document.querySelector(`[data-line-index="${version}-${index}"]`)
  if (lineElement) {
    lineElement.scrollIntoView({
      behavior: 'smooth',
      block: 'center'
    })
    
    // 添加临时高亮效果
    lineElement.classList.add('config-line-highlight')
    setTimeout(() => {
      lineElement.classList.remove('config-line-highlight')
    }, 1000)
  }
}

// 同步滚动功能
let isScrolling = false

const syncScroll = (source) => {
  if (isScrolling) return
  
  isScrolling = true
  
  try {
    if (source === 'left' && panelLeft.value && panelRight.value) {
      panelRight.value.scrollTop = panelLeft.value.scrollTop
    } else if (source === 'right' && panelLeft.value && panelRight.value) {
      panelLeft.value.scrollTop = panelRight.value.scrollTop
    }
  } catch (error) {
    console.error('同步滚动失败:', error)
  } finally {
    setTimeout(() => {
      isScrolling = false
    }, 10)
  }
}

const viewBackupHistory = (device) => {
  console.log('查看备份历史:', device)
}

const getStatCount = (type) => {
  if (!compareResult.value || !compareResult.value.diff) return 0
  return compareResult.value.diff.filter(line => line.type === type).length
}

const getLineIndicator = (type) => {
  const indicators = {
    added: '+',
    removed: '-',
    modified: '~'
  }
  return indicators[type] || ' '
}

const getLeftContent = (line) => {
  if (line.type === 'removed' || line.type === 'unchanged') {
    return line.content
  }
  return ''
}

const getRightContent = (line) => {
  if (line.type === 'added' || line.type === 'unchanged') {
    return line.content
  }
  return ''
}

// 查看设备备份
const viewBackups = (device) => {
  currentDevice.value = device
  viewBackupDialogVisible.value = true
  // 获取设备备份列表并按照备份时间倒序排序
  const backups = deviceBackups.value[device.id] || []
  // 按照备份时间倒序排序，最新的备份显示在最前面
  deviceBackupsList.value = backups.sort((a, b) => new Date(b.backup_time) - new Date(a.backup_time))
}

// 查看备份内容
const viewBackupContent = async (backup) => {
  selectedBackup.value = backup
  backupContentDialogVisible.value = true
  
  try {
    const response = await api.get(`/backups/${backup.id}`)
    backupContent.value = response.data.backup_content
  } catch (error) {
    console.error('获取备份内容失败:', error)
    backupContent.value = '获取备份内容失败'
  }
}

// 关闭查看备份对话框
const closeViewBackupDialog = () => {
  viewBackupDialogVisible.value = false
  currentDevice.value = null
  deviceBackupsList.value = []
  selectedBackups.value = []
  isDeleteMode.value = false
  isExportMode.value = false
}

// 导出选中的备份（每个备份独立文件）
const exportSelectedBackups = async () => {
  if (selectedBackups.value.length === 0) return
  
  try {
    // 获取选中的备份数据
    const selectedBackupItems = deviceBackupsList.value.filter(backup => 
      selectedBackups.value.includes(backup.id)
    )
    
    // 逐个导出每个备份为独立文件
    selectedBackupItems.forEach(backup => {
      const content = backup.backup_content
      const filename = `${backup.backup_name}.txt`
      downloadFile(content, filename)
    })
    
    // 导出完成后退出导出模式
    selectedBackups.value = []
    isExportMode.value = false
    showSuccessMessage(`成功导出 ${selectedBackupItems.length} 个备份`)
  } catch (error) {
    console.error('导出备份失败:', error)
    showErrorMessage('导出备份失败，请稍后重试')
  }
}

// 下载单个文件
const downloadFile = (content, filename) => {
  // 将 LF 换行转为 CRLF，兼容 Win7 记事本
  const winContent = content.replace(/\r\n/g, '\n').replace(/\n/g, '\r\n')
  const blob = new Blob([winContent], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

// 下载 ZIP 文件
const downloadZip = async (files, zipFilename) => {
  // 创建 ZIP 内容
  let zipContent = ''
  files.forEach(file => {
    zipContent += `=== ${file.name} ===\n`
    zipContent += file.content
    zipContent += '\n\n'
  })
  
  // 下载为 txt 文件（如果需要真正的 ZIP，需要引入 JSZip 库）
  downloadFile(zipContent, zipFilename.replace('.zip', '.txt'))
}

// 关闭备份内容对话框
const closeBackupContentDialog = () => {
  backupContentDialogVisible.value = false
  selectedBackup.value = null
  backupContent.value = ''
}

// 格式化备份时间
const formatBackupTime = (timeString) => {
  const date = new Date(timeString)
  return date.toLocaleString('zh-CN')
}

// 计算备份大小
const getBackupSize = (content) => {
  if (!content) return '0 B'
  const bytes = new Blob([content]).size
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(2)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

// 计算备份行数
const getLineCount = (content) => {
  if (!content) return 0
  return content.split('\n').length
}

// 复制备份内容
const copyBackupContent = async () => {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(backupContent.value)
    } else {
      // 降级方案：使用 document.execCommand('copy')
      const textArea = document.createElement('textarea')
      textArea.value = backupContent.value
      textArea.style.position = 'fixed'
      textArea.style.left = '-999999px'
      textArea.style.top = '-999999px'
      document.body.appendChild(textArea)
      textArea.focus()
      textArea.select()
      document.execCommand('copy')
      document.body.removeChild(textArea)
    }
    copySuccess.value = true
    setTimeout(() => {
      copySuccess.value = false
    }, 2000)
  } catch (error) {
    console.error('复制失败:', error)
  }
}

// 成功提示框相关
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

// 打开批量删除对话框
const openBatchDeleteDialog = () => {
  if (selectedBackups.value.length === 0) return
  isBatchDelete.value = true
  deleteConfirmMessage.value = `确定要删除选中的 ${selectedBackups.value.length} 个备份吗？`
  deleteConfirmDialogVisible.value = true
}

// 删除单个备份
const deleteBackup = (backup) => {
  backupToDelete.value = backup
  isBatchDelete.value = false
  deleteConfirmMessage.value = `确定要删除备份 "${backup.backup_name}" 吗？`
  deleteConfirmDialogVisible.value = true
}

// 关闭删除确认对话框
const closeDeleteConfirmDialog = () => {
  deleteConfirmDialogVisible.value = false
  backupToDelete.value = null
  deleteConfirmMessage.value = ''
  isBatchDelete.value = false
}

// 确认删除
const confirmDelete = async () => {
  try {
    if (isBatchDelete.value) {
      // 批量删除
      const deleteCount = selectedBackups.value.length
      for (const backupId of selectedBackups.value) {
        await api.post(`/backups/${backupId}/delete`)
      }
      // 从本地列表中移除选中的备份
      deviceBackupsList.value = deviceBackupsList.value.filter(item => !selectedBackups.value.includes(item.id))
      // 更新deviceBackups对象
      deviceBackups.value[currentDevice.value.id] = deviceBackupsList.value
      // 清空选中列表并退出删除模式
      selectedBackups.value = []
      isDeleteMode.value = false
      showSuccessMessage(`成功删除 ${deleteCount} 个备份`)
    } else {
      // 单个删除
      if (!backupToDelete.value) return
      await api.post(`/backups/${backupToDelete.value.id}/delete`)
      // 从本地列表中移除备份
      deviceBackupsList.value = deviceBackupsList.value.filter(item => item.id !== backupToDelete.value.id)
      // 更新deviceBackups对象
      deviceBackups.value[currentDevice.value.id] = deviceBackupsList.value
      showSuccessMessage('备份删除成功')
    }
    closeDeleteConfirmDialog()
  } catch (error) {
    console.error('删除备份失败:', error)
    showErrorMessage('删除备份失败，请稍后重试')
  }
}

onMounted(() => {
  loadDevices()
})
</script>

<style scoped>
.config-management {
  max-width: 1200px;
  margin: 0 auto;
}

.config-list-container {
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.config-list-header {
  display: grid;
  grid-template-columns: 120px 1fr 150px 120px 250px;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border-light);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.config-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.config-empty {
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

.config-empty-icon {
  width: 64px;
  height: 64px;
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
  margin-bottom: var(--spacing-lg);
  position: relative;
}

.config-empty-icon::before {
  content: '⚙️';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: var(--font-size-3xl);
  opacity: 0.5;
}

.config-empty-text {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.config-empty-subtext {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  text-align: center;
  margin: 0;
}

.config-list-item {
  display: grid;
  grid-template-columns: 120px 1fr 150px 120px 250px;
  gap: var(--spacing-md);
  align-items: center;
  padding: var(--spacing-lg);
  transition: all var(--transition-base);
}

.config-list-item:hover {
  background: var(--color-bg-tertiary);
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
}

.config-list-item-brand {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.config-device-icon {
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

.config-device-icon.brand-cisco {
  background: linear-gradient(135deg, #00bceb 0%, #005073 100%);
}

.config-device-icon.brand-huawei {
  background: linear-gradient(135deg, #c7000b 0%, #8b0000 100%);
}

.config-device-icon.brand-h3c {
  background: linear-gradient(135deg, #0066cc 0%, #003366 100%);
}

.config-device-icon.brand-juniper {
  background: linear-gradient(135deg, #6b3fa0 0%, #4a2b70 100%);
}

.config-device-icon.brand-ruijie {
  background: linear-gradient(135deg, #0096dc 0%, #006699 100%);
}

.config-device-icon.brand-default {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.config-brand-text {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.config-list-item-name {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.config-list-item-ip {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  font-family: monospace;
}

.config-list-item-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.luxury-button-sm {
  padding: var(--spacing-xs) var(--spacing-sm);
  font-size: var(--font-size-xs);
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.luxury-button-danger {
  background: linear-gradient(135deg, #a6463c 0%, #c0392b 100%);
  color: white;
  border: none;
  transition: all var(--transition-base);
}

.luxury-button-danger:hover {
  background: linear-gradient(135deg, #c0392b 0%, #a93226 100%);
  /* transform: translateY(-1px); */
  box-shadow: var(--shadow-sm);
}

.config-action-icon {
  transition: transform var(--transition-base);
  font-size: var(--font-size-sm);
}

.luxury-button:hover .config-action-icon {
  transform: scale(1.1);
}



.config-dialog-overlay {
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

.config-dialog {
  width: 100%;
  max-width: 800px;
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

.config-dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-xl);
}

.config-dialog-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0 0 var(--spacing-xs) 0;
}

.config-dialog-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.config-dialog-close {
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

.config-dialog-close:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
}

.config-dialog-body {
  padding: var(--spacing-xl);
  overflow-y: auto;
  flex: 1;
}

.config-compare-selectors {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
  margin-bottom: var(--spacing-xl);
}

.config-compare-selector {
  flex: 1;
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
  max-height: 160px; /* 限制显示5个选项 */
  overflow-y: auto;
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-light);
  border-top: none;
  border-radius: 0 0 var(--radius-md) var(--radius-md);
  box-shadow: var(--shadow-md);
  z-index: 1000;
  margin-top: -1px;
}

.custom-select-option {
  padding: var(--spacing-sm) var(--spacing-md);
  height: 32px; /* 固定高度，确保5个选项正好填满 */
  display: flex;
  align-items: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-size: var(--font-size-sm);
}

.custom-select-option:hover {
  background: var(--color-bg-tertiary);
}

/* 自定义下拉框滚动条样式 */
.custom-select-dropdown::-webkit-scrollbar {
  width: 8px;
}

.custom-select-dropdown::-webkit-scrollbar-track {
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
}

.custom-select-dropdown::-webkit-scrollbar-thumb {
  background: var(--color-border-light);
  border-radius: var(--radius-full);
  transition: background var(--transition-base);
}

.custom-select-dropdown::-webkit-scrollbar-thumb:hover {
  background: var(--color-accent);
}

/* 针对Firefox的滚动条样式 */
@-moz-document url-prefix() {
  .custom-select-dropdown {
    scrollbar-width: thin;
    scrollbar-color: var(--color-border-light) var(--color-bg-tertiary);
  }
}

.config-compare-label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.config-compare-divider {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
  flex-shrink: 0;
}

.config-compare-divider-icon {
  font-size: var(--font-size-lg);
  color: var(--color-accent);
}

.config-compare-actions {
  display: flex;
  justify-content: flex-end;
  margin-bottom: var(--spacing-xl);
  padding-bottom: var(--spacing-lg);
  border-bottom: 1px solid var(--color-border-light);
}

.config-compare-result {
  margin-top: var(--spacing-xl);
}

.config-compare-result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-lg);
  padding-bottom: var(--spacing-lg);
  border-bottom: 1px solid var(--color-border-light);
}

.config-compare-result-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.config-compare-stats {
  display: flex;
  gap: var(--spacing-md);
}

.config-compare-stat {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-full);
}

.config-compare-stat-added {
  background: rgba(92, 141, 109, 0.1);
  color: var(--color-success);
}

.config-compare-stat-removed {
  background: rgba(184, 92, 92, 0.1);
  color: var(--color-danger);
}

.config-compare-stat-modified {
  background: rgba(201, 169, 98, 0.1);
  color: var(--color-warning);
}

.config-compare-content.github-style {
  background: var(--color-bg-primary);
  border: 1px solid #e1e4e8;
  border-radius: 3px;
  overflow: hidden;
}

.config-compare-header {
  background: #f6f8fa;
  border-bottom: 1px solid #e1e4e8;
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-xs);
  text-transform: uppercase;
  color: var(--color-text-secondary);
  display: flex;
}

.config-compare-version {
  flex: 1;
  padding: var(--spacing-xs) var(--spacing-md);
  text-align: center;
}

.config-compare-panels {
  display: flex;
  height: 400px;
}

.config-compare-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #e1e4e8;
}

.config-compare-panel:last-child {
  border-right: none;
}

.config-panel-header {
  background: #f6f8fa;
  border-bottom: 1px solid #e1e4e8;
  padding: var(--spacing-xs) var(--spacing-md);
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
}

.config-panel-content {
  flex: 1;
  overflow-y: auto;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  font-size: 12px;
  line-height: 1.5;
}

.config-line {
  display: flex;
  align-items: flex-start;
  padding: 0;
  border-bottom: 1px solid #f0f0f0;
  transition: background var(--transition-base);
}

.config-line:hover {
  background: #f6f8fa;
}

.config-line-number {
  width: 60px;
  text-align: right;
  color: #6a737d;
  padding: 2px 8px;
  flex-shrink: 0;
  font-size: 11px;
  border-right: 1px solid #e1e4e8;
  background: #f6f8fa;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
}

.config-line-content {
  flex: 1;
  white-space: pre-wrap;
  word-break: break-all;
  padding: 2px 12px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
}

.config-line-added {
  background: rgba(34, 134, 58, 0.15);
}

.config-line-removed {
  background-color: #b92626;
}

.config-line-removed:hover {
  background-color: #a98626;
}
.config-line-unchanged {
  background: transparent;
}

.config-line-highlight {
  background: rgba(255, 212, 0, 0.3) !important;
  transition: background 0.3s ease;
}

/* 滚动条样式 */
.config-panel-content::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.config-panel-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.config-panel-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

.config-panel-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 备份列表样式 */
.backup-list {
  width: 100%;
  display: flex;
  flex-direction: column;
  max-height: 400px;
  overflow-y: auto;
}

.backup-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 var(--spacing-2xl);
  border-bottom: 1px solid var(--color-border);
  background: var(--color-bg-primary);
}

.backup-list-title {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
}

.backup-list-header-actions {
  display: flex;
  gap: var(--spacing-sm);
}

.backup-list-select-all {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  cursor: pointer;
}

.backup-list-checkbox {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: var(--color-accent);
}

.backup-list-item-checkbox {
  position: absolute;
  left: var(--spacing-lg);
  top: 50%;
  transform: translateY(-50%);
  padding: var(--spacing-sm);
  cursor: pointer;
  animation: checkboxSlideIn 0.3s ease-out;
}

@keyframes checkboxSlideIn {
  from {
    opacity: 0;
    transform: translateY(-50%) translateX(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(-50%) translateX(0);
  }
}

.backup-list-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  text-align: center;
  background: var(--color-bg-primary);
  border-radius: var(--radius-xl);
  border: 2px dashed var(--color-border-light);
}

.backup-list-empty-icon {
  font-size: var(--font-size-3xl);
  margin-bottom: var(--spacing-lg);
  opacity: 0.5;
}

.backup-list-empty-text {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
}

.backup-list-empty-subtext {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.backup-list-items {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
  padding-right: var(--spacing-xs);
  padding-top: var(--spacing-xs);
}

.backup-list::-webkit-scrollbar {
  width: 6px;
}

.backup-list::-webkit-scrollbar-track {
  background: var(--color-bg-tertiary);
}

.backup-list::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}

.backup-list::-webkit-scrollbar-thumb:hover {
  background: var(--color-text-secondary);
}

.backup-list-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  transition: all var(--transition-base);
  animation: luxuryFadeIn var(--transition-slow) ease-out;
}

.backup-list-item.selection-mode {
  padding-left: calc(var(--spacing-lg) + 40px);
  transition: padding-left 0.3s ease-out;
}

.backup-list-item-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-lg);
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-accent) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-sm);
}

.backup-icon {
  font-size: var(--font-size-lg);
  color: white;
}

.backup-list-item-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.backup-list-item-name {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
  line-height: 1.3;
}

.backup-list-item-meta {
  display: flex;
  gap: var(--spacing-md);
  align-items: center;
}

.backup-list-item-time {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.backup-list-item-size {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
  background: var(--color-bg-tertiary);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-full);
}

.backup-list-item-actions {
  flex-shrink: 0;
  display: flex;
  gap: var(--spacing-sm);
}

.luxury-hover-lift {
  transition: all var(--transition-base);
}

.luxury-hover-lift:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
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
  .config-list-header,
  .config-list-item {
    grid-template-columns: 100px 1fr 120px 100px 200px;
  }
  
  .backup-list-item {
    flex-direction: column;
    align-items: flex-start;
    text-align: left;
  }
  
  .backup-list-item-actions {
    width: 100%;
    margin-top: var(--spacing-md);
    justify-content: flex-start;
  }
  
  .backup-list-item-actions .luxury-button {
    width: auto;
    justify-content: center;
  }
}

/* 备份内容对话框样式 */
.backup-content-dialog {
  max-width: 950px;
  max-height: 90vh;
}

.config-dialog-header-actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.backup-content {
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.backup-content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-sm) var(--spacing-lg);
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border-light);
}

.backup-content-meta {
  display: flex;
  gap: var(--spacing-md);
  align-items: center;
}

.backup-content-size,
.backup-content-line-count {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
  background: var(--color-bg-primary);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-full);
  border: 1px solid var(--color-border-light);
}

.backup-content-code {
  margin: 0;
  padding: var(--spacing-lg);
  font-family: 'Fira Code', 'Courier New', monospace;
  font-size: var(--font-size-sm);
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
  overflow-y: auto;
  background: var(--color-bg-primary);
  color: var(--color-text-primary);
  tab-size: 2;
  flex: 1;
}

.backup-content-code::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.backup-content-code::-webkit-scrollbar-track {
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
}

.backup-content-code::-webkit-scrollbar-thumb {
  background: var(--color-border-light);
  border-radius: var(--radius-full);
  transition: background var(--transition-base);
}

.backup-content-code::-webkit-scrollbar-thumb:hover {
  background: var(--color-accent);
}

/* 删除确认对话框样式 */
.delete-confirm-dialog {
  max-width: 500px;
}

.config-dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-md);
  padding: var(--spacing-xl);
}

@media (max-width: 1024px) {
  .config-list-header,
  .config-list-item {
    grid-template-columns: 100px 1fr 120px 100px 200px;
  }
  
  .backup-list-item {
    flex-direction: column;
    align-items: flex-start;
    text-align: left;
  }
  
  .backup-list-item-actions {
    width: 100%;
    margin-top: var(--spacing-md);
    justify-content: flex-start;
  }
  
  .backup-list-item-actions .luxury-button {
    width: auto;
    justify-content: center;
  }
  
  .backup-content-dialog {
    max-width: 95vw;
  }
  
  .config-dialog-header-actions {
    flex-direction: column;
    align-items: flex-end;
    gap: var(--spacing-xs);
  }
}

@media (max-width: 768px) {
  .config-list-container {
    overflow-x: auto;
  }
  
  .config-list-header,
  .config-list-item {
    min-width: 800px;
  }
  
  .config-compare-selectors {
    flex-direction: column;
  }
  
  .config-compare-divider {
    transform: rotate(90deg);
  }
  
  .backup-list-item {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .backup-list-item-actions {
    width: 100%;
  }
  
  .backup-list-item-actions .luxury-button {
    width: 100%;
  }
  
  .backup-content-dialog {
    max-width: 95vw;
  }
  
  .config-dialog-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-md);
  }
  
  .config-dialog-header-actions {
    width: 100%;
    flex-direction: row;
    justify-content: flex-end;
  }
  
  .backup-content-code {
    font-size: var(--font-size-xs);
  }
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
  background: rgba(92, 141, 109, 0.9);
  color: white;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  backdrop-filter: blur(10px);
}

.success-toast-icon {
  font-size: var(--font-size-lg);
  font-weight: bold;
}

.success-toast-message {
  font-size: var(--font-size-sm);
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

@keyframes slideInDown {
  from {
    transform: translate(-50%, -100%);
    opacity: 0;
  }
  to {
    transform: translate(-50%, 0);
    opacity: 1;
  }
}
.luxury-button-green {
    background: var(--color-success);
    color: white;
}

.luxury-button-green:hover {
    background: #7ba38a;
    box-shadow: var(--shadow-sm);
}
</style>
