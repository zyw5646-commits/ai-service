# ai-service

电商智能客服的 AI 后端。服务接收客服系统传入的会话消息，通过 LangChain 调用大模型，并在需要时以当前用户的身份查询电商业务服务。回复以 JSON 返回，可包含答复、补问、拒答或转人工请求。

## 主要功能

- 查询商品、订单、物流和售后记录。业务工具只读取数据。取消订单、修改地址和申请售后等操作由回复引导用户前往相应页面完成。
- 根据消息条数和字符预算选取历史消息，并按客服场景开放相应工具。
- 在 PostgreSQL 中记录 Agent 执行结果、耗时、Token 用量和业务工具调用。

## 本地启动

需要 Python 3.12 或更高版本、`uv`、PostgreSQL、可访问的电商业务服务，以及支持工具调用和结构化输出的模型。

### 1. 安装依赖

在项目根目录运行下面的命令，按 `uv.lock` 安装依赖。

```powershell
uv sync --locked
```

### 2. 配置环境变量

在项目根目录创建 `.env`，按实际环境替换以下示例值。

```dotenv
AI_DATABASE_URL=postgresql+psycopg://your_user:your_password@127.0.0.1:5432/ai_customer_service
API_HOST=127.0.0.1
API_PORT=8002

INTERNAL_SERVICE_TOKEN=your_shared_service_token
JWT_SECRET=replace_with_shared_jwt_signing_secret
JWT_ALGORITHM=HS256

ECOMMERCE_BASE_URL=http://127.0.0.1:8001/api/v1
ECOMMERCE_TIMEOUT_SECONDS=8

LLM_PROVIDER=chatgpt
LLM_MODEL=your_model_name
LLM_API_KEY=your_llm_api_key
LLM_BASE_URL=https://your-llm-provider.example/v1
LLM_TIMEOUT_SECONDS=30
```

- `INTERNAL_SERVICE_TOKEN` 要与调用方配置一致。`JWT_SECRET` 和 `JWT_ALGORITHM` 要与签发用户 JWT 的服务一致。
- `ECOMMERCE_BASE_URL` 填电商业务服务的 API 前缀。`LLM_PROVIDER` 可选 `chatgpt`、`deepseek`、`qwen` 或 `kimi`，模型名称和 Base URL 按对应服务商填写。
- `.env` 由 Git 忽略。真实密钥和令牌保存在本地配置或部署环境中。

### 3. 创建数据库表

先在 PostgreSQL 中创建 `AI_DATABASE_URL` 指向的数据库。首次启动前，在 PowerShell 运行以下代码创建缺失的表。

```powershell
@'
from atguigu.app.models.models import Base
from atguigu.common.event_loop import run_async
from atguigu.infrastructure.db import async_engine

async def create_tables():
    async with async_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    await async_engine.dispose()

run_async(create_tables())
'@ | uv run --locked python -
```

现有的 `atguigu/infrastructure/init_db.py` 会删除并重建项目表，仅用于重置可丢弃数据的开发库。

### 4. 启动服务

```powershell
uv run --locked python -m atguigu.main
```

按示例配置启动后，可在浏览器查看接口文档。 [本地 Swagger UI](http://127.0.0.1:8002/docs)

## 调用接口

`POST /internal/v1/agent/runs` 执行一轮客服对话。请求使用 `Content-Type: application/json`，并携带两个鉴权请求头。

| 请求头                     | 取值                                       |
| -------------------------- | ------------------------------------------ |
| `Authorization`            | `Bearer <用户 JWT>`，用户角色为 `user`     |
| `X-Internal-Service-Token` | 与 `INTERNAL_SERVICE_TOKEN` 一致的内部令牌 |

下面是一个询问订单的请求体。`messages` 至少包含一条消息，`history` 必填且可以是空数组。

```json
{
  "conversation_id": "demo-conversation-001",
  "messages": [
    {"type": "text", "content": {"text": "帮我查一下我的订单。"}}
  ],
  "history": []
}
```

传入历史消息时，每条使用 `role`、`type` 和 `content`。文本内容放在 `content.text`，用户消息的 `role` 填 `user`。

响应包含 `reply_type` 和 `text`。转人工请求可附带 `handoff_summary`，需要引导用户操作时可返回带有 `label`、`description` 和 `href` 的 `page_action`。

## 目录结构

```text
atguigu/
├── main.py          # Uvicorn 启动入口
├── app/             # FastAPI 路由、鉴权、请求模型和数据库模型
├── agent/           # Agent 构建、模型适配、技能规则与工具
├── common/          # 配置、事件循环和公共函数
├── infrastructure/  # PostgreSQL 会话、建表脚本和电商 API 客户端
└── test/            # 模型与 Agent 的手动示例
```
