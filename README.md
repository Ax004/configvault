# ConfigVault - 网络设备配置备份系统

## 系统简介

ConfigVault 是一个专业的网络设备配置备份系统，旨在帮助网络管理员高效管理网络设备配置，确保配置安全和可追溯性。

## 功能特性

### 核心功能

- **设备管理**：添加、编辑、删除网络设备，支持SSH/Telnet协议
- **厂商管理**：管理网络设备厂商信息，自定义备份和配置命令
- **配置备份**：手动备份、定时备份和批量备份设备配置
- **配置管理**：查看配置历史，对比不同版本的配置差异
- **配置下发**：向设备发送配置命令（仅管理员）
- **操作历史**：查看所有操作记录，支持状态追踪和错误排查
- **用户管理**：管理系统用户，支持管理员和普通用户权限
- **系统设置**：配置系统参数（仅管理员）

### 技术特点

- 支持多种网络设备厂商（Cisco、华为、H3C、Juniper、锐捷等）
- 使用 Fernet (AES-128-CBC) 加密存储设备密码
- 使用 bcrypt 哈希存储用户密码
- 定时备份任务管理，自动执行备份
- 配置版本对比功能，高亮显示差异
- JWT令牌认证，基于角色的访问控制（RBAC）

## 技术架构

### 前端技术栈

- Vue 3、Element Plus、Vue Router、Axios、Vite

### 后端技术栈

- Python 3.9+、FastAPI、SQLAlchemy、Pydantic、Netmiko、bcrypt、python-jose、cryptography

### 数据库

- SQLite（轻量级数据库，无需单独安装）

## 快速开始

### 环境要求

- Docker 20.10+
- Docker Compose 1.29+

### 生产环境部署

#### 1. 构建镜像

```bash
# 解压安装包
tar -xzvf configvault.tar.gz

# 进入项目根目录
cd configvault

# 导入后端镜像
docker load -i configvault-backend-v2.0.0.tar.gz

# 导入前端镜像
docker load -i configvault-frontend-v2.0.0.tar.gz
```

#### 2. 启动服务

```bash
# 使用Docker Compose启动服务
docker compose up -d
```

服务启动后：

- 前端页面：`http://<服务器IP>`
- API文档：`http://<服务器IP>:8000/docs`

#### 3. 默认账号

- 用户名：`admin`
- 密码：`admin@2026`

> **注意**：首次登录后，请立即修改默认密码。

#### 4. 数据持久化

数据库文件和日志文件会持久化到主机的 `./data` 和 `./log` 目录：

```bash
# 数据库文件
./data/configvault.db

# 日志文件
./log/
```

#### 5. 停止服务

```bash
docker-compose down
```

## 文档链接

- [架构设计文档](ARCHITECTURE.md) - 详细的系统架构设计、目录结构和API端点
- [部署安装文档](DEPLOYMENT.md) - Docker部署和配置指南
- [操作使用手册](OPERATE.md) - 系统功能操作说明

