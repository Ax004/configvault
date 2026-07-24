# ConfigVault 网络设备配置备份系统部署文档

---

## 1. 系统要求

### 1.1 服务器资源

| 资源 | 最低配置 | 推荐配置 |
|------|----------|----------|
| CPU | 2核 | 4核 |
| 内存 | 4GB | 8GB |
| 硬盘 | 50GB | 100GB |

### 1.2 操作系统

- **Linux**：CentOS 7+、Ubuntu 18.04+、Debian 10+

### 1.3 软件依赖

- Docker 20.10+
- Docker Compose 1.29+

---

## 2. Docker Compose部署（生产环境）

### 2.1 环境准备

确保服务器已安装 Docker 和 Docker Compose：

```bash
# 检查 Docker 版本
docker --version

# 检查 Docker Compose 版本
docker-compose --version
```

如果未安装，请参考官方文档进行安装：
- Docker：https://docs.docker.com/get-docker/
- Docker Compose：https://docs.docker.com/compose/install/

### 2.2 构建镜像

```bash
# 进入项目根目录
cd configvault

# 构建后端镜像
docker build -f Dockerfile.backend -t configvault-backend:v2.0.0 .

# 构建前端镜像
docker build -f Dockerfile.frontend -t configvault-frontend:v2.0.0 .
```

### 2.3 启动服务

```bash
# 使用Docker Compose启动服务
docker-compose up -d
```

服务启动后：
- 前端页面：`http://<服务器IP>`
- API文档：`http://<服务器IP>:8000/docs`

### 2.4 默认账号

- 用户名：`admin`
- 密码：`admin@2026`

> **注意**：首次登录后，请立即修改默认密码。

### 2.5 数据持久化

数据库文件、密钥文件和日志文件会持久化到主机的 `./data` 和 `./log` 目录：

```bash
# 数据库文件
./data/configvault.db

# 加密密钥文件（用于加密设备密码）
./data/encryption_key.key

# JWT密钥文件（用于身份认证）
./data/secret_key.key

# 日志文件
./log/
```

**密钥管理说明**：
- 密钥文件在首次部署时自动生成，后续重启容器时读取已存在的密钥文件
- 密钥随数据卷持久化，容器重启不会丢失
- 请勿删除或修改密钥文件，否则已加密的设备密码将无法解密

### 2.6 停止服务

```bash
docker-compose down
```

### 2.7 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看后端服务日志
docker-compose logs -f backend

# 查看前端服务日志
docker-compose logs -f frontend
```

---

## 3. Docker Compose配置说明

### 3.1 docker-compose.yml 配置

```yaml
version: '3.8'

services:
  backend:
    image: configvault-backend:v2.0.0
    container_name: configvault-backend
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./log:/app/log
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped

  frontend:
    image: configvault-frontend:v2.0.0
    container_name: configvault-frontend
    ports:
      - "80:80"
    restart: unless-stopped
    depends_on:
      - backend

networks:
  default:
    name: configvault-network
```

### 3.2 配置项说明

| 配置项 | 说明 |
|--------|------|
| `image` | 使用的Docker镜像名称和标签 |
| `container_name` | 容器名称 |
| `ports` | 端口映射（主机端口:容器端口） |
| `volumes` | 数据卷挂载，实现数据持久化 |
| `environment` | 环境变量设置 |
| `restart` | 重启策略（unless-stopped：除非手动停止，否则自动重启） |
| `depends_on` | 依赖关系，frontend依赖backend启动 |

### 3.3 自定义配置

#### 修改端口

如果需要修改服务端口，编辑 `docker-compose.yml` 文件：

```yaml
services:
  backend:
    ports:
      - "8080:8000"  # 将后端端口改为8080

  frontend:
    ports:
      - "8081:80"  # 将前端端口改为8081
```

#### 添加环境变量

编辑 `docker-compose.yml` 文件，添加自定义环境变量：

```yaml
services:
  backend:
    environment:
      - PYTHONUNBUFFERED=1
```

---

## 4. 环境配置

### 4.1 环境变量

系统支持通过环境变量配置以下参数：

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `PYTHONUNBUFFERED` | 1 | Python输出缓冲设置，确保日志实时输出 |

> **说明**：
> - JWT密钥和数据库加密密钥会自动生成并持久化到 `./data/` 目录
> - 数据库路径为固定路径：`/app/data/configvault.db`（容器内）
> - 加密密钥文件路径：`/app/data/encryption_key.key`（容器内）
> - JWT密钥文件路径：`/app/data/secret_key.key`（容器内）
> - 服务器端口默认为8000，如需修改请修改 `docker-compose.yml`

### 4.2 数据库配置

系统使用 SQLite 数据库，数据库文件位于容器内的 `/app/data/configvault.db`，通过数据卷挂载到主机的 `./data/` 目录。

**数据库备份**：

```bash
# 备份数据库
cp ./data/configvault.db ./backup/configvault.db.backup.$(date +%Y%m%d)
```

**密钥备份**：

```bash
# 备份数据库加密密钥（重要！丢失后无法解密设备密码）
cp ./data/encryption_key.key ./backup/encryption_key.key.backup.$(date +%Y%m%d)

# 备份JWT密钥（重要！丢失后已登录用户需重新登录）
cp ./data/secret_key.key ./backup/secret_key.key.backup.$(date +%Y%m%d)
```

---

## 5. 安全配置

### 5.1 防火墙配置

```bash
# 开放HTTP端口（80）
firewall-cmd --zone=public --add-port=80/tcp --permanent

# 开放后端API端口（8000）如果需要直接访问
firewall-cmd --zone=public --add-port=8000/tcp --permanent

# 重新加载防火墙配置
firewall-cmd --reload
```

### 5.2 SSL/TLS 配置

建议使用 Let's Encrypt 配置 SSL 证书。需要修改 Nginx 配置文件（`nginx/nginx.conf`）。

```bash
# 安装 Certbot
yum install certbot python3-certbot-nginx -y

# 获取证书
certbot --nginx -d your-domain.com

# 自动续期
certbot renew --dry-run
```

### 5.3 密钥安全

- 加密密钥文件 `encryption_key.key` 和 JWT 密钥文件 `secret_key.key` 应妥善保管
- 丢失 `encryption_key.key` 后无法解密设备密码，需要重新添加所有设备
- 丢失 `secret_key.key` 后已登录用户需重新登录
- 建议定期备份密钥文件到安全位置
- 限制密钥文件的访问权限（建议设置为 `chmod 600`）

---

## 6. 部署验证

### 6.1 服务状态检查

```bash
# 查看容器状态
docker-compose ps

# 检查后端服务（访问API文档页面）
curl http://localhost:8000/docs

# 检查前端页面
curl http://localhost/
```

### 6.2 功能验证

1. 访问 `http://<服务器IP>`
2. 使用默认账号登录（admin/admin@2026）
3. 添加测试设备
4. 执行备份操作
5. 验证备份结果

---

## 7. 更新与升级

### 7.1 备份数据

```bash
# 停止服务
docker-compose down

# 备份数据库
cp ./data/configvault.db ./backup/configvault.db.backup.$(date +%Y%m%d)

# 备份加密密钥（重要）
cp ./data/encryption_key.key ./backup/encryption_key.key.backup.$(date +%Y%m%d)

# 备份JWT密钥（重要）
cp ./data/secret_key.key ./backup/secret_key.key.backup.$(date +%Y%m%d)
```

### 7.2 执行更新

```bash
# 更新代码
git pull

# 重新构建镜像
docker build -f Dockerfile.backend -t configvault-backend:v2.0.0 .
docker build -f Dockerfile.frontend -t configvault-frontend:v2.0.0 .

# 重启服务
docker-compose up -d
```

---

## 8. 回滚

如果更新出现问题，执行以下步骤回滚：

```bash
# 停止服务
docker-compose down

# 恢复代码
git revert HEAD

# 恢复数据库
cp ./backup/configvault.db.backup.xxxxxx ./data/configvault.db

# 恢复加密密钥
cp ./backup/encryption_key.key.backup.xxxxxx ./data/encryption_key.key

# 恢复JWT密钥
cp ./backup/secret_key.key.backup.xxxxxx ./data/secret_key.key

# 重启服务
docker-compose up -d
```

---

## 9. 常见问题

### 9.1 端口冲突

如果端口 80 或 8000 被占用，修改 `docker-compose.yml` 中的端口映射。

### 9.2 容器启动失败

```bash
# 查看容器日志
docker-compose logs backend

# 检查容器状态
docker-compose ps

# 检查Docker服务状态
systemctl status docker
```

### 9.3 数据库连接失败

检查数据库文件权限：

```bash
chmod 644 ./data/configvault.db
```

### 9.4 备份失败

确保服务器可以访问网络设备：

```bash
# 测试SSH连接
ssh username@device-ip

# 测试网络连通性
ping device-ip
```

### 9.5 加密密钥丢失

如果 `encryption_key.key` 文件丢失，所有已加密的设备密码将无法解密。解决方案：
1. 从备份中恢复密钥文件
2. 重新添加所有设备并输入密码

### 9.6 Docker镜像构建失败

```bash
# 检查Dockerfile是否正确
cat Dockerfile.backend
cat Dockerfile.frontend

# 检查网络连接
ping google.com

# 检查依赖文件
cat backend/requirements.txt
```

### 9.7 前端页面无法访问

```bash
# 检查前端容器状态
docker-compose ps frontend

# 检查前端日志
docker-compose logs frontend

# 检查端口是否开放
netstat -tlnp | grep 80
```
