<template>
  <div class="settings-container">
    <div class="settings-form">
      <div class="form-row">
        <label class="form-label">系统名称</label>
        <div class="form-value">
          <input 
            v-model="settings.system_name" 
            type="text" 
            class="form-input"
            placeholder="请输入系统名称"
            maxlength="50"
          >
          <span class="form-hint">设置后将显示在登录页面和导航栏顶部</span>
        </div>
      </div>

      <div class="form-row">
        <label class="form-label">系统图标</label>
        <div class="form-value">
          <div class="icon-upload-wrapper">
            <div class="icon-preview">
              <img 
                v-if="settings.system_icon" 
                :src="settings.system_icon" 
                alt="系统图标"
                class="icon-img"
              >
              <div v-else class="icon-placeholder">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </div>
            </div>
            <div class="icon-actions">
              <label class="upload-btn">
                <input type="file" accept="image/*" @change="handleIconUpload" class="file-input">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M12 15v-6m0 0l-3 3m3-3l3 3" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                上传图标
              </label>
              <button 
                v-if="settings.system_icon" 
                class="remove-btn" 
                @click="removeIcon"
              >
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                移除
              </button>
            </div>
          </div>
          <span class="form-hint">支持 png, jpg, jpeg, svg, ico 格式，建议尺寸 48x48px，最大2MB</span>
        </div>
      </div>

      <div class="form-row">
        <label class="form-label">会话超时时间</label>
        <div class="form-value">
          <div class="timeout-input-wrapper">
            <input 
              v-model.number="settings.session_timeout_minutes" 
              type="number" 
              class="form-input timeout-input"
              min="5"
              max="1440"
            >
            <span class="timeout-unit">分钟</span>
          </div>
          <span class="form-hint">用户无操作多久后自动退出登录，默认30分钟</span>
        </div>
      </div>

      <div class="form-footer">
        <button class="save-btn" @click="saveSettings" :disabled="loading">
          <span v-if="!loading">保存设置</span>
          <span v-else class="loading-spinner"></span>
        </button>
      </div>
    </div>

    <div v-if="message" :class="['message-toast', messageType]">
      {{ message }}
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../utils/api'

const loading = ref(false)
const message = ref('')
const messageType = ref('success')

const settings = reactive({
  system_name: 'ConfigVault',
  system_icon: '',
  session_timeout_minutes: 30
})

onMounted(() => {
  loadSettings()
})

const loadSettings = async () => {
  try {
    const response = await api.get('/settings/')
    const data = response.data
    settings.system_name = data.system_name || 'ConfigVault'
    settings.system_icon = data.system_icon || ''
    settings.session_timeout_minutes = data.session_timeout_minutes || 30
  } catch (error) {
    console.error('加载设置失败:', error)
  }
}

const saveSettings = async () => {
  if (!settings.system_name.trim()) {
    showMessage('请输入系统名称', 'error')
    return
  }

  loading.value = true
  try {
    await api.post('/settings/', settings)
    showMessage('设置保存成功', 'success')
  } catch (error) {
    console.error('保存设置失败:', error)
    showMessage('保存设置失败', 'error')
  } finally {
    loading.value = false
  }
}

const handleIconUpload = (event) => {
  const file = event.target.files[0]
  if (!file) return

  const allowedTypes = ['image/png', 'image/jpeg', 'image/svg+xml', 'image/x-icon', 'image/webp']
  if (!allowedTypes.includes(file.type) && !file.name.match(/\.(png|jpg|jpeg|svg|ico|webp)$/i)) {
    showMessage('不支持的文件格式', 'error')
    return
  }

  if (file.size > 2 * 1024 * 1024) {
    showMessage('文件大小超过限制（最大2MB）', 'error')
    return
  }

  validateIconSize(file, event)
}

const validateIconSize = (file, event) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    const img = new Image()
    img.onload = () => {
      const minSize = 48
      const maxSize = 512
      
      if (img.width < minSize || img.height < minSize) {
        showMessage(`图标尺寸太小，最小尺寸为 ${minSize}x${minSize}px，当前尺寸 ${img.width}x${img.height}px`, 'error')
        return
      }
      
      if (img.width > maxSize || img.height > maxSize) {
        showMessage(`图标尺寸太大，最大尺寸为 ${maxSize}x${maxSize}px，当前尺寸 ${img.width}x${img.height}px`, 'error')
        return
      }

      uploadIcon(file, event)
    }
    img.onerror = () => {
      if (file.type === 'image/svg+xml' || file.name.endsWith('.svg')) {
        uploadIcon(file, event)
        return
      }
      showMessage('无法读取图片尺寸，请尝试其他图片', 'error')
    }
    img.src = e.target.result
  }
  reader.onerror = () => {
    showMessage('读取图片失败', 'error')
  }
  reader.readAsDataURL(file)
}

const uploadIcon = async (file, event) => {
  loading.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/settings/upload-icon', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    settings.system_icon = response.data.system_icon
    showMessage('图标上传成功', 'success')
  } catch (error) {
    console.error('上传图标失败:', error)
    showMessage('上传图标失败', 'error')
  } finally {
    loading.value = false
    event.target.value = ''
  }
}

const removeIcon = () => {
  settings.system_icon = ''
}

const showMessage = (msg, type = 'success') => {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    message.value = ''
  }, 3000)
}
</script>

<style scoped>

.save-btn {
  padding: 12px 32px;
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #c9a962 0%, #d4bc7a 100%);
  border: none;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 4px 15px rgba(201, 169, 98, 0.25);
}

.save-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(201, 169, 98, 0.35);
}

.save-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  box-shadow: none;
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.settings-form {
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
  padding: 32px;
}

.form-row {
  display: flex;
  align-items: flex-start;
  padding: 20px 0;
  border-bottom: 1px solid #f0f0f0;
}

.form-row:last-child {
  border-bottom: 1px solid #f0f0f0;
}

.form-footer {
  display: flex;
  justify-content: flex-start;
  padding: 20px 0;
}

.form-label {
  width: 160px;
  flex-shrink: 0;
  font-size: 15px;
  font-weight: 600;
  color: #333;
  padding-top: 14px;
}

.form-value {
  flex: 1;
  min-width: 0;
}

.form-input {
  width: 100%;
  max-width: 400px;
  padding: 14px 18px;
  font-size: 15px;
  color: #1a1a1a;
  background: #ffffff;
  border: 1.5px solid #e0e0e0;
  border-radius: 10px;
  outline: none;
  transition: all 0.3s ease;
  box-sizing: border-box;
  font-family: inherit;
}

.form-input:focus {
  border-color: #c9a962;
  box-shadow: 0 0 0 4px rgba(201, 169, 98, 0.1);
  background: #fff;
}

.form-input::placeholder {
  color: #a0a0a0;
}

.form-hint {
  display: block;
  font-size: 13px;
  color: #888;
  margin-top: 10px;
  line-height: 1.5;
}

.timeout-input-wrapper {
  display: flex;
  align-items: center;
  gap: 14px;
}

.timeout-input {
  max-width: 160px;
}

.timeout-unit {
  font-size: 15px;
  color: #555;
  font-weight: 600;
}

.icon-upload-wrapper {
  display: flex;
  align-items: center;
  gap: 24px;
}

.icon-preview {
  width: 80px;
  height: 80px;
  border-radius: 12px;
  overflow: hidden;
  border: 2px dashed #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fafbfc;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

.icon-preview:hover {
  border-color: #c9a962;
  background: rgba(201, 169, 98, 0.03);
}

.icon-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.icon-placeholder {
  width: 36px;
  height: 36px;
  color: #bbb;
}

.icon-placeholder svg {
  width: 100%;
  height: 100%;
}

.icon-actions {
  display: flex;
  gap: 14px;
}

.upload-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 600;
  color: #c9a962;
  background: rgba(201, 169, 98, 0.08);
  border: 1.5px solid rgba(201, 169, 98, 0.3);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.upload-btn:hover {
  background: rgba(201, 169, 98, 0.15);
  border-color: rgba(201, 169, 98, 0.5);
}

.file-input {
  display: none;
}

.upload-btn svg {
  width: 18px;
  height: 18px;
}

.remove-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 600;
  color: #b85c5c;
  background: rgba(184, 92, 92, 0.08);
  border: 1.5px solid rgba(184, 92, 92, 0.3);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.remove-btn:hover {
  background: rgba(184, 92, 92, 0.15);
  border-color: rgba(184, 92, 92, 0.5);
}

.remove-btn svg {
  width: 18px;
  height: 18px;
}

.message-toast {
  position: fixed;
  top: 32px;
  left: 50%;
  transform: translateX(-50%);
  padding: 14px 28px;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 600;
  z-index: 2000;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
  animation: slideDown 0.3s ease;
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

.message-toast.success {
  background: #5c8d6d;
  color: #fff;
}

.message-toast.error {
  background: #b85c5c;
  color: #fff;
}

@media (max-width: 767px) {

  .settings-form {
    padding: 20px;
  }

  .form-row {
    flex-direction: column;
    gap: 12px;
  }

  .form-label {
    width: auto;
    padding-top: 0;
  }

  .form-input {
    max-width: 100%;
  }

  .icon-upload-wrapper {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .icon-preview {
    width: 100px;
    height: 100px;
  }

  .form-footer {
    justify-content: flex-start;
  }
}
</style>