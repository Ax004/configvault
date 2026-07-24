<template>
  <div class="operation-history">
    <!-- 查看备份对话框 -->
    <div v-if="viewBackupDialogVisible" class="backup-dialog-overlay" @click="closeViewBackupDialog">
      <div class="backup-dialog luxury-card-elevated backup-content-dialog" @click.stop>
        <div class="backup-dialog-header">
          <div>
            <h2 class="backup-dialog-title">备份详情</h2>
            <p class="backup-dialog-subtitle">{{ selectedBackup?.device_name }} - {{ selectedBackup?.operation_name }}
            </p>
          </div>
          <div class="backup-dialog-header-actions">
            <button class="luxury-button luxury-button-sm luxury-button-outline" @click="copyBackupContent">
              <span class="action-icon">📋</span>
              {{ copySuccess ? '已复制' : '复制内容' }}
            </button>
            <button class="backup-dialog-close" @click="closeViewBackupDialog">×</button>
          </div>
        </div>

        <div class="backup-dialog-body">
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

    <!-- 查看下发命令对话框 -->
    <div v-if="viewDeployDialogVisible" class="backup-dialog-overlay" @click="closeDeployDialog">
      <div class="backup-dialog luxury-card-elevated backup-content-dialog" @click.stop>
        <div class="backup-dialog-header">
          <div>
            <h2 class="backup-dialog-title">下发命令</h2>
            <p class="backup-dialog-subtitle">{{ selectedDeploy?.device_name }} - {{ selectedDeploy?.operation_name }}
            </p>
          </div>
          <div class="backup-dialog-header-actions">
            <button class="luxury-button luxury-button-sm luxury-button-outline" @click="copyDeployContent">
              <span class="action-icon">📋</span>
              {{ deployCopySuccess ? '已复制' : '复制内容' }}
            </button>
            <button class="backup-dialog-close" @click="closeDeployDialog">×</button>
          </div>
        </div>

        <div class="backup-dialog-body">
          <div class="backup-content">
            <div class="backup-content-header">
              <div class="backup-content-meta">
                <span class="backup-content-line-count">{{ getLineCount(deployContent) }} 行</span>
              </div>
            </div>
            <pre class="backup-content-code">{{ deployContent }}</pre>
          </div>
        </div>
      </div>
    </div>

    <!-- 查看批量导入详情对话框 -->
    <div v-if="viewImportDialogVisible" class="backup-dialog-overlay" @click="closeImportDialog">
      <div class="backup-dialog luxury-card-elevated backup-content-dialog" @click.stop>
        <div class="backup-dialog-header">
          <div>
            <h2 class="backup-dialog-title">批量导入详情</h2>
            <p class="backup-dialog-subtitle">{{ selectedImport?.operation_name }}</p>
          </div>
          <button class="backup-dialog-close" @click="closeImportDialog">×</button>
        </div>

        <div class="backup-dialog-body">
          <div class="import-details">
            <div class="import-summary">
              <div class="import-summary-item">
                <span class="import-summary-label">总设备数:</span>
                <span class="import-summary-value">{{ importDetails.length }}</span>
              </div>
              <div class="import-summary-item">
                <span class="import-summary-label">成功:</span>
                <span class="import-summary-value success">{{importDetails.filter(item => item.status === '成功').length
                  }}</span>
              </div>
              <div class="import-summary-item">
                <span class="import-summary-label">失败:</span>
                <span class="import-summary-value failed">{{importDetails.filter(item => item.status === '失败').length
                  }}</span>
              </div>
            </div>

            <div class="import-devices">
              <h3 class="import-devices-title">设备导入状态</h3>
              <div class="import-devices-list">
                <div v-for="(device, index) in importDetails" :key="index" class="import-device-item"
                  :class="device.status === '成功' ? 'success' : 'failed'">
                  <div class="import-device-info">
                    <div class="import-device-name">{{ device.name }}</div>
                    <div class="import-device-ip">IP: {{ device.ip }}</div>
                    <div class="import-device-brand">厂商: {{ device.brand }}</div>
                  </div>
                  <div class="import-device-status">
                    <span class="status-badge" :class="device.status === '成功' ? 'success' : 'failed'">
                      {{ device.status }}
                    </span>
                    <div v-if="device.status === '失败' && device.error" class="import-device-error">
                      {{ device.error }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 查看批量备份详情对话框 -->
    <div v-if="viewBatchBackupDialogVisible" class="backup-dialog-overlay" @click="closeBatchBackupDialog">
      <div class="backup-dialog luxury-card-elevated backup-content-dialog" @click.stop>
        <div class="backup-dialog-header">
          <div>
            <h2 class="backup-dialog-title">批量备份详情</h2>
            <p class="backup-dialog-subtitle">{{ selectedBatchBackup?.operation_name }}</p>
          </div>
          <button class="backup-dialog-close" @click="closeBatchBackupDialog">×</button>
        </div>

        <div class="backup-dialog-body">
          <div class="import-details">
            <div class="import-summary">
              <div class="import-summary-item">
                <span class="import-summary-label">总设备数:</span>
                <span class="import-summary-value">{{ batchBackupDetails.length }}</span>
              </div>
              <div class="import-summary-item">
                <span class="import-summary-label">成功:</span>
                <span class="import-summary-value success">{{batchBackupDetails.filter(item => item.status ===
                  '成功').length }}</span>
              </div>
              <div class="import-summary-item">
                <span class="import-summary-label">失败:</span>
                <span class="import-summary-value failed">{{batchBackupDetails.filter(item => item.status ===
                  '失败').length }}</span>
              </div>
            </div>

            <div class="import-devices">
              <h3 class="import-devices-title">设备备份状态</h3>
              <div class="import-devices-list">
                <div v-for="(device, index) in batchBackupDetails" :key="index" class="import-device-item"
                  :class="device.status === '成功' ? 'success' : 'failed'">
                  <div class="import-device-info">
                    <div class="import-device-name">{{ device.device_name || device.name }}</div>
                    <div class="import-device-ip">IP: {{ device.ip || '未知' }}</div>
                  </div>
                  <div class="import-device-status">
                    <span class="status-badge" :class="device.status === '成功' ? 'success' : 'failed'">
                      {{ device.status }}
                    </span>
                    <div v-if="device.status === '失败' && device.error" class="import-device-error">
                      {{ device.error }}
                    </div>
                    <button v-if="device.status === '成功'" class="luxury-button luxury-button-sm"
                      @click="viewBackupByDevice(device)">
                      <span class="action-icon">📄</span>
                      查看详情
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 查看批量执行详情对话框 -->
    <div v-if="viewBatchDeployDialogVisible" class="backup-dialog-overlay" @click="closeBatchDeployDialog">
      <div class="backup-dialog luxury-card-elevated backup-content-dialog" @click.stop>
        <div class="backup-dialog-header">
          <div>
            <h2 class="backup-dialog-title">批量执行详情</h2>
            <p class="backup-dialog-subtitle">{{ selectedBatchDeploy?.operation_name }}</p>
          </div>
          <button class="backup-dialog-close" @click="closeBatchDeployDialog">×</button>
        </div>

        <div class="backup-dialog-body">
          <div class="import-details">
            <div class="import-summary">
              <div class="import-summary-item">
                <span class="import-summary-label">总设备数:</span>
                <span class="import-summary-value">{{ batchDeployDetails.length }}</span>
              </div>
              <div class="import-summary-item">
                <span class="import-summary-label">成功:</span>
                <span class="import-summary-value success">{{batchDeployDetails.filter(item => item.status ===
                  '成功').length }}</span>
              </div>
              <div class="import-summary-item">
                <span class="import-summary-label">失败:</span>
                <span class="import-summary-value failed">{{batchDeployDetails.filter(item => item.status ===
                  '失败').length }}</span>
              </div>
            </div>

            <div class="import-devices">
              <h3 class="import-devices-title">设备下发状态</h3>
              <div class="import-devices-list">
                <div v-for="(device, index) in batchDeployDetails" :key="index" class="import-device-item"
                  :class="device.status === '成功' ? 'success' : 'failed'">
                  <div class="import-device-info">
                    <div class="import-device-name">{{ device.device_name || device.name }}</div>
                    <div class="import-device-ip">IP: {{ device.ip || '未知' }}</div>
                  </div>
                  <div class="import-device-status">
                    <span class="status-badge" :class="device.status === '成功' ? 'success' : 'failed'">
                      {{ device.status }}
                    </span>
                    <div v-if="device.status === '失败' && device.error" class="import-device-error">
                      {{ device.error }}
                    </div>
                    <button v-if="device.status === '成功'" class="luxury-button luxury-button-sm"
                      @click="viewDeployByDevice(device)">
                      <span class="action-icon">⚙️</span>
                      查看详情
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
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

    <!-- 删除确认对话框 -->
    <div v-if="deleteConfirmDialogVisible" class="backup-dialog-overlay" @click="closeDeleteConfirmDialog">
      <div class="backup-dialog luxury-card-elevated delete-confirm-dialog" @click.stop>
        <div class="backup-dialog-header">
          <div>
            <h2 class="backup-dialog-title">确认删除</h2>
            <p class="backup-dialog-subtitle">{{ deleteConfirmMessage }}</p>
          </div>
          <button class="backup-dialog-close" @click="closeDeleteConfirmDialog">×</button>
        </div>



        <div class="backup-dialog-footer">
          <button class="luxury-button luxury-button-outline" @click="closeDeleteConfirmDialog">
            取消
          </button>
          <button class="luxury-button luxury-button-danger" @click="confirmDelete">
            确认删除
          </button>
        </div>
      </div>
    </div>

    <div class="history-stats">
      <div class="history-stat-card luxury-card">
        <div class="history-stat-icon history-stat-icon-total">
          <span class="history-stat-icon-symbol">📊</span>
        </div>
        <div class="history-stat-info">
          <span class="history-stat-value">{{ totalOperations }}</span>
          <span class="history-stat-label">总操作数</span>
        </div>
      </div>
      <div class="history-stat-card luxury-card">
        <div class="history-stat-icon history-stat-icon-success">
          <span class="history-stat-icon-symbol">✓</span>
        </div>
        <div class="history-stat-info">
          <span class="history-stat-value">{{ successOperations }}</span>
          <span class="history-stat-label">成功</span>
        </div>
      </div>
      <div class="history-stat-card luxury-card">
        <div class="history-stat-icon history-stat-icon-failed">
          <span class="history-stat-icon-symbol">✗</span>
        </div>
        <div class="history-stat-info">
          <span class="history-stat-value">{{ failedOperations }}</span>
          <span class="history-stat-label">失败</span>
        </div>
      </div>
      <div class="history-stat-card luxury-card">
        <div class="history-stat-icon history-stat-icon-rate">
          <span class="history-stat-icon-symbol">%</span>
        </div>
        <div class="history-stat-info">
          <span class="history-stat-value">{{ successRate }}%</span>
          <span class="history-stat-label">成功率</span>
        </div>
      </div>
    </div>

    <div class="history-header">
      <div class="history-left-controls">
        <template v-if="!isDeleteMode">
          <div class="history-header-left"></div>
          <div class="history-header-actions">
            <button class="luxury-button luxury-button-sm luxury-button-danger" @click="enterDeleteMode">
              <span class="action-icon">🗑️</span>
              删除记录
            </button>
          </div>
        </template>
        <template v-else>
          <label class="select-all-checkbox">
            <input type="checkbox" :checked="allSelected" @change="toggleSelectAll">
            <span>全选</span>
          </label>
          <div class="history-header-actions">
            <button class="luxury-button luxury-button-sm" @click="exitDeleteMode">
              <span class="action-icon">✖️</span>
              取消
            </button>
            <button class="luxury-button luxury-button-sm luxury-button-danger" @click="showBatchDeleteConfirm"
              :disabled="selectedItems.length === 0">
              <span class="action-icon">🗑️</span>
              删除 ({{ selectedItems.length }})
            </button>
          </div>
        </template>
      </div>
      <div class="history-filters">
        <select v-model="filterType" class="luxury-input luxury-input-sm">
          <option value="">全部操作</option>
          <option value="backup">配置备份</option>
          <option value="deploy">配置下发</option>
        </select>
        <select v-model="filterStatus" class="luxury-input luxury-input-sm">
          <option value="">全部状态</option>
          <option value="success">成功</option>
          <option value="failed">失败</option>
          <option value="processing">进行中</option>
          <option value="pending">待执行</option>
        </select>
      </div>
    </div>

    <div class="history-timeline">
      <div v-if="filteredHistory.length === 0" class="history-empty">
        <div class="history-empty-icon"></div>
        <p class="history-empty-text">暂无操作记录</p>
      </div>

      <div v-else class="timeline-container">
        <div v-for="(item, index) in filteredHistory" :key="item.id" class="timeline-item luxury-fade-in"
          :style="{ animationDelay: `${index * 50}ms` }">
          <div class="timeline-content luxury-card" :class="{ 'delete-mode': isDeleteMode }">
            <label v-if="isDeleteMode" class="timeline-item-checkbox">
              <input type="checkbox" :value="item.id" :checked="selectedItems.includes(item.id)"
                @change="toggleSelectItem(item.id)">
            </label>
            <div class="timeline-header">
              <div class="timeline-device">
                <div class="timeline-device-icon" :class="getBrandClass(item.device_brand)"></div>
                <div class="timeline-device-info">
                  <h4 class="timeline-device-name">
                    {{ item.operation_type === '批量备份' ? '批量配置备份' :
                      item.operation_type === '批量下发' ? '批量配置下发' :
                        item.operation_type === '批量导入' ? '批量导入设备' :
                          item.device_name }}
                  </h4>
                  <span class="timeline-device-ip">
                    {{ (item.operation_type === '批量备份' || item.operation_type === '批量下发' || item.operation_type ===
                      '批量导入')
                      ?
                      '批量操作' :
                    `IP: ${item.device_ip || '未知'}` }}
                  </span>
                </div>
              </div>
              <div class="timeline-meta">
                <span class="luxury-badge" :class="getStatusClass(item.status)">
                  {{ item.status }}
                </span>
                <span class="timeline-time">{{ formatTime(item.execution_time) }}</span>
              </div>
            </div>

            <div class="timeline-body">
              <div class="timeline-operation">
                <span class="timeline-operation-icon">{{ getOperationIcon(item.operation_type) }}</span>
                <div class="timeline-operation-info">
                  <span class="timeline-operation-type">{{ getOperationLabel(item.operation_type) }}</span>
                  <span class="timeline-operation-name">{{ item.operation_name }}</span>
                </div>
              </div>

              <div v-if="item.status === '失败' && item.error_message" class="timeline-error">
                <span class="timeline-error-icon">⚠</span>
                <span class="timeline-error-message">{{ item.error_message }}</span>
              </div>
            </div>

            <div class="timeline-footer">
              <div class="timeline-actions">
                <div class="timeline-progress">
                  <div class="timeline-progress-bar">
                    <div class="timeline-progress-fill" :class="{
                      [getStatusClass(item.status)]: true,
                      'timeline-progress-processing': item.status === '进行中' || item.status === '待执行'
                    }" :style="{ width: item.status === '进行中' || item.status === '待执行' ? '70%' : '100%' }"></div>
                  </div>
                  <span class="timeline-progress-text">{{ item.status === '进行中' ? '进行中' : item.status === '待执行' ? '待执行'
                    :
                    '100%' }}</span>
                </div>
                <div class="timeline-action-buttons">
                  <button v-if="item.operation_type === '备份' && item.status === '成功' && item.operation_type !== '批量备份'"
                    class="luxury-button luxury-button-sm" @click="viewBackup(item)">
                    <span class="action-icon">📄</span>
                    查看备份
                  </button>
                  <button v-if="item.operation_type === '下发' && item.operation_type !== '批量下发'"
                    class="luxury-button luxury-button-sm" @click="viewDeploy(item)">
                    <span class="action-icon">⚙️</span>
                    查看命令
                  </button>
                  <button v-if="item.operation_type === '批量导入'" class="luxury-button luxury-button-sm"
                    @click="viewImport(item)">
                    <span class="action-icon">📋</span>
                    查看详情
                  </button>
                  <button v-if="item.operation_type === '批量备份'" class="luxury-button luxury-button-sm"
                    @click="viewBatchBackup(item)">
                    <span class="action-icon">📋</span>
                    查看详情
                  </button>
                  <button v-if="item.operation_type === '批量下发'" class="luxury-button luxury-button-sm"
                    @click="viewBatchDeploy(item)">
                    <span class="action-icon">📋</span>
                    查看详情
                  </button>
                </div>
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

const history = ref([])
const filterType = ref('')
const filterStatus = ref('')

// 查看备份相关
const viewBackupDialogVisible = ref(false)
const selectedBackup = ref(null)
const backupContent = ref('')
const copySuccess = ref(false)
const isFromBatchBackup = ref(false)

// 查看下发命令相关
const viewDeployDialogVisible = ref(false)
const selectedDeploy = ref(null)
const deployContent = ref('')
const deployCopySuccess = ref(false)
const isFromBatchDeploy = ref(false)

// 查看批量导入详情相关
const viewImportDialogVisible = ref(false)
const selectedImport = ref(null)
const importDetails = ref([])

// 查看批量备份详情相关
const viewBatchBackupDialogVisible = ref(false)
const selectedBatchBackup = ref(null)
const batchBackupDetails = ref([])

// 查看批量部署详情相关
const viewBatchDeployDialogVisible = ref(false)
const selectedBatchDeploy = ref(null)
const batchDeployDetails = ref([])

// 删除功能相关
const deleteConfirmDialogVisible = ref(false)
const deleteConfirmMessage = ref('')
const itemsToDelete = ref([])

// 删除模式相关
const isDeleteMode = ref(false)

// 批量选择相关
const selectedItems = ref([])

// 全选状态
const allSelected = computed(() => {
  return filteredHistory.value.length > 0 &&
    selectedItems.value.length === filteredHistory.value.length
})

// 进入删除模式
const enterDeleteMode = () => {
  isDeleteMode.value = true
  selectedItems.value = []
}

// 退出删除模式
const exitDeleteMode = () => {
  isDeleteMode.value = false
  selectedItems.value = []
}

// 切换全选
const toggleSelectAll = () => {
  if (allSelected.value) {
    selectedItems.value = []
  } else {
    selectedItems.value = filteredHistory.value.map(item => item.id)
  }
}

// 切换单个选择
const toggleSelectItem = (itemId) => {
  const index = selectedItems.value.indexOf(itemId)
  if (index === -1) {
    selectedItems.value.push(itemId)
  } else {
    selectedItems.value.splice(index, 1)
  }
}

// 显示批量删除确认对话框
const showBatchDeleteConfirm = () => {
  itemsToDelete.value = [...selectedItems.value]
  deleteConfirmMessage.value = `确定要删除选中的 ${itemsToDelete.value.length} 条操作历史记录吗？`
  deleteConfirmDialogVisible.value = true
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

const filteredHistory = computed(() => {
  let result = history.value

  if (filterType.value) {
    // 转换过滤值为中文操作类型（包括批量操作）
    const typeMap = {
      'backup': ['备份', '批量备份'],
      'deploy': ['下发', '批量下发']
    }
    const chineseTypes = typeMap[filterType.value] || [filterType.value]
    result = result.filter(item => chineseTypes.includes(item.operation_type))
  }

  if (filterStatus.value) {
    // 转换过滤值为中文状态
    const statusMap = {
      'success': '成功',
      'failed': '失败',
      'processing': '进行中',
      'pending': '待执行'
    }
    const chineseStatus = statusMap[filterStatus.value] || filterStatus.value
    result = result.filter(item => item.status === chineseStatus)
  }

  return result
})

// 检查是否有进行中任务
const hasProcessingTasks = computed(() => {
  return history.value.some(item => item.status === '进行中')
})

const totalOperations = computed(() => filteredHistory.value.length)
const successOperations = computed(() => filteredHistory.value.filter(item => item.status === '成功').length)
const failedOperations = computed(() => filteredHistory.value.filter(item => item.status === '失败').length)
const processingOperations = computed(() => filteredHistory.value.filter(item => item.status === '进行中').length)
const successRate = computed(() => {
  const completedOperations = successOperations.value + failedOperations.value
  if (completedOperations === 0) return 0
  return Math.round((successOperations.value / completedOperations) * 100)
})

const loadHistory = async () => {
  try {
    const response = await api.get('/history')
    history.value = response.data.items || []
  } catch (error) {
    console.error('加载操作历史失败:', error)
  }
}

const getStatusClass = (status) => {
  if (status === '成功') return 'timeline-marker-success'
  if (status === '失败') return 'timeline-marker-failed'
  if (status === '待执行') return 'timeline-marker-processing'
  return 'timeline-marker-processing'
}

const getBrandClass = (brand) => {
  return `brand-${brand}`
}

const getOperationIcon = (type) => {
  const icons = {
    backup: '💾',
    deploy: '⚙️'
  }
  return icons[type] || '📋'
}

const getOperationLabel = (type) => {
  const labels = {
    backup: '配置备份',
    deploy: '配置下发'
  }
  return labels[type] || type
}

const formatTime = (timeString) => {
  // 解析时间字符串，将其视为UTC时间
  const date = new Date(timeString)

  // 获取当前时间
  const now = new Date()

  // 计算时间差（毫秒）
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`

  return date.toLocaleDateString('zh-CN')
}

let refreshTimer = null

const hasPendingTasks = computed(() => {
  // 只包括"进行中"的任务，不包括"待执行"
  return history.value.some(item => item.status === '进行中')
})

const hasBatchPendingTask = computed(() => {
  return history.value.some(item =>
    item.status === '进行中' &&
    (item.operation_type === '批量备份' || item.operation_type === '批量下发')
  )
})

const startRefreshTimer = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }

  // 检测是否有批量任务在进行中
  const hasBatchTask = history.value.some(item =>
    item.status === '进行中' &&
    (item.operation_type === '批量备份' || item.operation_type === '批量下发')
  )
  // 批量任务5秒，单个任务3秒
  const interval = hasBatchTask ? 5000 : 3000

  refreshTimer = setInterval(async () => {
    await loadHistory()

    // 如果没有进行中的任务，停止定时器
    const hasPending = history.value.some(item => item.status === '进行中')
    if (!hasPending) {
      clearInterval(refreshTimer)
      refreshTimer = null
    }
  }, interval)
}

const stopRefreshTimer = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
}

const checkAndStartTimer = async () => {
  await loadHistory()
  // 只有存在进行中的任务时才启动定时器
  if (hasPendingTasks.value) {
    startRefreshTimer()
  }
}

onMounted(async () => {
  await checkAndStartTimer()
})



// 查看备份
const viewBackup = async (item) => {
  selectedBackup.value = item
  // 重置从批量备份详情进入的标志
  isFromBatchBackup.value = false
  viewBackupDialogVisible.value = true

  try {
    // 根据设备ID获取所有备份
    const response = await api.get(`/backups?device_id=${item.device_id}`)
    const backups = response.data

    // 提取操作名称中的备份名称部分（去掉括号内的描述）
    let backupNameToFind = item.operation_name
    const bracketIndex = backupNameToFind.indexOf(' (')
    if (bracketIndex > -1) {
      backupNameToFind = backupNameToFind.substring(0, bracketIndex)
    }

    // 查找与操作历史匹配的备份
    const backup = backups.find(b => b.backup_name === backupNameToFind)
    if (backup) {
      backupContent.value = backup.backup_content
    } else {
      backupContent.value = '未找到备份内容'
    }
  } catch (error) {
    console.error('获取备份内容失败:', error)
    backupContent.value = '获取备份内容失败'
  }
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
  if (typeof content !== 'string') return 0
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

// 查看下发命令
const viewDeploy = async (item) => {
  selectedDeploy.value = item
  // 重置从批量部署详情进入的标志
  isFromBatchDeploy.value = false
  viewDeployDialogVisible.value = true

  try {
    // 从操作历史数据中获取命令内容
    if (item.commands) {
      let commandsData = item.commands
      // 如果是字符串形式的数组，尝试解析
      if (typeof commandsData === 'string') {
        try {
          commandsData = JSON.parse(commandsData)
        } catch (e) {
          // 如果解析失败，可能是普通的字符串，直接使用
        }
      }

      // 新格式：包含 commands 和 result/results 字段
      if (commandsData && typeof commandsData === 'object' && 'commands' in commandsData) {
        // 显示原始命令，一个命令一行
        const originalCommands = commandsData.commands
        if (Array.isArray(originalCommands)) {
          deployContent.value = originalCommands.join('\n')
        } else {
          deployContent.value = originalCommands
        }
      } else if (Array.isArray(commandsData)) {
        // 旧格式：直接是数组
        deployContent.value = commandsData.join('\n')
      } else if (typeof commandsData === 'object' && commandsData !== null) {
        // 如果是对象，转换为格式化字符串
        deployContent.value = JSON.stringify(commandsData, null, 2)
      } else {
        deployContent.value = String(commandsData)
      }
    } else {
      // 如果没有命令内容，显示提示信息
      deployContent.value = '无命令内容'
    }
  } catch (error) {
    console.error('获取下发命令失败:', error)
    deployContent.value = '获取下发命令失败'
  }
}

// 复制下发命令内容
const copyDeployContent = async () => {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(deployContent.value)
    } else {
      // 降级方案：使用 document.execCommand('copy')
      const textArea = document.createElement('textarea')
      textArea.value = deployContent.value
      textArea.style.position = 'fixed'
      textArea.style.left = '-999999px'
      textArea.style.top = '-999999px'
      document.body.appendChild(textArea)
      textArea.focus()
      textArea.select()
      document.execCommand('copy')
      document.body.removeChild(textArea)
    }
    deployCopySuccess.value = true
    setTimeout(() => {
      deployCopySuccess.value = false
    }, 2000)
  } catch (error) {
    console.error('复制失败:', error)
  }
}

// 关闭查看下发命令对话框
const closeDeployDialog = () => {
  viewDeployDialogVisible.value = false
  selectedDeploy.value = null
  deployContent.value = ''
  deployCopySuccess.value = false
  // 只有从批量部署详情列表中进入时才重新显示批量部署详情对话框
  if (isFromBatchDeploy.value) {
    // 重新显示批量部署详情对话框
    viewBatchDeployDialogVisible.value = true
    // 重置标志
    isFromBatchDeploy.value = false
  }
}

// 关闭查看备份对话框
const closeViewBackupDialog = () => {
  viewBackupDialogVisible.value = false
  selectedBackup.value = null
  backupContent.value = ''
  copySuccess.value = false
  // 只有从批量备份详情列表中进入时才重新显示批量备份详情对话框
  if (isFromBatchBackup.value) {
    // 重新显示批量备份详情对话框
    viewBatchBackupDialogVisible.value = true
    // 重置标志
    isFromBatchBackup.value = false
  }
}

// 查看批量导入详情
const viewImport = async (item) => {
  selectedImport.value = item
  viewImportDialogVisible.value = true

  try {
    const commands = item.commands
    if (commands) {
      try {
        importDetails.value = JSON.parse(commands)
      } catch (e) {
        console.error('解析批量导入详情失败:', e)
        importDetails.value = []
      }
    } else {
      importDetails.value = []
    }
  } catch (error) {
    console.error('获取批量导入详情失败:', error)
    importDetails.value = []
  }
}

// 关闭查看批量导入详情对话框
const closeImportDialog = () => {
  viewImportDialogVisible.value = false
  selectedImport.value = null
  importDetails.value = []
}

// 查看批量备份详情
const viewBatchBackup = async (item) => {
  selectedBatchBackup.value = item
  viewBatchBackupDialogVisible.value = true

  try {
    const commands = item.commands
    if (commands) {
      try {
        const parsedData = JSON.parse(commands)

        // 检查是否有 results 字段（执行完成的备份）
        if (parsedData.results) {
          let backupResults = parsedData.results

          const devicesResponse = await api.get('/devices')
          const devices = devicesResponse.data

          batchBackupDetails.value = backupResults.map(backup => {
            const device = devices.find(d => d.id === backup.device_id)
            return {
              ...backup,
              ip: device ? device.ip : '未知',
              brand: device ? device.brand : '未知'
            }
          })
        } else if (parsedData.device_ids) {
          // 定时任务未执行，只有 device_ids
          const devicesResponse = await api.get('/devices')
          const devices = devicesResponse.data

          batchBackupDetails.value = parsedData.device_ids.map(device_id => {
            const device = devices.find(d => d.id === device_id)
            return {
              device_id: device_id,
              device_name: device ? device.name : '未知设备',
              ip: device ? device.ip : '未知',
              brand: device ? device.brand : '未知',
              status: item.status,
              error: item.status === '待执行' ? '等待执行...' : (item.error_message || '')
            }
          })
        } else {
          batchBackupDetails.value = []
        }
      } catch (e) {
        console.error('解析批量备份详情失败:', e)
        batchBackupDetails.value = []
      }
    } else {
      batchBackupDetails.value = []
    }
  } catch (error) {
    console.error('获取批量备份详情失败:', error)
    batchBackupDetails.value = []
  }
}

// 关闭查看批量备份详情对话框
const closeBatchBackupDialog = () => {
  viewBatchBackupDialogVisible.value = false
  selectedBatchBackup.value = null
  batchBackupDetails.value = []
}

// 查看批量部署详情
const viewBatchDeploy = async (item) => {
  selectedBatchDeploy.value = item
  viewBatchDeployDialogVisible.value = true

  try {
    const commands = item.commands
    if (commands) {
      try {
        const parsedData = JSON.parse(commands)
        let deployResults = parsedData.results || parsedData

        const devicesResponse = await api.get('/devices')
        const devices = devicesResponse.data

        batchDeployDetails.value = deployResults.map(deploy => {
          const device = devices.find(d => d.id === deploy.device_id)
          return {
            ...deploy,
            ip: device ? device.ip : '未知',
            brand: device ? device.brand : '未知'
          }
        })
      } catch (e) {
        console.error('解析批量部署详情失败:', e)
        batchDeployDetails.value = []
      }
    } else {
      batchDeployDetails.value = []
    }
  } catch (error) {
    console.error('获取批量部署详情失败:', error)
    batchDeployDetails.value = []
  }
}

// 关闭查看批量部署详情对话框
const closeBatchDeployDialog = () => {
  viewBatchDeployDialogVisible.value = false
  selectedBatchDeploy.value = null
  batchDeployDetails.value = []
}

// 通过设备信息查看下发命令
const viewDeployByDevice = async (device) => {
  selectedDeploy.value = {
    id: 0,
    device_id: device.device_id,
    operation_name: device.device_name,
    status: device.status,
    device_name: device.device_name,
    device_ip: device.ip,
    device_brand: device.brand
  }
  // 设置从批量部署详情进入的标志
  isFromBatchDeploy.value = true
  // 隐藏批量部署详情对话框
  viewBatchDeployDialogVisible.value = false
  // 显示下发命令对话框
  viewDeployDialogVisible.value = true

  try {
    // 从父级操作历史中获取原始命令（数据库中已存储）
    let originalCommands = null
    if (isFromBatchDeploy.value && selectedBatchDeploy.value && selectedBatchDeploy.value.commands) {
      try {
        const parsed = JSON.parse(selectedBatchDeploy.value.commands)
        originalCommands = parsed.commands || null
      } catch (e) {
        console.error('解析原始命令失败:', e)
      }
    }

    // 优先使用原始命令
    if (originalCommands) {
      if (Array.isArray(originalCommands)) {
        deployContent.value = originalCommands.join('\n')
      } else {
        deployContent.value = originalCommands
      }
    } else if (device.commands) {
      let commandsData = device.commands
      // 如果是字符串形式的数组，尝试解析
      if (typeof commandsData === 'string') {
        try {
          commandsData = JSON.parse(commandsData)
        } catch (e) {
          // 如果解析失败，可能是普通的字符串，直接使用
        }
      }
      // 新格式：包含 commands 字段
      if (commandsData && typeof commandsData === 'object' && 'commands' in commandsData) {
        const cmd = commandsData.commands
        if (Array.isArray(cmd)) {
          deployContent.value = cmd.join('\n')
        } else {
          deployContent.value = cmd
        }
      } else if (Array.isArray(commandsData)) {
        // 如果是数组，转换为每行一个命令的格式
        deployContent.value = commandsData.join('\n')
      } else {
        deployContent.value = String(commandsData)
      }
    } else {
      deployContent.value = '无命令内容'
    }
  } catch (error) {
    console.error('获取下发命令失败:', error)
    deployContent.value = '获取下发命令失败'
  }
}

// 通过设备信息查看备份详情
const viewBackupByDevice = async (device) => {
  selectedBackup.value = {
    id: 0,
    device_id: device.device_id,
    operation_name: device.device_name,
    status: '成功',
    device_name: device.device_name,
    device_ip: device.ip,
    device_brand: device.brand
  }
  // 设置从批量备份详情进入的标志
  isFromBatchBackup.value = true
  // 隐藏批量备份详情对话框
  viewBatchBackupDialogVisible.value = false
  // 显示备份内容对话框
  viewBackupDialogVisible.value = true

  try {
    if (device.backup_id) {
      // 直接根据备份ID获取备份内容
      const response = await api.get(`/backups/${device.backup_id}`)
      backupContent.value = response.data.backup_content
    } else {
      // 尝试根据设备ID获取最新的备份
      const response = await api.get(`/backups?device_id=${device.device_id}`)
      const backups = response.data
      if (backups.length > 0) {
        // 按创建时间排序，获取最新的备份
        const latestBackup = backups.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))[0]
        backupContent.value = latestBackup.backup_content
      } else {
        backupContent.value = '未找到备份内容'
      }
    }
  } catch (error) {
    console.error('获取备份内容失败:', error)
    backupContent.value = '获取备份内容失败'
  }
}

onUnmounted(() => {
  // 清除定时器
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})

// 显示删除确认对话框
const showDeleteConfirmDialog = (items) => {
  itemsToDelete.value = items

  if (itemsToDelete.value.length === 1) {
    const item = history.value.find(i => i.id === itemsToDelete.value[0])
    if (item) {
      deleteConfirmMessage.value = `${item.device_name} - ${item.operation_name}`
    }
  }

  deleteConfirmDialogVisible.value = true
}

// 关闭删除确认对话框
const closeDeleteConfirmDialog = () => {
  deleteConfirmDialogVisible.value = false
  itemsToDelete.value = []
  deleteConfirmMessage.value = ''
}

// 确认删除
const confirmDelete = async () => {
  try {
    // 批量删除
    if (itemsToDelete.value.length > 1) {
      await api.post('/history/batch', {
        history_ids: itemsToDelete.value
      })
    } else {
      // 单个删除
      await api.post(`/history/${itemsToDelete.value[0]}/delete`)
    }

    // 重新加载操作历史
    await loadHistory()

    // 检查是否有进行中的任务，如果没有则停止定时器
    if (!hasPendingTasks.value) {
      stopRefreshTimer()
    } else {
      // 如果有进行中的任务但定时器没启动，则启动
      if (!refreshTimer) {
        startRefreshTimer()
      }
    }

    // 清空选择并退出删除模式
    selectedItems.value = []
    isDeleteMode.value = false

    // 关闭对话框
    closeDeleteConfirmDialog()

    // 显示删除成功提示
    showSuccessMessage('删除成功')
  } catch (error) {
    console.error('删除失败:', error)
    showErrorMessage('删除失败，请稍后重试')
  }
}

</script>

<style scoped>
.operation-history {
  max-width: 1200px;
  margin: 0 auto;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-md);
  flex-wrap: wrap;
  gap: var(--spacing-md);
}

.history-left-controls {
  width: 70%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--spacing-md);
}

.history-header-left {
  flex: 1;
}

.history-header-actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.history-select-all {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.select-all-checkbox {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  cursor: pointer;
  font-size: var(--font-size-sm);
  color: var(--color-text-primary);
}

.select-all-checkbox input {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: var(--color-accent);
}

.history-filters {
  display: flex;
  gap: var(--spacing-sm);
  align-items: center;
}

.luxury-input-sm {
  padding: var(--spacing-sm) var(--spacing-md);
  font-size: var(--font-size-sm);
  min-width: 120px;
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border-light);
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-base);
}

.luxury-input-sm:focus {
  border-color: var(--color-accent);
  box-shadow: 0 0 0 3px rgba(201, 169, 98, 0.1);
}

.history-stats {
  display: flex;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-md);
  overflow-x: auto;

}

.history-stat-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  transition: all var(--transition-base);
  min-width: 180px;
  background: white;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
}

.history-stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.history-stat-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.history-stat-icon-total {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-accent) 100%);
}

.history-stat-icon-success {
  background: linear-gradient(135deg, #5c8d6d 0%, #4a7358 100%);
}

.history-stat-icon-failed {
  background: linear-gradient(135deg, #b85c5c 0%, #964a4a 100%);
}

.history-stat-icon-rate {
  background: linear-gradient(135deg, #5c7a8d 0%, #4a6370 100%);
}

.history-stat-icon-symbol {
  font-size: var(--font-size-xl);
  color: white;
}

.history-stat-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.history-stat-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  line-height: 1;
}

.history-stat-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.history-timeline {
  position: relative;
}

.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  background: var(--color-bg-primary);
  border-radius: var(--radius-xl);
  border: 2px dashed var(--color-border-light);
}

.history-empty-icon {
  width: 64px;
  height: 64px;
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
  margin-bottom: var(--spacing-lg);
  position: relative;
}

.history-empty-icon::before {
  content: '📋';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: var(--font-size-2xl);
  opacity: 0.5;
}

.history-empty-text {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  margin: 0;
}

.timeline-container {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.timeline-item {
  display: flex;
  gap: var(--spacing-sm);
  align-items: flex-start;
}

.timeline-checkbox {
  flex-shrink: 0;
  padding-top: var(--spacing-md);
}

.timeline-checkbox input {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: var(--color-accent);
}

.timeline-content {
  flex: 1;
  padding: var(--spacing-lg);
  transition: all var(--transition-base);
  position: relative;
}

.timeline-item-checkbox {
  position: absolute;
  top: var(--spacing-lg);
  left: var(--spacing-lg);
  cursor: pointer;

  input[type="checkbox"] {
    width: 18px;
    height: 18px;
    cursor: pointer;
  }
}

.timeline-content:hover {
  box-shadow: var(--shadow-md);
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--spacing-md);
  padding-bottom: var(--spacing-md);
  border-bottom: 1px solid var(--color-border-light);
  transition: margin-left var(--transition-base);
}

.timeline-content.delete-mode .timeline-header {
  margin-left: 32px;
}

.timeline-device {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.timeline-device-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-accent) 100%);
  flex-shrink: 0;
  position: relative;
}

.timeline-device-icon::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 20px;
  height: 20px;
  background: white;
  border-radius: var(--radius-sm);
}

.brand-cisco {
  background: linear-gradient(135deg, #00bceb 0%, #005073 100%);
}

.brand-huawei {
  background: linear-gradient(135deg, #c7000b 0%, #8b0000 100%);
}

.brand-h3c {
  background: linear-gradient(135deg, #0066cc 0%, #003366 100%);
}

.brand-juniper {
  background: linear-gradient(135deg, #6b3fa0 0%, #4a2b70 100%);
}

.timeline-device-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.timeline-device-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.timeline-device-ip {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  font-family: monospace;
}

.timeline-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  flex-shrink: 0;
}

.timeline-time {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
}

.timeline-body {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-md);
}

.timeline-operation {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.timeline-operation-icon {
  font-size: var(--font-size-lg);
  flex-shrink: 0;
}

.timeline-operation-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.timeline-operation-type {
  font-size: var(--font-size-xs);
  color: var(--color-text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.timeline-operation-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.timeline-error {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm);
  background: rgba(184, 92, 92, 0.1);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--color-danger);
}

.timeline-error-icon {
  font-size: var(--font-size-base);
  color: var(--color-danger);
  flex-shrink: 0;
}

.timeline-error-message {
  font-size: var(--font-size-sm);
  color: var(--color-danger);
  flex: 1;
}

.timeline-footer {
  padding-top: var(--spacing-md);
}

.timeline-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--spacing-md);
}

.timeline-progress {
  flex: 1;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.timeline-action-buttons {
  display: flex;
  gap: var(--spacing-sm);
}



.luxury-button:hover .action-icon {
  transform: scale(1.1);
}

/* 备份对话框样式 */
.backup-dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 3000;
  padding: var(--spacing-lg);
}

.backup-dialog {
  width: 100%;
  max-width: 900px;
  max-height: 90vh;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.backup-dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-xl);
  /* border-bottom: 1px solid var(--color-border-light); */
}

.backup-dialog-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0 0 var(--spacing-xs) 0;
}

.backup-dialog-subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.backup-dialog-close {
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

.backup-dialog-close:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
}

.backup-dialog-body {
  padding: var(--spacing-xl);
  overflow-y: auto;
  flex: 1;
}

.backup-content {
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.backup-content-code {
  margin: 0;
  padding: var(--spacing-lg);
  font-family: monospace;
  font-size: var(--font-size-sm);
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 60vh;
  overflow-y: auto;
  background: var(--color-bg-primary);
  color: var(--color-text-primary);
}

.backup-content-code::-webkit-scrollbar {
  width: 8px;
}

.backup-content-code::-webkit-scrollbar-track {
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
}

.backup-content-code::-webkit-scrollbar-thumb {
  background: var(--color-border-light);
  border-radius: var(--radius-full);
}

.backup-content-code::-webkit-scrollbar-thumb:hover {
  background: var(--color-accent);
}

.timeline-progress-bar {
  flex: 1;
  height: 6px;
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.timeline-progress-fill {
  height: 100%;
  border-radius: var(--radius-full);
  transition: width var(--transition-slow);
}

.timeline-marker-success .timeline-progress-fill,
.timeline-progress-fill.timeline-marker-success {
  background: var(--color-success);
}

.timeline-marker-failed .timeline-progress-fill,
.timeline-progress-fill.timeline-marker-failed {
  background: var(--color-danger);
}

.timeline-marker-processing .timeline-progress-fill,
.timeline-progress-fill.timeline-marker-processing {
  background: var(--color-warning);
}

.timeline-progress-processing {
  animation: progress 2s infinite ease-in-out;
}

@keyframes progress {
  0% {
    transform: translateX(-100%);
  }

  100% {
    transform: translateX(100%);
  }
}

.timeline-progress-text {
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
  min-width: 40px;
  text-align: right;
}

/* 备份内容对话框样式 */
.backup-content-dialog {
  max-width: 950px;
  max-height: 90vh;
}

.backup-dialog-header-actions {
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
  max-height: 60vh;
  overflow-y: auto;
  background: var(--color-bg-primary);
  color: var(--color-text-primary);
  tab-size: 2;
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

/* 危险按钮样式 */
.luxury-button-danger {
  background: var(--color-danger);
  color: white;
}

.luxury-button-danger:hover {
  background: #a84a4a;
  box-shadow: var(--shadow-md);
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

/* 删除确认对话框样式 */
.delete-confirm-dialog {
  max-width: 500px;
  max-height: 400px;
}

.delete-confirm-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-lg);
  padding: var(--spacing-xl) 0;
}

.delete-confirm-icon {
  font-size: var(--font-size-4xl);
  opacity: 0.7;
}

.delete-confirm-text {
  font-size: var(--font-size-base);
  color: var(--color-text-primary);
  text-align: center;
  margin: 0;
  line-height: var(--line-height-relaxed);
}

.delete-confirm-warning {
  font-size: var(--font-size-sm);
  color: var(--color-danger);
  text-align: center;
  margin: 0;
  background: rgba(184, 92, 92, 0.1);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--color-danger);
  width: 100%;
}

.backup-dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-md);
  padding: var(--spacing-xl);
  /* border-top: 1px solid var(--color-border-light); */
}

/* 响应式调整 */
@media (max-width: 768px) {
  .history-header {
    justify-content: center;
  }

  .history-filters {
    width: 100%;
    flex-direction: row;
    justify-content: center;
    gap: var(--spacing-md);
  }

  .luxury-input-sm {
    min-width: 140px;
  }

  .history-stats {
    flex-direction: row;
    flex-wrap: wrap;
    gap: var(--spacing-sm);
  }

  .history-stat-card {
    min-width: calc(50% - var(--spacing-sm));
  }

  .timeline-item {
    gap: var(--spacing-xs);
  }

  .timeline-checkbox {
    margin-top: 6px;
  }

  .timeline-marker {
    width: 24px;
  }

  .timeline-content {
    padding: var(--spacing-md);
  }

  .timeline-header {
    flex-direction: column;
    gap: var(--spacing-sm);
    align-items: flex-start;
  }

  .timeline-meta {
    width: 100%;
    justify-content: flex-start;
    flex-wrap: wrap;
  }

  .timeline-actions {
    flex-direction: column;
    align-items: stretch;
    gap: var(--spacing-sm);
  }

  .timeline-progress {
    width: 100%;
  }

  .timeline-action-buttons {
    justify-content: center;
    flex-wrap: wrap;
  }

  .backup-content-dialog {
    max-width: 95vw;
  }

  .backup-dialog-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-md);
  }

  .backup-dialog-header-actions {
    width: 100%;
    flex-direction: row;
    justify-content: flex-end;
  }

  .backup-content-code {
    font-size: var(--font-size-xs);
  }
}

/* 小屏幕设备进一步优化 */
@media (max-width: 480px) {
  .history-stat-card {
    min-width: 100%;
  }

  .history-filters {
    flex-direction: column;
    align-items: stretch;
  }

  .luxury-input-sm {
    width: 100%;
    min-width: unset;
  }

  .timeline-checkbox {
    margin-top: 4px;
  }

  .timeline-content {
    padding: var(--spacing-sm);
  }

  .timeline-action-buttons {
    flex-direction: column;
    align-items: stretch;
  }

  .luxury-button-sm {
    width: 100%;
  }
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

/* 批量导入详情样式 */
.import-details {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.import-summary {
  display: flex;
  gap: var(--spacing-lg);
  padding: var(--spacing-lg);
  background: var(--color-bg-primary);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border-light);
}

.import-summary-item {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
  align-items: center;
  flex: 1;
}

.import-summary-label {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.import-summary-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
}

.import-summary-value.success {
  color: var(--color-success);
}

.import-summary-value.failed {
  color: var(--color-danger);
}

.import-devices {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.import-devices-title {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.import-devices-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
  max-height: 60vh;
  overflow-y: auto;
  padding-right: var(--spacing-sm);
}

.import-device-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: var(--spacing-md);
  background: var(--color-bg-primary);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border-light);
  transition: all var(--transition-base);
}

.import-device-item:hover {
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

.import-device-item.success {
  border-left: 4px solid var(--color-success);
}

.import-device-item.failed {
  border-left: 4px solid var(--color-danger);
}

.import-device-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
  flex: 1;
}

.import-device-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
}

.import-device-ip {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  font-family: monospace;
}

.import-device-brand {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.import-device-status {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
  align-items: flex-end;
  flex-shrink: 0;
}

.status-badge {
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status-badge.success {
  background: rgba(92, 141, 109, 0.2);
  color: var(--color-success);
}

.status-badge.failed {
  background: rgba(184, 92, 92, 0.2);
  color: var(--color-danger);
}

.import-device-error {
  font-size: var(--font-size-xs);
  color: var(--color-danger);
  background: rgba(184, 92, 92, 0.1);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-md);
  max-width: 300px;
  text-align: right;
}

/* 导入详情列表滚动条样式 */
.import-devices-list::-webkit-scrollbar {
  width: 6px;
}

.import-devices-list::-webkit-scrollbar-track {
  background: var(--color-bg-tertiary);
  border-radius: var(--radius-full);
}

.import-devices-list::-webkit-scrollbar-thumb {
  background: var(--color-border-light);
  border-radius: var(--radius-full);
  transition: background var(--transition-base);
}

.import-devices-list::-webkit-scrollbar-thumb:hover {
  background: var(--color-accent);
}
</style>
