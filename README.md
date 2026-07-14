# HelloAgents智能旅行助手

基于 FastAPI、HelloAgents、Vue 3 和高德地图能力构建的智能旅行规划应用。用户填写目的地、日期、交通方式、住宿偏好和兴趣标签后，系统会生成包含每日路线、景点、住宿、餐饮、地图标记、预算和地点图片的旅行计划。

## 功能特点

- AI 旅行规划：调用 OpenAI 兼容 LLM 生成结构化多日行程。
- 多 Agent 编排：按景点、天气、酒店和最终规划等职责拆分处理流程。
- 高德地图集成：使用高德 Web 服务 Key 获取天气、POI 和地点图片，使用高德 JS API 在前端展示地图。
- 地点图片展示：优先从高德 POI 搜索结果中取图片；如果配置了 Unsplash Key，可作为兜底图片源。
- 前端结果页：支持地图标记、每日路线、预算、天气、编辑行程、导出图片和导出 PDF。
- 长行程等待：前端会根据旅行天数调整生成请求的等待时间，避免长行程过早超时。

## 技术栈

### 后端

- FastAPI
- HelloAgents
- OpenAI Python SDK，兼容 OpenAI 风格 API
- 高德地图 Web 服务 API
- python-dotenv / pydantic-settings

### 前端

- Vue 3
- TypeScript
- Vite
- Ant Design Vue
- Axios
- 高德地图 JavaScript API
- html2canvas / jsPDF

## 项目结构

```text
trip-planner/
├── backend/
│   ├── app/
│   │   ├── agents/              # 多 Agent 行程规划
│   │   ├── api/                 # FastAPI 应用与路由
│   │   ├── models/              # Pydantic 数据模型
│   │   ├── services/            # LLM、高德、Unsplash 服务封装
│   │   └── config.py            # 环境变量配置
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── services/            # Axios API 客户端
│   │   ├── types/               # TypeScript 类型
│   │   └── views/               # 页面
│   ├── package.json
│   ├── vite.config.ts
│   └── .env.example
├── docs/
└── README.md
```

## 环境变量

### 后端 `backend/.env`

从示例文件复制：

```bash
cd /Users/yrk/Documents/trip-planner/backend
cp .env.example .env
```

需要配置：

```env
LLM_MODEL_ID=gpt-4.1-mini
LLM_API_KEY=your_llm_api_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_TIMEOUT=60

HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173
LOG_LEVEL=INFO

AMAP_API_KEY=your_amap_web_service_key

UNSPLASH_ACCESS_KEY=""
UNSPLASH_SECRET_KEY=""
```

说明：

- `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL_ID` 用于调用 OpenAI 兼容模型服务，例如 OpenAI、DeepSeek 或代理服务。
- `AMAP_API_KEY` 是高德开放平台的 Web 服务 Key，用于 POI、天气和地点图片查询。
- `UNSPLASH_ACCESS_KEY` 是可选项。当前项目已优先使用高德 POI 图片，没有 Unsplash 也能显示一部分地点图片。

### 前端 `frontend/.env`

从示例文件复制：

```bash
cd /Users/yrk/Documents/trip-planner/frontend
cp .env.example .env
```

需要配置：

```env
VITE_API_BASE_URL=
VITE_AMAP_WEB_JS_KEY=your_amap_web_js_key
```

说明：

- 开发环境建议让 `VITE_API_BASE_URL` 留空，由 Vite 代理把 `/api` 转发到后端。
- `VITE_AMAP_WEB_JS_KEY` 是高德 Web 端 JS API Key，用于结果页地图展示。
- `VITE_AMAP_WEB_KEY` 目前不是前端运行必需项。

## 安装与启动

建议开两个终端：一个跑后端，一个跑前端。

### 1. 安装后端依赖

```bash
cd /Users/yrk/Documents/trip-planner/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

如果已经创建过 `.venv`，以后只需要：

```bash
cd /Users/yrk/Documents/trip-planner/backend
source .venv/bin/activate
```

### 2. 启动后端

```bash
cd /Users/yrk/Documents/trip-planner/backend
source .venv/bin/activate
uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

不进入虚拟环境也可以直接运行：

```bash
cd /Users/yrk/Documents/trip-planner/backend
.venv/bin/uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

后端启动后可访问：

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

### 3. 安装前端依赖

```bash
cd /Users/yrk/Documents/trip-planner/frontend
npm install
```

### 4. 启动前端

```bash
cd /Users/yrk/Documents/trip-planner/frontend
npm run dev -- --host 127.0.0.1
```

打开：

```text
http://127.0.0.1:5173/
```

## 常用验证命令

检查后端：

```bash
curl -s http://127.0.0.1:8000/health
```

检查 Agent 健康状态：

```bash
curl -s http://127.0.0.1:8000/api/trip/health
```

检查高德地点图片接口：

```bash
curl -s 'http://127.0.0.1:8000/api/poi/photo?name=%E5%A4%96%E6%BB%A9&city=%E4%B8%8A%E6%B5%B7'
```

构建前端：

```bash
cd /Users/yrk/Documents/trip-planner/frontend
npm run build
```

## 主要 API

- `POST /api/trip/plan`：生成旅行计划。
- `GET /api/trip/health`：检查多 Agent 规划服务。
- `GET /api/poi/photo?name=外滩&city=上海`：获取地点图片。
- `GET /api/map/weather?city=北京`：查询天气。
- `GET /api/map/poi?keywords=故宫&city=北京`：搜索 POI。
- `POST /api/map/route`：规划路线。

## 当前实现说明

- 行程生成会先尝试通过 Agent 获取景点、天气和酒店上下文，再调用 LLM 生成结构化 JSON。
- 如果 LLM 规划阶段失败，后端会返回备用计划，保证前端仍有可展示内容。
- 部分高德 MCP 工具在当前运行环境中可能出现异步调用兼容问题，因此直接 POI 图片查询使用高德 Web 服务 HTTP API 兜底。
- 地点图片不是 100% 保证可用。高德 POI 没有图片、名称不精确或地点过于泛化时，前端会显示占位图。
- 长天数行程生成会更慢。前端会按旅行天数增加等待时间，但建议演示时先使用 1 到 5 天的行程。

## 常见问题

### 页面提示请求超时

长行程可能需要两分钟以上。当前前端会按天数增加超时时间；如果仍超时，可以先减少旅行天数或稍后重试。

### 地图加载失败

检查 `frontend/.env` 中的 `VITE_AMAP_WEB_JS_KEY`，以及高德控制台中该 Key 的服务平台、域名白名单和配额。

### 没有地点图片

先确认后端有 `AMAP_API_KEY`，再访问：

```bash
curl -s 'http://127.0.0.1:8000/api/poi/photo?name=%E5%A4%96%E6%BB%A9&city=%E4%B8%8A%E6%B5%B7'
```

如果返回 `photo_url:null`，说明高德没有为该 POI 返回图片。可以配置 Unsplash Key 作为额外兜底。

### LLM 配置无效

检查 `backend/.env` 中的 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL_ID`。如果使用代理服务，确认它支持 OpenAI Chat Completions 接口。

## 致谢

- HelloAgents
- FastAPI
- Vue / Vite
- 高德地图开放平台
- Unsplash

## 许可

CC BY-NC-SA 4.0
