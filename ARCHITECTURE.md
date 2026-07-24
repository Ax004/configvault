# ConfigVault 网络设备配置备份系统架构设计

***

## 1. 项目目录结构

```
configvault/
├── backend/                    # 后端代码
│   ├── routers/                # API路由模块
│   │   ├── users.py            # 用户管理API
│   │   ├── devices.py          # 设备管理API
│   │   ├── manufacturers.py    # 厂商管理API
│   │   ├── backups.py          # 配置备份API
│   │   ├── deploys.py          # 配置下发API
│   │   ├── history.py          # 操作历史API
│   │   └── settings.py         # 系统设置API
│   ├── middleware/             # 中间件
│   │   └── error_handling.py   # 错误处理中间件
│   ├── main.py                 # 启动文件，包含定时任务调度器
│   ├── models.py               # SQLAlchemy数据库模型
│   ├── schemas.py              # Pydantic数据验证模型
│   ├── database.py             # 数据库配置和加密工具(Fernet)
│   ├── auth.py                 # JWT认证模块(bcrypt)
│   ├── network_utils.py        # 网络设备交互工具(Netmiko)
│   ├── requirements.txt        # Python依赖列表
│   └── log/                    # 日志目录
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── views/              # 页面组件
│   │   │   ├── Login.vue               # 登录页面
│   │   │   ├── DeviceManagement.vue    # 设备管理页面
│   │   │   ├── ManufacturerManagement.vue # 厂商管理页面
│   │   │   ├── ConfigBackup.vue        # 配置备份页面
│   │   │   ├── ConfigManagement.vue    # 配置管理页面
│   │   │   ├── ConfigDeploy.vue        # 配置下发页面
│   │   │   ├── OperationHistory.vue    # 操作历史页面
│   │   │   ├── UserManagement.vue      # 用户管理页面
│   │   │   └── SystemSettings.vue      # 系统设置页面
│   │   ├── router/             # 路由配置
│   │   │   └── index.js        # 路由定义
│   │   └── utils/              # 工具函数
│   │       ├── api.js          # API请求封装
│   │       ├── brandUtils.js   # 厂商工具函数
│   │       └── eventBus.js     # 事件总线
│   ├── package.json            # 前端依赖配置
│   └── vite.config.js          # Vite构建配置
├── nginx/                      # Nginx配置
│   └── nginx.conf              # Nginx反向代理配置
├── data/                       # 数据库持久化目录(Docker挂载)
├── log/                        # 日志持久化目录(Docker挂载)
├── docker-compose.yml          # Docker Compose编排文件
├── Dockerfile.backend          # 后端Docker镜像构建文件
├── Dockerfile.frontend         # 前端Docker镜像构建文件
├── .dockerignore               # Docker忽略文件
├── .gitignore                  # Git忽略文件
├── README.md                   # 项目说明文档
├── ARCHITECTURE.md             # 架构设计文档
├── DEPLOYMENT.md               # 部署安装文档
└── OPERATE.md                  # 操作使用手册
```

***

## 2. 技术选型

### 2.1 前端

| 技术           | 版本  | 用途                     |
| ------------ | --- | ---------------------- |
| Vue 3        | 3.x | 使用组合式API，提供响应式数据管理     |
| Element Plus | 2.x | 提供UI组件，包括表格、表单、对话框等    |
| Vue Router   | 4.x | 实现页面路由管理               |
| Axios        | 1.x | 处理HTTP请求，与后端API交互      |
| Vite         | 5.x | 前端构建工具，提供快速的开发服务器和构建速度 |

### 2.2 后端

| 技术           | 版本     | 用途                    |
| ------------ | ------ | --------------------- |
| Python       | 3.9+   | 使用现代Python语法和特性       |
| FastAPI      | 0.100+ | 高性能Web框架，提供自动API文档生成  |
| SQLAlchemy   | 2.x    | ORM库，用于数据库操作          |
| Pydantic     | 2.x    | 数据验证库，用于请求和响应数据的验证    |
| Netmiko      | 4.x    | 用于与网络设备交互，执行配置备份和下发操作 |
| bcrypt       | 4.x    | 用户密码哈希加密              |
| python-jose  | 3.x    | JWT令牌生成和验证            |
| passlib      | 1.7.x  | 密码哈希和验证               |
| cryptography | 4.x    | Fernet对称加密，用于设备密码存储   |

### 2.3 数据库

| 数据库    | 用途                         |
| ------ | -------------------------- |
| SQLite | 轻量级数据库，适合中小型应用，无需单独安装数据库服务 |

### 2.4 网络设备连接

| 技术       | 用途                               |
| -------- | -------------------------------- |
| Netmiko  | Python库，用于自动化网络设备配置管理，支持多种网络设备厂商 |
| Paramiko | SSH协议实现，作为Netmiko的底层依赖           |

***

## 3. 系统架构

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户浏览器                                │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              Vue 3 + Element Plus                       │    │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐         │    │
│  │  │设备  │ │厂商  │ │备份  │ │配置  │ │下发  │ ...       │    │
│  │  │管理  │ │管理  │ │管理  │ │对比  │ │管理  │         │    │
│  │  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘         │    │
│  └─────┼────────┼────────┼────────┼────────┼──────────────┘    │
│        └────────┴────────┴────────┴────────┴───────────────────┘
│                           │ HTTP/HTTPS                          │
├───────────────────────────┼─────────────────────────────────────┤
│                        Nginx                                   │
│              (反向代理 / 静态文件服务)                            │
├───────────────────────────┼─────────────────────────────────────┤
│                           │ HTTP                                │
├───────────────────────────┼─────────────────────────────────────┤
│                        FastAPI                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   认证模块   │  │  路由模块    │  │  定时任务    │             │
│  │   (Auth)    │  │ (Routers)   │  │ (Scheduler) │             │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘             │
│         └────────────────┼────────────────┘                     │
│                          │                                      │
│  ┌─────────────┐  ┌──────┴──────┐  ┌─────────────┐             │
│  │   数据库    │  │  网络工具    │  │  加密模块    │             │
│  │ (SQLAlchemy)│  │(Netmiko)   │  │ (Fernet)    │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
├─────────────────────────────────────────────────────────────────┤
│                      SQLite 数据库                               │
│                (configvault.db)                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 前端架构

#### 3.2.1 组件结构

```
src/
├── views/                  # 页面组件
│   ├── Login.vue           # 登录页面
│   ├── DeviceManagement.vue    # 设备管理页面
│   ├── ManufacturerManagement.vue # 厂商管理页面
│   ├── ConfigBackup.vue    # 配置备份页面
│   ├── ConfigManagement.vue    # 配置管理页面
│   ├── ConfigDeploy.vue    # 配置下发页面
│   ├── OperationHistory.vue    # 操作历史页面
│   ├── UserManagement.vue  # 用户管理页面
│   └── SystemSettings.vue  # 系统设置页面
├── router/                 # 路由配置
│   └── index.js            # 路由定义
├── utils/                  # 工具函数
│   ├── api.js              # API请求封装
│   ├── brandUtils.js       # 厂商工具函数
│   └── eventBus.js         # 事件总线
├── App.vue                 # 根组件
└── main.js                 # 入口文件
```

#### 3.2.2 状态管理

- 使用 Vue 3 组合式API (Composition API)
- 使用 `ref` 和 `reactive` 管理组件状态
- 使用 `provide/inject` 进行跨组件通信
- 使用 `eventBus` 处理全局事件

#### 3.2.3 路由设计

| 路由             | 组件                         | 权限要求 |
| -------------- | -------------------------- | ---- |
| /login         | Login.vue                  | 无    |
| /devices       | DeviceManagement.vue       | 登录用户 |
| /manufacturers | ManufacturerManagement.vue | 登录用户 |
| /backups       | ConfigBackup.vue           | 登录用户 |
| /configs       | ConfigManagement.vue       | 登录用户 |
| /deploys       | ConfigDeploy.vue           | 管理员  |
| /history       | OperationHistory.vue       | 登录用户 |
| /users         | UserManagement.vue         | 管理员  |
| /settings      | SystemSettings.vue         | 管理员  |

### 3.3 后端架构

#### 3.3.1 模块结构

```
backend/
├── main.py                 # 应用入口，FastAPI实例创建，定时任务调度器
├── database.py             # 数据库配置，Session创建，加密工具(Fernet)
├── models.py               # SQLAlchemy模型定义
├── schemas.py              # Pydantic数据验证模型
├── auth.py                 # JWT认证模块(bcrypt)
├── network_utils.py        # 网络设备交互工具(Netmiko)
├── routers/                # API路由
│   ├── __init__.py
│   ├── users.py            # 用户管理API
│   ├── devices.py          # 设备管理API
│   ├── manufacturers.py    # 厂商管理API
│   ├── backups.py          # 配置备份API
│   ├── deploys.py          # 配置下发API
│   ├── history.py          # 操作历史API
│   └── settings.py         # 系统设置API
└── middleware/             # 中间件
    ├── __init__.py
    └── error_handling.py   # 错误处理中间件
```

#### 3.3.2 API设计原则

1. **RESTful设计**：使用标准的HTTP方法
2. **统一响应格式**：所有API返回统一的JSON格式
3. **错误处理**：使用HTTP状态码表示错误类型
4. **认证授权**：使用JWT令牌进行认证，权限控制基于用户角色
5. **参数验证**：使用Pydantic进行请求参数验证
6. **API文档**：自动生成OpenAPI文档

> **注意**：系统使用POST方法处理更新和删除操作，而非PUT/DELETE，以防止安全设备误判拦截请求。

#### 3.3.3 认证流程

```
1. 用户登录 → POST /token
2. 服务器验证用户名密码（bcrypt验证）
3. 生成JWT令牌返回给客户端
4. 客户端在后续请求中携带Authorization头（Bearer令牌）
5. 服务器验证JWT令牌
6. 获取当前用户信息
7. 执行API逻辑
```

#### 3.3.4 定时任务调度

系统使用线程实现定时任务调度：

- **调度器类**：`Scheduler` 在 `main.py` 中定义
- **调度频率**：每分钟检查一次待执行任务
- **任务类型**：支持单设备定时备份和批量定时备份
- **任务状态**：待执行 → 进行中 → 成功/失败
- **任务识别**：通过操作名称中包含"定时任务: "前缀识别

***

## 4. 功能模块设计

### 4.1 设备管理

| 功能   | API                       | 说明                  |
| ---- | ------------------------- | ------------------- |
| 设备列表 | GET /devices              | 获取所有设备列表            |
| 设备详情 | GET /devices/{id}         | 获取单个设备详情            |
| 新建设备 | POST /devices             | 创建新设备               |
| 编辑设备 | POST /devices/{id}/update | 更新设备信息              |
| 删除设备 | POST /devices/{id}/delete | 删除设备及相关备份           |
| 批量导入 | POST /devices/batch       | 通过CSV/Excel文件批量导入设备 |

### 4.2 厂商管理

| 功能   | API                             | 说明       |
| ---- | ------------------------------- | -------- |
| 厂商列表 | GET /manufacturers              | 获取所有厂商列表 |
| 厂商详情 | GET /manufacturers/{id}         | 获取单个厂商详情 |
| 新建厂商 | POST /manufacturers             | 创建新厂商    |
| 编辑厂商 | POST /manufacturers/{id}/update | 更新厂商信息   |
| 删除厂商 | POST /manufacturers/{id}/delete | 删除厂商     |

### 4.3 配置备份

| 功能   | API                       | 说明                     |
| ---- | ------------------------- | ---------------------- |
| 备份列表 | GET /backups              | 获取备份列表，支持按device\_id筛选 |
| 备份详情 | GET /backups/{id}         | 获取备份详情和配置内容            |
| 执行备份 | POST /backups             | 执行设备配置备份（支持立即和定时）      |
| 批量备份 | POST /backups/batch       | 批量执行设备配置备份（后台线程异步）     |
| 删除备份 | POST /backups/{id}/delete | 删除备份记录                 |

### 4.4 配置管理

| 功能   | API               | 说明                          |
| ---- | ----------------- | --------------------------- |
| 配置历史 | GET /backups      | 获取设备的所有备份历史（通过device\_id参数） |
| 配置详情 | GET /backups/{id} | 查看单个配置内容                    |

### 4.5 配置下发（仅管理员）

| 功能   | API                | 说明                  |
| ---- | ------------------ | ------------------- |
| 执行下发 | POST /deploy       | 向设备发送配置命令           |
| 批量下发 | POST /deploy/batch | 批量向设备发送配置命令（后台线程异步） |

### 4.6 配置对比

| 功能   | API           | 说明                     |
| ---- | ------------- | ---------------------- |
| 配置对比 | POST /compare | 对比两个版本的配置差异（使用difflib） |

### 4.7 操作历史

| 功能   | API                       | 说明               |
| ---- | ------------------------- | ---------------- |
| 历史列表 | GET /history/             | 获取所有操作记录，支持筛选和分页 |
| 历史详情 | GET /history/{id}         | 获取操作记录详情         |
| 删除历史 | POST /history/{id}/delete | 删除操作记录           |
| 批量删除 | POST /history/batch       | 批量删除操作记录         |

### 4.8 用户管理（仅管理员）

| 功能     | API                     | 说明              |
| ------ | ----------------------- | --------------- |
| 用户列表   | GET /users/             | 获取用户列表          |
| 用户详情   | GET /users/{id}         | 获取用户详情          |
| 新建用户   | POST /users/            | 创建新用户           |
| 编辑用户   | POST /users/{id}/update | 更新用户信息          |
| 删除用户   | POST /users/{id}/delete | 删除用户（不能删除admin） |
| 当前用户   | GET /users/me           | 获取当前登录用户信息      |
| 更新当前用户 | PUT /users/me           | 更新当前用户信息（含密码修改） |

### 4.9 系统设置（仅管理员）

| 功能   | API            | 说明     |
| ---- | -------------- | ------ |
| 获取设置 | GET /settings  | 获取系统设置 |
| 更新设置 | POST /settings | 更新系统设置 |

***

## 5. 数据库设计

### 5.1 数据库表关系图

```
┌──────────────┐       ┌──────────────┐
│    users     │       │manufacturers │
├──────────────┤       ├──────────────┤
│ id (PK)      │       │ id (PK)      │
│ username     │       │ name         │
│ email        │       │ device_type  │
│ hashed_pwd   │       │ enter_cmd    │
│ is_active    │       │ save_cmd     │
│ is_admin     │       │ backup_cmd   │
└──────────────┘       └──────┬───────┘
                              │
                              │ 1:N
                              ▼
┌──────────────┐       ┌──────────────┐
│   history    │       │   devices    │
├──────────────┤       ├──────────────┤
│ id (PK)      │       │ id (PK)      │
│ device_id(FK)│◄──────│ name         │
│ op_type      │       │ ip           │
│ op_name      │       │ mfr_id (FK)  │
│ status       │       │ username     │
│ error_msg    │       │ password     │
│ commands     │       │ protocol     │
└──────────────┘       └──────┬───────┘
                              │
                              │ 1:N
                              ▼
                    ┌──────────────┐
                    │config_backups│
                    ├──────────────┤
                    │ id (PK)      │
                    │ device_id(FK)│
                    │ backup_name  │
                    │ backup_content│
                    │ backup_time  │
                    └──────────────┘
```

### 5.2 设备表（devices）

| 字段               | 类型       | 约束                                   | 说明               |
| ---------------- | -------- | ------------------------------------ | ---------------- |
| id               | Integer  | PRIMARY KEY, AUTO\_INCREMENT         | 主键               |
| name             | String   | NOT NULL                             | 设备名称             |
| ip               | String   | NOT NULL, UNIQUE, INDEX              | 设备IP地址           |
| manufacturer\_id | Integer  | FOREIGN KEY, NOT NULL, INDEX         | 厂商ID             |
| username         | String   | NOT NULL                             | 登录用户名            |
| password         | String   | NOT NULL                             | Fernet加密后的登录密码   |
| protocol         | String   | NOT NULL, DEFAULT='ssh'              | 连接协议（ssh/telnet） |
| created\_at      | DateTime | DEFAULT CURRENT\_TIMESTAMP           | 创建时间             |
| updated\_at      | DateTime | DEFAULT CURRENT\_TIMESTAMP ON UPDATE | 更新时间             |

### 5.3 厂商表（manufacturers）

| 字段                     | 类型       | 约束                                      | 说明       |
| ---------------------- | -------- | --------------------------------------- | -------- |
| id                     | Integer  | PRIMARY KEY, AUTO\_INCREMENT            | 主键       |
| name                   | String   | NOT NULL, UNIQUE                        | 厂商名称     |
| device\_type           | String   | NOT NULL, DEFAULT='generic'             | 设备类型     |
| enter\_config\_command | String   | NOT NULL                                | 进入配置模式命令 |
| save\_config\_command  | String   | NOT NULL                                | 保存配置命令   |
| backup\_command        | String   | NOT NULL, DEFAULT='show running-config' | 备份配置命令   |
| created\_at            | DateTime | DEFAULT CURRENT\_TIMESTAMP              | 创建时间     |
| updated\_at            | DateTime | DEFAULT CURRENT\_TIMESTAMP ON UPDATE    | 更新时间     |

### 5.4 配置备份表（config\_backups）

| 字段              | 类型       | 约束                           | 说明                |
| --------------- | -------- | ---------------------------- | ----------------- |
| id              | Integer  | PRIMARY KEY, AUTO\_INCREMENT | 主键                |
| device\_id      | Integer  | FOREIGN KEY, NOT NULL, INDEX | 设备ID              |
| backup\_name    | String   | NOT NULL                     | 备份名称（格式：设备名\_时间戳） |
| backup\_content | Text     | NOT NULL                     | 备份内容（配置文件文本）      |
| backup\_time    | DateTime | DEFAULT CURRENT\_TIMESTAMP   | 备份时间              |
| created\_at     | DateTime | DEFAULT CURRENT\_TIMESTAMP   | 创建时间              |

### 5.5 操作历史表（operation\_history）

| 字段              | 类型       | 约束                           | 说明                         |
| --------------- | -------- | ---------------------------- | -------------------------- |
| id              | Integer  | PRIMARY KEY, AUTO\_INCREMENT | 主键                         |
| device\_id      | Integer  | FOREIGN KEY, NOT NULL, INDEX | 设备ID（批量操作为0）               |
| operation\_type | String   | NOT NULL                     | 操作类型（备份/批量备份/下发/批量下发/批量导入） |
| operation\_name | String   | NOT NULL                     | 操作名称（含结果统计）                |
| execution\_time | DateTime | DEFAULT CURRENT\_TIMESTAMP   | 执行时间                       |
| status          | String   | NOT NULL                     | 执行状态（待执行/进行中/成功/失败）        |
| error\_message  | Text     | NULL                         | 失败原因                       |
| commands        | Text     | NULL                         | 存储下发的命令或批量任务的设备列表和结果       |
| created\_at     | DateTime | DEFAULT CURRENT\_TIMESTAMP   | 创建时间                       |

### 5.6 用户表（users）

| 字段               | 类型       | 约束                                   | 说明           |
| ---------------- | -------- | ------------------------------------ | ------------ |
| id               | Integer  | PRIMARY KEY, AUTO\_INCREMENT         | 主键           |
| username         | String   | NOT NULL, UNIQUE, INDEX              | 用户名          |
| email            | String   | UNIQUE, INDEX, NULL                  | 邮箱地址         |
| hashed\_password | String   | NOT NULL                             | bcrypt哈希后的密码 |
| is\_active       | Boolean  | DEFAULT TRUE                         | 是否激活         |
| is\_admin        | Boolean  | DEFAULT FALSE                        | 是否为管理员       |
| created\_at      | DateTime | DEFAULT CURRENT\_TIMESTAMP           | 创建时间         |
| updated\_at      | DateTime | DEFAULT CURRENT\_TIMESTAMP ON UPDATE | 更新时间         |

### 5.7 系统设置表（system\_settings）

| 字段                        | 类型       | 约束                                   | 说明         |
| ------------------------- | -------- | ------------------------------------ | ---------- |
| id                        | Integer  | PRIMARY KEY, AUTO\_INCREMENT         | 主键         |
| system\_name              | String   | NOT NULL, DEFAULT='ConfigVault'      | 系统名称       |
| system\_icon              | String   | NULL                                 | 系统图标       |
| session\_timeout\_minutes | Integer  | NOT NULL, DEFAULT=30                 | 会话超时时间（分钟） |
| timezone                  | String   | NOT NULL, DEFAULT='Asia/Shanghai'    | 时区         |
| date\_format              | String   | NOT NULL, DEFAULT='YYYY-MM-DD'       | 日期格式       |
| time\_format              | String   | NOT NULL, DEFAULT='HH:mm:ss'         | 时间格式       |
| created\_at               | DateTime | DEFAULT CURRENT\_TIMESTAMP           | 创建时间       |
| updated\_at               | DateTime | DEFAULT CURRENT\_TIMESTAMP ON UPDATE | 更新时间       |

***

## 6. 系统流程

### 6.1 设备管理流程

```
用户进入设备管理页面
    ↓
查看设备列表（分页、搜索）
    ↓
[操作选择]
├─ 新建设备 → 填写设备信息 → 验证数据 → 加密密码(Fernet) → 保存到数据库 → 成功提示
├─ 编辑设备 → 加载设备信息 → 修改设备信息 → 验证数据 → 更新数据库 → 成功提示
├─ 删除设备 → 确认删除 → 删除设备及关联备份/历史 → 更新数据库 → 成功提示
└─ 批量导入 → 上传CSV/Excel → 解析文件 → 逐行验证 → 批量保存 → 返回结果统计
```

### 6.2 配置备份流程

```
用户进入配置备份页面
    ↓
选择需要备份的设备
    ↓
[备份方式选择]
├─ 立即备份 → 创建操作历史记录(进行中) → 调用Netmiko连接设备 → 执行备份命令 → 获取配置内容 → 保存到数据库 → 更新操作历史(成功/失败) → 返回结果
└─ 定时备份 → 设置备份时间 → 创建操作历史记录(待执行) → 返回任务ID → 调度器每分钟检查 → 到达时间后执行备份
```

### 6.3 批量备份流程

```
用户选择多个设备
    ↓
点击批量备份按钮
    ↓
创建批量备份任务（进行中状态）
    ↓
启动后台线程异步执行
    ↓
后台遍历设备列表
    ├─ 设备1: 连接 → 备份 → 保存 → 记录结果
    ├─ 设备2: 连接 → 备份 → 保存 → 记录结果
    └─ ...
    ↓
汇总备份结果（成功/失败数量）
    ↓
更新任务状态和操作名称
    ↓
用户在操作历史中查看进度和结果
```

### 6.4 配置对比流程

```
用户进入配置管理页面
    ↓
选择设备
    ↓
查看设备的备份历史
    ↓
选择两个备份版本
    ↓
点击对比按钮 → POST /compare
    ↓
服务器使用difflib对比两个版本的配置内容
    ↓
生成差异报告（unchanged/added/removed）
    ↓
前端高亮显示差异
```

### 6.5 配置下发流程

```
管理员进入配置下发页面
    ↓
选择设备
    ↓
输入配置命令（多行）
    ↓
点击执行按钮 → POST /deploy
    ↓
创建操作历史记录(进行中)
    ↓
调用Netmiko连接设备
    ↓
执行命令（进入配置模式 → 执行命令 → 保存配置）
    ↓
记录操作结果到数据库
    ↓
返回执行结果给前端
```

### 6.6 用户认证流程

```
用户访问登录页面
    ↓
输入用户名和密码
    ↓
点击登录按钮 → POST /token
    ↓
服务器验证用户名密码（bcrypt验证）
    ├─ 验证失败 → 返回错误信息
    ├─ 用户被禁用 → 返回错误信息
    └─ 验证成功 → 生成JWT令牌
    ↓
返回令牌给前端
    ↓
前端保存令牌到localStorage
    ↓
跳转到首页
    ↓
后续请求携带Authorization头（Bearer令牌）
```

***

## 7. 安全性考虑

### 7.1 密码存储

- 设备登录密码使用 **Fernet (AES-128-CBC)** 对称加密存储
- 用户密码使用 **bcrypt** 哈希存储
- 加密密钥存储在 `backend/encryption_key.key` 文件中，系统启动时自动生成
- 密钥文件应妥善保管，丢失后无法解密设备密码

### 7.2 API认证

- 使用 **JWT** 令牌进行身份认证
- 令牌过期时间可配置（通过系统设置，默认30分钟）
- 所有API请求需要携带有效令牌（除登录接口）
- 令牌存储在客户端localStorage

### 7.3 权限控制

- 基于角色的访问控制（RBAC）
- 普通用户：设备管理、厂商管理、配置备份、配置管理、操作历史
- 管理员：所有功能，包括配置下发、用户管理和系统设置
- 路由层面和API层面双重权限验证
- 使用 `Depends(auth.get_current_active_user)` 验证登录
- 使用 `Depends(get_admin_user)` 验证管理员权限

### 7.4 输入验证

- 使用 **Pydantic** 进行请求参数验证
- 对用户输入进行严格验证，防止注入攻击
- IP地址格式验证
- 命令长度限制
- SQL注入防护（使用ORM，不拼接SQL）

### 7.5 错误处理

- 统一的错误处理中间件
- 合理处理错误，避免敏感信息泄露
- 详细的错误日志记录到文件
- 用户友好的错误提示

### 7.6 CORS配置

- 开发环境允许所有来源（`allow_origins=["*"]`）
- 生产环境应限制具体的前端域名
- 配置允许的HTTP方法和头部

***

## 8. 部署方案

### 8.1 Docker部署（生产环境）

生产环境使用Docker Compose进行编排，包含两个容器：

| 容器 | 镜像                          | 端口   | 说明          |
| -- | --------------------------- | ---- | ----------- |
| 前端 | configvault-frontend:v2.0.0 | 80   | Nginx静态文件服务 |
| 后端 | configvault-backend:v2.0.0  | 8000 | FastAPI服务   |

**数据持久化**：

- 数据库文件：`./data/configvault.db`
- 日志文件：`./log/`
- 加密密钥：容器内自动生成，随数据库文件一同备份

***

## 9. 性能优化

### 9.1 数据库优化

- 使用索引优化查询性能（ip字段已建索引）
- 定期清理旧的备份记录
- 分页查询避免一次性加载大量数据

### 9.2 网络优化

- 使用Netmiko的SSH连接处理网络设备
- 批量操作时使用后台线程异步处理，避免阻塞主进程
- 配置合理的超时时间

### 9.3 前端优化

- 组件懒加载
- 请求缓存
- 虚拟列表处理大量数据
- 图片和资源压缩

***

## 10. 日志与监控

### 10.1 日志记录

- 操作日志记录到数据库（operation\_history表）
- 系统日志记录到文件（backend/log/目录）
- 日志格式包含时间戳、级别、模块和消息
- 支持日志级别配置

### 10.2 监控指标

- API响应时间
- 备份成功率
- 系统资源使用情况
- 设备连接状态

***

## 11. 扩展设计

### 11.1 支持的设备厂商

- Cisco IOS
- Huawei
- H3C Comware
- Juniper Junos
- Ruijie OS
- Generic（通用类型）

### 11.2 未来扩展

- 支持更多设备厂商
- 添加配置审计功能
- 实现配置模板管理
- 添加邮件通知功能
- 支持多数据库类型（MySQL、PostgreSQL）
- 实现高可用部署架构
- 添加设备状态监控功能

