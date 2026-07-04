# EduAgent — 基于大模型的个性化学习多智能体系统

一个面向大学生的 AI 智能学习助手，支持个性化答疑、学习画像分析、学习资源管理与学习路径规划。

---

## 目录

- [系统功能](#系统功能)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始（本地开发环境）](#快速开始本地开发环境)
- [Docker 部署](#docker-部署)
- [环境变量说明](#环境变量说明)
- [API 接口概览](#api-接口概览)
- [常用命令](#常用命令)
- [常见问题](#常见问题)

---

## 系统功能

| 模块 | 功能 |
|------|------|
| 智能对话 | SSE 流式打字机对话，多轮上下文记忆，话题相关性过滤，个性化答疑 |
| 用户画像 | 六维画像（知识基础、认知风格、薄弱点、兴趣、学习节奏、情绪状态），VARK 学习风格深度分析（认知风格、优势劣势、学习建议、推荐工具） |
| 学习资源 | 5 门课程（Python、计算机网络、编译原理、人工神经网络、Linux），文件浏览/下载/预览 |
| 学习路径 | 按目标保存/查询/删除学习路径，Agent 自动生成结构化学习计划 |
| Agent 工作流 | 画像分析 → RAG 检索 → 资源生成 → 质量审核（自动重试）→ 路径规划，LangGraph 五节点流水线 |
| 系统配置 | 动态切换 LLM 模型（讯飞星火 / DeepSeek / OpenAI 等），修改后立即生效无需重启 |

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI + Uvicorn |
| 前端框架 | Vue 3 + Vite 8 + Element Plus |
| 状态管理 | Pinia |
| AI 框架 | LangGraph（多智能体工作流） |
| 大模型 | 讯飞星火 Spark X2（默认），支持所有 OpenAI 兼容接口 |
| 向量数据库 | FAISS |
| 文档解析 | PyPDF2 + python-docx |
| 数据库 | SQLite（默认）/ MySQL 8.0 |
| ORM | SQLAlchemy |
| 鉴权 | JWT（PyJWT + bcrypt 密码哈希） |
| 容器化 | Docker + Docker Compose + Nginx |

---

## 项目结构

```
EduAgent/
├── backend/                         # 后端 FastAPI 应用
│   ├── api/                         # 路由层
│   │   ├── user.py                  # 用户注册/登录
│   │   ├── common.py                # JWT 鉴权
│   │   ├── conversation_router.py   # 对话管理
│   │   ├── portrait_router.py       # 用户画像 + 学习风格分析
│   │   ├── learning_path_router.py  # 学习路径 CRUD
│   │   ├── resources_router.py      # 学习资源（含路径遍历防护）
│   │   ├── settings_router.py       # LLM 配置动态切换
│   │   └── v1/
│   │       └── chat_stream_router.py # SSE 流式对话
│   ├── services/                    # 业务逻辑层
│   │   ├── stream_service.py        # 对话流式服务（上下文组装 + 画像抽取）
│   │   ├── llm_agent.py             # LLM 异步流式调用
│   │   ├── llm_client.py            # LLM 统一封装（多模型兼容 + 讯飞 HMAC-SHA256 签名）
│   │   ├── llm_utils.py             # 画像提取 + JSON 清洗工具
│   │   └── topic_filter.py          # 话题相关性过滤（16 个课程概念域）
│   ├── database/                    # 数据访问层
│   │   ├── models.py                # 5 个数据模型
│   │   ├── connect.py               # 数据库连接 + 默认账号初始化
│   │   ├── crud.py                  # 用户 CRUD（bcrypt 密码哈希）
│   │   ├── crud_profile.py          # 画像 CRUD（懒初始化 + 自动合并）
│   │   ├── crud_conversation.py     # 对话 CRUD
│   │   └── crud_learning_path.py    # 学习路径 CRUD（同目标覆盖）
│   ├── rag/                         # RAG 检索增强
│   │   ├── document_loader.py       # 文档加载（PDF/Word/MD/TXT）
│   │   ├── embeddings.py            # 向量化嵌入（OpenAI → text2vec → MD5 三级降级）
│   │   └── vector_store.py          # FAISS 向量存储 + 检索器
│   ├── schemas/                     # Pydantic 数据模型
│   │   ├── base.py                  # 基础 Schema
│   │   ├── chat_schema.py           # 对话 Schema
│   │   ├── conversation_schema.py   # 会话 Schema
│   │   └── portrait_schema.py       # 画像 Schema
│   ├── prompt/                      # Prompt 模板管理
│   │   ├── manager.py               # 模板管理器
│   │   └── prompt_templates.json    # 32 个 Prompt 模板
│   ├── utils/                       # 工具模块
│   │   ├── exception.py             # 全局异常处理
│   │   ├── logger.py                # 日志管理
│   │   └── response.py              # 统一响应格式
│   ├── workflow.py                  # LangGraph 五节点工作流定义
│   ├── agents.py                    # Agent 节点实现（profile/rag/generator/guardrail/planner）
│   ├── models_agent.py              # Agent 状态类型定义
│   ├── main.py                      # 应用入口 + Agent SSE 端点
│   └── requirements.txt             # Python 依赖
├── frontend/                        # 前端 Vue 3 应用
│   └── src/
│       ├── api/api.js               # Axios 封装 + 所有 API 调用 + SSE 流式解析
│       ├── router/index.js          # 路由配置 + JWT 路由守卫
│       ├── stores/                  # Pinia 状态管理
│       │   ├── index.js             # 用户状态（登录/登出/用户信息）
│       │   └── settings.js          # 系统设置状态
│       ├── views/                   # 9 个页面
│       │   ├── LoginView.vue        # 登录
│       │   ├── RegisterView.vue     # 注册
│       │   ├── AIChatView.vue       # AI 对话（核心）
│       │   ├── ProfileView.vue      # 个人中心
│       │   ├── UserProfileView.vue  # 偏好画像（学习风格分析报告）
│       │   ├── LearningPathView.vue # 学习路径
│       │   ├── ResourcesView.vue    # 学习资源
│       │   ├── SettingsView.vue     # AI 服务配置
│       │   └── AdminView.vue        # 管理后台
│       ├── assets/main.css          # 全局样式
│       ├── App.vue                  # 根组件（顶部导航栏 + 路由视图）
│       └── main.js                  # 应用入口
├── docker/                          # Docker 部署配置
│   ├── docker-compose.yml           # 服务编排（后端健康检查 + 启动顺序）
│   ├── backend.Dockerfile           # 后端镜像
│   ├── frontend.Dockerfile          # 前端镜像（Nginx）
│   └── nginx.conf                   # Nginx 反向代理配置
├── .env.example                     # 环境变量模板
└── README.md
```

---

## 快速开始（本地开发环境）

> 无需 Docker，直接在本地安装依赖运行。**适合日常开发和调试。**

### 前置要求

| 环境 | 版本要求 |
|------|----------|
| Python | 3.11+ |
| Node.js | 22.18+ 或 24.12+ |
| pip | 随 Python 安装 |
| npm | 随 Node.js 安装 |

---

### 第 1 步：配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env
```

打开 `.env` 文件，填写你的 LLM API Key：

```env
# 讯飞星火（Key 和 Secret 用英文冒号分隔）
LLM_API_KEY="你的API Key:API Secret"
LLM_BASE_URL="https://spark-api-open.xf-yun.com/x2/chat/completions"
LLM_MODEL="spark-x"

# 或使用 DeepSeek
# LLM_API_KEY="sk-你的密钥"
# LLM_BASE_URL="https://api.deepseek.com/v1"
# LLM_MODEL="deepseek-chat"

# 或使用 OpenAI
# LLM_API_KEY="sk-你的密钥"
# LLM_BASE_URL="https://api.openai.com/v1"
# LLM_MODEL="gpt-4o"

# JWT 密钥（至少 32 位随机字符串，生产环境务必修改）
JWT_SECRET_KEY="aB3xK9mQ7wR2tY5nL8pV1cF4hJ6dS0gU"
```

---

### 第 2 步：启动后端

```bash
cd backend

# 安装 Python 依赖（仅首次）
pip install -r requirements.txt

# 启动后端
python main.py
```

看到以下输出即启动成功：

```
Uvicorn running on http://0.0.0.0:8000
```

> 首次启动会自动创建 SQLite 数据库文件 `backend/edu_agent.db`，并写入默认账号 `admin`。

---

### 第 3 步：启动前端

**另开一个终端**，不要关闭后端：

```bash
cd frontend

# 安装 Node 依赖（仅首次）
npm install

# 启动前端开发服务器
npm run dev
```

---

### 第 4 步：打开浏览器

| 地址 | 说明 |
|------|------|
| http://localhost:5173 | 前端页面 |
| http://localhost:8000/docs | 后端 API 文档（Swagger UI） |

**演示账号：**

| 用户名 | 密码 |
|--------|------|
| `admin` | `123456` |

> 首次启动时系统自动创建 `admin` 账号，也可以在注册页面创建新账号。数据库文件位于 `backend/edu_agent.db`。

---

### 本地开发常用命令

```bash
# 后端
cd backend && python main.py          # 启动后端

# 前端
cd frontend && npm run dev            # 启动前端开发服务器
cd frontend && npm run build          # 构建生产版本
cd frontend && npm run format         # 代码格式化

# 查看数据库
sqlite3 backend/edu_agent.db "SELECT * FROM edu_user;"
```

> 前后端分离运行：后端在 `localhost:8000`，前端在 `localhost:5173`。前端通过 Vite 代理将 `/api` 请求转发到后端，无需额外配置。

---

## Docker 部署

> 适合服务器部署、演示环境或不想手动安装 Python/Node.js 的场景。Docker 自动处理所有环境依赖。

### 前置要求：安装 Docker

**Windows 用户：**

1. 下载 [Docker Desktop](https://www.docker.com/products/docker-desktop/)
2. 双击安装，一路点"下一步"
3. 安装完成后启动 Docker Desktop，等待右下角图标变绿
4. 打开 PowerShell 输入 `docker --version`，看到版本号即安装成功

**Linux 用户（Ubuntu/Debian）：**

```bash
sudo apt update
sudo apt install docker.io docker-compose-v2 -y
sudo usermod -aG docker $USER
# 重新登录终端使权限生效
```

---

### 第 1 步：配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填写 LLM API Key 和 JWT 密钥（同上一步）。Docker 部署时还可额外配置容器端口：

```env
# 可选：修改容器对外端口（默认 80 和 8000）
BACKEND_PORT=8000
FRONTEND_PORT=80
```

---

### 第 2 步：启动服务

```bash
cd docker
docker compose up -d
```

首次启动会自动下载镜像、安装依赖，大约等待 2-3 分钟。查看启动进度：

```bash
docker compose logs backend --tail=20
```

看到 `Uvicorn running on http://0.0.0.0:8000` 即启动完成。

---

### 第 3 步：打开浏览器

| 地址 | 说明 |
|------|------|
| http://localhost | 前端页面（Nginx 代理，无需填端口） |
| http://localhost:8000/docs | 后端 API 文档（Swagger UI） |

> 与本地开发不同，Docker 部署下前后端统一由 Nginx 代理，只需访问 `http://localhost` 即可。

---

### Docker 常用命令

```bash
cd docker

docker compose up -d              # 启动服务
docker compose ps                 # 查看容器状态
docker compose logs backend       # 查看后端日志
docker compose logs frontend      # 查看前端日志
docker compose down               # 停止服务（数据保留）
docker compose down -v            # 完全重置（删除数据库等所有数据）
docker compose restart backend    # 重启后端
```

---

## 环境变量说明

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `LLM_API_KEY` | LLM API 密钥（**必填**） | — |
| `LLM_BASE_URL` | LLM API 地址 | — |
| `LLM_MODEL` | 模型名称 | `gpt-4o` |
| `DATABASE_URL` | 数据库连接串 | `sqlite:///./edu_agent.db` |
| `JWT_SECRET_KEY` | JWT 签名密钥（**必改**） | — |
| `JWT_ALGORITHM` | JWT 算法 | `HS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Token 有效期（分钟） | `120` |
| `BACKEND_PORT` | 后端端口（Docker） | `8000` |
| `FRONTEND_PORT` | 前端端口（Docker） | `80` |

### 支持的 LLM 模型

系统通过统一的 LLMClient 封装层支持所有 OpenAI 兼容接口，可动态切换：

| 模型 | API Key 格式 | Base URL | Model |
|------|-------------|----------|-------|
| 讯飞星火 Spark X2 | `Key:Secret`（HMAC-SHA256 签名） | `https://spark-api-open.xf-yun.com/x2/chat/completions` | `spark-x` |
| DeepSeek | `sk-xxx` | `https://api.deepseek.com/v1` | `deepseek-chat` |
| OpenAI | `sk-xxx` | `https://api.openai.com/v1` | `gpt-4o` |
| 硅基流动 | `sk-xxx` | `https://api.siliconflow.cn/v1` | `Qwen/Qwen2.5-7B-Instruct` |

> 讯飞星火自动使用 HMAC-SHA256 签名认证，其他模型使用标准 Bearer Token 认证。也可以在系统设置页面（`/settings`）在线切换，修改后立即生效无需重启。

---

## API 接口概览

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 用户 | POST | `/user/register` | 用户注册（bcrypt 密码哈希） |
| 用户 | POST | `/user/login` | 用户登录（Form 表单，返回 JWT） |
| 用户 | GET | `/user/info` | 获取当前用户信息 |
| 对话 | POST | `/api/v1/chat/stream` | SSE 流式对话（含话题过滤 + 画像抽取） |
| 对话 | POST | `/conversation/add` | 新增对话消息 |
| 对话 | GET | `/conversation/sessions` | 会话列表（含预览信息） |
| 对话 | GET | `/conversation/session/{id}` | 会话详情 |
| 对话 | GET | `/conversation/session/list` | 会话 ID 列表 |
| 对话 | DELETE | `/conversation/session/{id}` | 删除会话 |
| 对话 | DELETE | `/conversation/all` | 清空全部对话 |
| 画像 | GET | `/portrait/me` | 查询画像（六维 + VARK + 风格分析） |
| 画像 | POST | `/portrait/update` | 更新画像（自动合并薄弱点） |
| 画像 | POST | `/portrait/analyze-style` | 学习风格深度分析（最近 50 条对话） |
| 资源 | GET | `/resources/courses` | 课程列表（5 门课程 + Bilibili 链接） |
| 资源 | GET | `/resources/courses/{name}/files` | 文件浏览（按教材/习题/课件分组） |
| 资源 | GET | `/resources/download` | 文件下载（路径遍历防护） |
| 资源 | GET | `/resources/preview` | 文本文件预览（txt/md/json/py） |
| 路径 | GET | `/learning-path/list` | 路径列表 |
| 路径 | GET | `/learning-path/{goal}` | 按目标查询路径 |
| 路径 | POST | `/learning-path/save` | 保存路径（同目标覆盖） |
| 路径 | DELETE | `/learning-path/{goal}` | 删除路径 |
| 设置 | GET | `/user/settings` | 查询 LLM 配置（API Key 脱敏） |
| 设置 | PUT | `/user/settings` | 更新 LLM 配置（立即生效） |
| Agent | POST | `/agent/chat/stream` | 多智能体工作流（五节点流水线） |

> 除登录和注册外，所有接口需携带 `Authorization: Bearer <token>` 请求头。统一响应格式：`{"code": 200, "msg": "操作成功", "data": {...}}`。

---

## 常用命令

```bash
# ===== 本地开发 =====
cd backend && pip install -r requirements.txt   # 安装后端依赖
cd backend && python main.py                    # 启动后端
cd frontend && npm install                      # 安装前端依赖
cd frontend && npm run dev                      # 启动前端开发服务器
cd frontend && npm run build                    # 构建生产版本
cd frontend && npm run format                   # 代码格式化

# ===== Docker 部署 =====
cd docker && docker compose up -d              # 启动所有服务
cd docker && docker compose ps                 # 查看容器状态
cd docker && docker compose logs backend       # 查看后端日志
cd docker && docker compose down               # 停止服务（数据保留）
cd docker && docker compose down -v            # 完全重置（删除所有数据）

# ===== 数据库 =====
sqlite3 backend/edu_agent.db "SELECT * FROM edu_user;"  # 查看注册用户
```

---

## 常见问题

### Q：本地开发时前端 `http://localhost:5173` 打不开？

**A：** 确认后端先启动（`cd backend && python main.py`），然后再启动前端。检查终端是否有报错，常见原因：
- 后端端口 `8000` 被占用 → 修改 `main.py` 中 `uvicorn.run` 的 `port` 参数
- 前端依赖未安装 → 执行 `cd frontend && npm install`

### Q：Docker 启动后 `http://localhost` 打不开？

**A：** 首次启动需 2-3 分钟初始化，等一会儿再刷新。若仍不行：

```bash
cd docker
docker compose ps              # 查看容器状态
docker compose logs backend    # 查看后端日志
```

### Q：登录提示"账号密码错误"？

**A：** 确认使用演示账号 `admin` / `123456`。若数据库被重置，重新启动后端会自动创建。本地开发时数据库文件在 `backend/edu_agent.db`，删除它再重启后端即可重置。

### Q：AI 聊天没有回复？

**A：** 检查 `.env` 中 `LLM_API_KEY` 是否正确填写。讯飞星火需要填写 `Key:Secret` 格式（英文冒号分隔），系统会自动生成 HMAC-SHA256 签名。

### Q：端口被占用？

**A：** 本地开发：修改 `backend/main.py` 中 `uvicorn.run` 的 `port` 参数，以及前端 `vite.config.js` 中的代理配置。Docker 部署：修改 `.env` 中的 `BACKEND_PORT` 和 `FRONTEND_PORT`。

### Q：如何切换大模型？

**A：** 两种方式：
1. 直接修改 `.env` 文件中的 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`，重启后端
2. 登录后进入"设置"页面（`/settings`），在线修改后立即生效，无需重启

### Q：数据库文件在哪里？

**A：** 本地开发：`backend/edu_agent.db`。Docker 部署：通过 volume 挂载，数据持久化在 Docker volume 中。切换到 MySQL 只需修改 `.env` 中的 `DATABASE_URL`。

### Q：如何查看注册的用户？

**A：**

```bash
sqlite3 backend/edu_agent.db "SELECT * FROM edu_user;"
```

密码为 bcrypt 哈希，不可逆。如需重置密码，需用 Python 生成新哈希后更新数据库。