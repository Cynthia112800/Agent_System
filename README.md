# EduAgent — 基于大模型的个性化学习多智能体系统

一个面向大学生的 AI 智能学习助手，支持个性化答疑、学习画像分析、学习资源管理与学习路径规划。

---

## 目录

- [系统功能](#系统功能)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始（Docker 一键部署）](#快速开始docker-一键部署)
- [开发环境搭建](#开发环境搭建)
- [环境变量说明](#环境变量说明)
- [API 接口概览](#api-接口概览)
- [常见问题](#常见问题)

---

## 系统功能

| 模块 | 功能 |
|------|------|
| 智能对话 | SSE 流式打字机对话，多轮上下文记忆，个性化答疑 |
| 用户画像 | 六维画像（知识基础、认知风格、薄弱点、兴趣、学习节奏、情绪状态），VARK 学习风格分析 |
| 学习资源 | 5 门课程（Python、计算机网络、编译原理、人工神经网络、Linux），文件浏览/下载/预览 |
| 学习路径 | 按目标保存/查询/删除学习路径，时间线展示 |
| Agent 工作流 | 画像分析 → RAG 检索 → 资源生成 → 质量审核 → 路径规划 |
| 系统配置 | 动态切换 LLM 模型（讯飞星火 / DeepSeek / OpenAI 等） |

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
| ORM | SQLAlchemy + Alembic |
| 鉴权 | JWT（PyJWT） |
| 容器化 | Docker + Docker Compose + Nginx |

---

## 项目结构

```
EduAgent/
├── backend/                    # 后端 FastAPI 应用
│   ├── api/                    # 路由层
│   │   ├── user.py             # 用户注册/登录
│   │   ├── common.py           # JWT 鉴权
│   │   ├── conversation_router.py  # 对话管理
│   │   ├── portrait_router.py  # 用户画像
│   │   ├── learning_path_router.py # 学习路径
│   │   ├── resources_router.py # 学习资源
│   │   ├── settings_router.py  # 系统配置
│   │   └── v1/
│   │       └── chat_stream_router.py  # SSE 流式对话
│   ├── services/               # 业务逻辑层
│   │   ├── stream_service.py   # 对话流式服务
│   │   ├── llm_agent.py        # LLM 异步流式调用
│   │   ├── llm_client.py       # LLM 统一封装（多模型兼容）
│   │   └── llm_utils.py        # 画像提取工具
│   ├── database/               # 数据访问层
│   │   ├── models.py           # 数据模型
│   │   ├── connect.py          # 数据库连接
│   │   ├── crud.py             # 用户 CRUD
│   │   ├── crud_profile.py     # 画像 CRUD
│   │   ├── crud_conversation.py # 对话 CRUD
│   │   └── crud_learning_path.py # 学习路径 CRUD
│   ├── rag/                    # RAG 检索增强
│   │   ├── document_loader.py  # 文档加载（PDF/Word/MD/TXT）
│   │   ├── embeddings.py       # 向量化嵌入（OpenAI/text2vec/MD5 三级）
│   │   └── vector_store.py     # FAISS 向量存储
│   ├── prompt/                 # Prompt 模板管理
│   │   ├── manager.py          # 模板管理器
│   │   └── prompt_templates.json # 32 个 Prompt 模板
│   ├── workflow.py             # LangGraph 工作流定义
│   ├── agents.py               # Agent 节点实现
│   ├── main.py                 # 应用入口
│   └── requirements.txt        # Python 依赖
├── frontend/                   # 前端 Vue 3 应用
│   └── src/
│       ├── api/api.js          # Axios 封装 + 所有 API 调用
│       ├── router/index.js     # 路由配置 + 路由守卫
│       ├── stores/             # Pinia 状态管理
│       ├── views/              # 8 个页面
│       │   ├── LoginView.vue   # 登录
│       │   ├── RegisterView.vue # 注册
│       │   ├── AIChatView.vue  # AI 对话（核心）
│       │   ├── ProfileView.vue # 个人中心
│       │   ├── UserProfileView.vue # 偏好画像
│       │   ├── LearningPathView.vue # 学习路径
│       │   ├── ResourcesView.vue # 学习资源
│       │   └── SettingsView.vue # AI 服务配置
│       └── components/Layout.vue # 全局布局
├── data/                       # 数据文件
│   ├── 知识库数据/              # 5 门课程文件（PDF/Word/PPT/MD/TXT）
│   ├── Prompt模板/              # Prompt 模板
│   ├── 学生画像数据/            # 学生画像示例
│   └── 学习记录/                # 学习记录示例
├── docker/                     # Docker 部署配置
│   ├── docker-compose.yml
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── nginx.conf
├── .env.example                # 环境变量模板
└── README.md
```

---

## 快速开始（Docker 一键部署）

### 准备工作：安装 Docker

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
# 复制环境变量模板
cp .env.example .env
```

打开 `.env` 文件，修改以下配置：

```env
# 讯飞星火（默认）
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

# JWT 密钥（必改！至少 32 位随机字符串）
JWT_SECRET_KEY="aB3xK9mQ7wR2tY5nL8pV1cF4hJ6dS0gU"
```

---

### 第 2 步：启动服务

```bash
# 进入 docker 目录
cd docker

# 启动所有服务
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
| http://localhost | 前端页面 |
| http://localhost:8000/docs | 后端 API 文档（Swagger） |

**演示账号：**

| 用户名 | 密码 |
|--------|------|
| `admin` | `123456` |

> 首次启动时系统自动创建 `admin` 账号，可以在注册页面创建新账号。

---

## 开发环境搭建

### 后端

**要求：** Python 3.11+

```bash
cd backend
pip install -r requirements.txt
python main.py
```

后端运行在 `http://localhost:8000`。

### 前端

**要求：** Node.js 22.18+ 或 24.12+

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:5173`。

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
| `BACKEND_PORT` | 后端端口 | `8000` |
| `FRONTEND_PORT` | 前端端口（Docker） | `80` |

### 支持的 LLM 模型

系统通过统一的 LLMClient 封装层支持所有 OpenAI 兼容接口，可动态切换：

| 模型 | API Key | Base URL | Model |
|------|---------|----------|-------|
| 讯飞星火 Spark X2 | `Key:Secret` | `https://spark-api-open.xf-yun.com/x2/chat/completions` | `spark-x` |
| DeepSeek | `sk-xxx` | `https://api.deepseek.com/v1` | `deepseek-chat` |
| OpenAI | `sk-xxx` | `https://api.openai.com/v1` | `gpt-4o` |
| 硅基流动 | `sk-xxx` | `https://api.siliconflow.cn/v1` | `Qwen/Qwen2.5-7B-Instruct` |

> 讯飞星火自动使用 HMAC-SHA256 签名认证，其他模型使用标准 Bearer Token 认证。

---

## API 接口概览

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 用户 | POST | `/user/register` | 用户注册 |
| 用户 | POST | `/user/login` | 用户登录 |
| 用户 | GET | `/user/info` | 用户信息 |
| 对话 | POST | `/api/v1/chat/stream` | SSE 流式对话 |
| 对话 | GET | `/conversation/sessions` | 会话列表 |
| 对话 | GET | `/conversation/session/{id}` | 会话详情 |
| 对话 | DELETE | `/conversation/session/{id}` | 删除会话 |
| 画像 | GET | `/portrait/me` | 查询画像 |
| 画像 | POST | `/portrait/update` | 更新画像 |
| 画像 | POST | `/portrait/analyze-style` | 学习风格分析 |
| 资源 | GET | `/resources/courses` | 课程列表 |
| 资源 | GET | `/resources/courses/{name}/files` | 文件浏览 |
| 资源 | GET | `/resources/download` | 文件下载 |
| 资源 | GET | `/resources/preview` | 文本预览 |
| 路径 | GET | `/learning-path/list` | 路径列表 |
| 路径 | GET | `/learning-path/{goal}` | 路径详情 |
| 路径 | POST | `/learning-path/save` | 保存路径 |
| 路径 | DELETE | `/learning-path/{goal}` | 删除路径 |
| 设置 | GET | `/user/settings` | 查询配置 |
| 设置 | PUT | `/user/settings` | 更新配置 |
| Agent | POST | `/agent/chat/stream` | 多智能体工作流 |

> 除登录和注册外，所有接口需携带 `Authorization: Bearer <token>` 请求头。

---

## 常用命令

```bash
# 启动服务
cd docker && docker compose up -d

# 查看日志
docker compose logs backend

# 停止服务（数据保留）
docker compose down

# 完全重置（删除所有数据）
docker compose down -v

# 前端开发
cd frontend && npm run dev

# 前端格式化
cd frontend && npm run format
```

---

## 常见问题

### Q：Docker 启动后 http://localhost 打不开？

**A：** 首次启动需 2-3 分钟初始化，等一会儿再刷新。若仍不行：

```bash
cd docker
docker compose ps          # 查看容器状态
docker compose logs backend  # 查看后端日志
```

### Q：登录提示"账号密码错误"？

**A：** 确认使用演示账号 `admin` / `123456`。若数据库被重置，重新启动会自动创建。

### Q：AI 聊天没有回复？

**A：** 检查 `.env` 中 `LLM_API_KEY` 是否正确填写。讯飞星火需要填写 `Key:Secret` 格式（英文冒号分隔）。

### Q：端口被占用？

**A：** 修改 `.env` 中的端口号：

```env
BACKEND_PORT=8080
FRONTEND_PORT=8081
```

然后重新启动。

### Q：Docker 后端容器不断重启？

**A：** 检查 `JWT_SECRET_KEY` 是否已修改为非默认值，且不能以 `change-` 开头。

---

## License

MIT