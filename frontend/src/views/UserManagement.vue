<template>
  <div class="user-management">
    <div class="page-header">
      <button class="luxury-button luxury-button-accent" @click="openAddDialog">
        <span class="action-icon">+</span>
        新建用户
      </button>
    </div>
    
    <div class="luxury-card">
      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>创建时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.id }}</td>
              <td class="user-name">{{ user.username }}</td>
              <td>{{ user.email || '-' }}</td>
              <td>
                <span :class="['luxury-badge', user.is_admin ? 'luxury-badge-warning' : 'luxury-badge-info']">
                  {{ user.is_admin ? '管理员' : '普通用户' }}
                </span>
              </td>
              <td>
                <span :class="['status-badge', user.is_active ? 'status-active' : 'status-inactive']">
                  {{ user.is_active ? '启用' : '禁用' }}
                </span>
              </td>
              <td>{{ formatDate(user.created_at) }}</td>
              <td>
                <div class="action-buttons">
                  <button 
                    class="action-btn edit-btn" 
                    :class="{ 'disabled-btn': user.username === 'admin' }" 
                    @click="openEditDialog(user)" 
                    title="编辑"
                    :disabled="user.username === 'admin'"
                  >
                    <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M11 4H4C3.46957 4 2.96086 4.21071 2.58579 4.58579C2.21071 4.96086 2 5.46957 2 6V20C2 20.5304 2.21071 21.0391 2.58579 21.4142C2.96086 21.7893 3.46957 22 4 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      <path d="M18.5 2.50001C18.8978 2.10219 19.4374 1.87869 20 1.87869C20.5626 1.87869 21.1022 2.10219 21.5 2.50001C21.8978 2.89784 22.1213 3.4374 22.1213 4.00001C22.1213 4.56262 21.8978 5.10219 21.5 5.50001L12 15L8 16L9 12L18.5 2.50001Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                  </button>
                  <button 
                    v-if="user.username !== 'admin'" 
                    class="action-btn delete-btn" 
                    @click="confirmDelete(user)" 
                    title="删除"
                  >
                    <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <polyline points="3,6 5,6 21,6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      <path d="M19 6V20C19 20.5304 18.7893 21.0391 18.4142 21.4142C18.0391 21.7893 17.5304 22 17 22H7C6.46957 22 5.96086 21.7893 5.58579 21.4142C5.21071 21.0391 5 20.5304 5 20V6M8 6V4C8 3.46957 8.21071 2.96086 8.58579 2.58579C8.96086 2.21071 9.46957 2 10 2H14C14.5304 2 15.0391 2.21071 15.4142 2.58579C15.7893 2.96086 16 3.46957 16 4V6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="users.length === 0">
              <td colspan="7" class="empty-cell">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    
    <!-- 新建/编辑用户对话框 -->
    <div v-if="dialogVisible" class="dialog-overlay">
      <div class="dialog-card" @click.stop>
        <div class="dialog-header">
          <h2 class="dialog-title">{{ isEdit ? '编辑用户' : '新建用户' }}</h2>
          <button class="dialog-close" @click="closeDialog">×</button>
        </div>
        
        <div class="dialog-body">
          <div class="form-group">
            <label class="form-label">
              <span class="required">*</span>用户名
            </label>
            <input 
              v-model="form.username" 
              type="text" 
              class="luxury-input"
              placeholder="请输入用户名"
            >
          </div>
          
          <div class="form-group">
            <label class="form-label">邮箱</label>
            <input 
              v-model="form.email" 
              type="email" 
              class="luxury-input"
              placeholder="请输入邮箱（可选）"
            >
          </div>
          
          <div class="form-group">
            <label class="form-label">
              <span class="required">*</span>密码
            </label>
            <input 
              v-model="form.password" 
              type="password" 
              class="luxury-input"
              :placeholder="isEdit ? '留空则不修改密码' : '请输入密码'"
            >
          </div>
          
          <div class="form-group" v-if="isEdit">
            <label class="form-label">
              状态
              <span v-if="form.username === 'admin'" class="disabled-hint">（管理员账户无法修改）</span>
            </label>
            <div class="toggle-wrapper">
              <label class="toggle-switch" :class="{ 'disabled': form.username === 'admin' }">
                <input type="checkbox" v-model="form.is_active" :disabled="form.username === 'admin'">
                <span class="toggle-slider"></span>
              </label>
              <span class="toggle-label">{{ form.is_active ? '启用' : '禁用' }}</span>
            </div>
          </div>
          
          <div class="form-group" v-if="isEdit && form.username !== 'admin'">
            <label class="form-label">角色</label>
            <div class="toggle-wrapper">
              <label class="toggle-switch">
                <input type="checkbox" v-model="form.is_admin">
                <span class="toggle-slider"></span>
              </label>
              <span class="toggle-label">{{ form.is_admin ? '管理员' : '普通用户' }}</span>
            </div>
          </div>
        </div>
        
        <div class="dialog-footer">
          <button class="luxury-button luxury-button-ghost" @click="closeDialog">取消</button>
          <button class="luxury-button luxury-button-accent" @click="saveUser">保存</button>
        </div>
      </div>
    </div>
    
    <!-- 删除确认对话框 -->
    <div v-if="confirmDialogVisible" class="dialog-overlay">
      <div class="dialog-card dialog-card-small" @click.stop>
        <div class="dialog-header">
          <h2 class="dialog-title">确认删除</h2>
          <button class="dialog-close" @click="closeConfirmDialog">×</button>
        </div>
        
        <div class="dialog-body">
          <p class="confirm-text">确定要删除用户 <strong>{{ userToDelete?.username }}</strong> 吗？此操作不可恢复。</p>
        </div>
        
        <div class="dialog-footer">
          <button class="luxury-button luxury-button-ghost" @click="closeConfirmDialog">取消</button>
          <button class="luxury-button luxury-button-danger" @click="deleteUser">删除</button>
        </div>
      </div>
    </div>
    
    <!-- 消息提示 -->
    <div v-if="message" :class="['message-toast', messageType]">
      {{ message }}
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../utils/api'

const users = ref([])
const dialogVisible = ref(false)
const confirmDialogVisible = ref(false)
const isEdit = ref(false)
const userToDelete = ref(null)
const message = ref('')
const messageType = ref('success')

const form = reactive({
  id: null,
  username: '',
  email: '',
  password: '',
  is_active: true,
  is_admin: false
})

const loadUsers = async () => {
  try {
    const response = await api.get('/users')
    users.value = response.data
  } catch (error) {
    console.error('获取用户列表失败:', error)
    showMessage('获取用户列表失败', 'error')
  }
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const openAddDialog = () => {
  isEdit.value = false
  form.id = null
  form.username = ''
  form.email = ''
  form.password = ''
  form.is_active = true
  form.is_admin = false
  dialogVisible.value = true
}

const openEditDialog = (user) => {
  isEdit.value = true
  form.id = user.id
  form.username = user.username
  form.email = user.email || ''
  form.password = ''
  form.is_active = user.is_active
  form.is_admin = user.is_admin
  dialogVisible.value = true
}

const closeDialog = () => {
  dialogVisible.value = false
}

const saveUser = async () => {
  if (!form.username) {
    showMessage('用户名不能为空', 'error')
    return
  }
  
  if (!isEdit.value && !form.password) {
    showMessage('密码不能为空', 'error')
    return
  }
  
  if (form.password && form.password.length < 8) {
    showMessage('密码长度不能少于8位', 'error')
    return
  }
  
  try {
    if (isEdit.value) {
      const updateData = {
        username: form.username,
        email: form.email || null,
        is_active: form.is_active,
        is_admin: form.is_admin
      }
      if (form.password) {
        updateData.password = form.password
      }
      await api.post(`/users/${form.id}/update`, updateData)
      showMessage('用户编辑成功', 'success')
    } else {
      await api.post('/users', {
        username: form.username,
        email: form.email || null,
        password: form.password
      })
      showMessage('用户创建成功', 'success')
    }
    loadUsers()
    closeDialog()
  } catch (error) {
    console.error('保存用户失败:', error)
    if (error.response && error.response.data && error.response.data.detail) {
      showMessage(error.response.data.detail, 'error')
    } else {
      showMessage('保存用户失败', 'error')
    }
  }
}

const confirmDelete = (user) => {
  userToDelete.value = user
  confirmDialogVisible.value = true
}

const closeConfirmDialog = () => {
  confirmDialogVisible.value = false
  userToDelete.value = null
}

const deleteUser = async () => {
  try {
    await api.post(`/users/${userToDelete.value.id}/delete`)
    showMessage('用户删除成功', 'success')
    loadUsers()
    closeConfirmDialog()
  } catch (error) {
    console.error('删除用户失败:', error)
    if (error.response && error.response.data && error.response.data.detail) {
      showMessage(error.response.data.detail, 'error')
    } else {
      showMessage('删除用户失败', 'error')
    }
  }
}

const showMessage = (msg, type = 'success') => {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    message.value = ''
  }, 3000)
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.user-management {
  max-width: 1200px;
}

.page-header {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0;
}

.luxury-card {
  background: var(--color-bg-elevated);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--color-border-light);
  overflow: hidden;
}

.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 16px;
  text-align: left;
  border-bottom: 1px solid var(--color-border-light);
}

.data-table th {
  background: var(--color-bg-tertiary);
  font-weight: 600;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.data-table td {
  font-size: 14px;
  color: var(--color-text-primary);
}

.data-table tbody tr:hover {
  background: var(--color-bg-tertiary);
}

.user-name {
  font-weight: 500;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-active {
  background: rgba(92, 141, 109, 0.15);
  color: var(--color-success);
}

.status-inactive {
  background: rgba(184, 92, 92, 0.15);
  color: var(--color-danger);
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.action-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.edit-btn {
  background: rgba(201, 169, 98, 0.1);
  color: var(--color-accent);
}

.edit-btn:hover {
  background: rgba(201, 169, 98, 0.2);
}

.action-btn.disabled-btn {
  opacity: 0.3;
  cursor: not-allowed;
}

.action-btn:disabled {
  cursor: not-allowed;
}

.delete-btn {
  background: rgba(184, 92, 92, 0.1);
  color: var(--color-danger);
}

.delete-btn:hover {
  background: rgba(184, 92, 92, 0.2);
}

.empty-cell {
  text-align: center;
  color: var(--color-text-tertiary);
  padding: 48px !important;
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
  animation: fadeIn 0.25s ease-out;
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

.dialog-card {
  width: 100%;
  max-width: 480px;
  background: var(--color-bg-elevated);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
  animation: slideInUp 0.3s ease-out;
}

.dialog-card-small {
  max-width: 400px;
}

.dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
}

.dialog-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0;
}

.dialog-close {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-tertiary);
  border: none;
  border-radius: 6px;
  font-size: 20px;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.dialog-close:hover {
  background: var(--color-border-light);
}

.dialog-body {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-primary);
  display: flex;
  align-items: center;
  gap: 4px;
}

.required {
  color: var(--color-danger);
}

.toggle-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.toggle-switch {
  position: relative;
  width: 44px;
  height: 24px;
  cursor: pointer;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--color-border-medium);
  border-radius: 24px;
  transition: 0.3s;
}

.toggle-slider::before {
  content: '';
  position: absolute;
  width: 18px;
  height: 18px;
  left: 3px;
  bottom: 3px;
  background: white;
  border-radius: 50%;
  transition: 0.3s;
}

.toggle-switch input:checked + .toggle-slider {
  background: var(--color-accent);
}

.toggle-switch input:checked + .toggle-slider::before {
  transform: translateX(20px);
}

.toggle-switch.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.toggle-switch.disabled input {
  cursor: not-allowed;
}

.disabled-hint {
  font-size: 12px;
  color: var(--color-text-tertiary);
  font-weight: normal;
  margin-left: 8px;
}

.toggle-label {
  font-size: 14px;
  color: var(--color-text-primary);
}

.confirm-text {
  font-size: 14px;
  color: var(--color-text-primary);
  line-height: 1.6;
  margin: 0;
}

.confirm-text strong {
  color: var(--color-danger);
}

.luxury-button-danger {
  background: var(--color-danger);
  color: white;
}

.luxury-button-danger:hover {
  background: #a05050;
}

.message-toast {
  position: fixed;
  top: 24px;
  left: 50%;
  transform: translateX(-50%);
  padding: 14px 24px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  z-index: 2000;
  animation: slideDown 0.3s ease;
}

.message-toast.success {
  background: var(--color-success);
  color: white;
}

.message-toast.error {
  background: var(--color-danger);
  color: white;
}


@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}
</style>
