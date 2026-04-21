# AI 知识库问答系统

## 项目简介
这是一个基于 FastAPI、DeepSeek、ChromaDB 和 Redis 构建的 AI 后端项目，支持：

普通对话
基于知识库的问答（RAG）
工具调用（天气 / 用户信息）
多轮上下文
Redis 会话管理与缓存

项目目标不是只做一个最小聊天接口，而是逐步演进成一个具备基础工程骨架的 AI 后端原型。

## 技术栈
### 后端
- Python
- FastAPI
- Pydantic
- pytest
- python-dotenv

### AI / 检索
- DeepSeek API
- ChromaDB
- LangGraph

###　状态与缓存
- Redis


## 核心功能
- 支持普通对话（general）
- 支持知识库问答（knowledge / RAG）
- 支持工具调用（tool）
- 支持天气查询与用户信息查询
- 支持多轮上下文 history
- 支持基于 session_id 的 Redis 会话管理
- 支持基于 Redis 的工具结果缓存
- 支持 txt 文档上传
- 支持知识库重建
- 支持统一响应结构
- 支持日志追踪与最小自动化测试


## 项目亮点
- 基于 LangGraph 实现 general / knowledge / tool 三类路径分流
- 使用 ChromaDB 构建本地知识库检索能力，实现最小 RAG 链路
- 使用 Redis 同时承担 会话管理 与 工具缓存 两类职责
- 将 Prompt、响应结构、配置、日志逐步做了工程化治理
- 建立自动化测试，覆盖核心成功路径与部分异常路径
- 采用 routes / services / tools / core / tests 分层结构，便于维护与扩展

## 项目结构
```text
FastAPIProject2/
├── main.py
├── config.py
├── .env
├── knowledge.txt
├── requirements.txt
├── README.md
├── core/
│   ├── constants.py
│   ├── prompts.py
│   └── response.py
├── exceptions/
│   └── custom_exceptions.py
├── routes/
│   ├── chat.py
│   └── kb.py
├── schemas/
│   └── chat.py
├── services/
│   ├── agent_service.py
│   ├── llm_service.py
│   ├── vector_store_service.py
│   ├── session_service.py
│   └── cache_service.py
├── tools/
│   ├── weather_tool.py
│   └── user_tool.py
└── tests/
    ├── test_agent_logic.py
    ├── test_chat_api.py
    └── test_kb_api.py
```


## 核心流程
```text
1. 聊天主流程
请求进入 /api/chat
根据 history 或 session_id 组装上下文
进入 agent_service 分类问题
按 general / knowledge / tool 三条路径处理
统一包装响应并返回

2. RAG 问答流程
上传 txt 文件
保存为本地知识库文件
对文本进行切分
使用 ChromaDB 构建向量库
用户提问时进行向量检索
将检索结果和问题一起交给 DeepSeek 生成答案

3. Tool Calling 流程
Agent 将问题分类为 tool
选择具体工具（天气 / 用户信息）
解析工具参数
先查 Redis 缓存
未命中再执行工具逻辑
返回工具结果并组织最终回答

4. 多轮会话流程
前端可直接传 history
或通过 session_id 从 Redis 读取历史消息
当前问题与历史消息一起组织成模型输入
回答完成后再写回 Redis
```

## 接口响应结构
成功响应
```text
{
  "code": 0,
  "message": "success",
  "data": {
    "answer": "......",
    "model": "deepseek-chat",
    "tool_result": "",
    "query_type": "knowledge"
  },
  "meta": {
    "history_length": 2,
    "retrieved_context": "......",
    "debug_version": "day17_config_v1"
  }
}
```
错误响应
```text
{
  "code": 400,
  "message": "目前只支持上传 .txt 文件",
  "data": null
}
```

## 启动方式
1. 安装依赖
pip install -r requirements.txt
2. 配置环境变量
创建 .env 文件，内容如下：
```text
DEEPSEEK_API_KEY=你的_deepseek_api_key
DEEPSEEK_MODEL=deepseek-chat

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

APP_DEBUG=true
```
3. 启动服务
python -m uvicorn main:app --host 127.0.0.1 --port 8010 --reload

4. 打开接口文档
http://127.0.0.1:8010/docs

## 主要接口以及示例
```text
1. 聊天接口
POST /api/chat

请求示例：

{
  "message": "MySQL是什么？",
  "history": []
}
2. 上传知识库文件
POST /api/kb/upload
3. 手动重建知识库
POST /api/kb/rebuild
```

## 本项目涉及的前后端与 AI 应用开发知识点
### 一、后端开发基础
- HTTP 请求与响应
- RESTful API 基础
- JSON 数据交互
- 路由设计
- 请求参数校验
- 统一响应结构设计
- 全局异常处理
- 日志记录与排障
- 配置管理
- 自动化测试基础

### 二、Python / FastAPI 相关
- FastAPI 路由与接口开发
- Pydantic 数据模型
- 模块拆分与基础分层
- 环境变量读取
- pytest + TestClient 接口测试

### 三、数据库 / Redis 相关
- Redis 基本使用
- Redis 会话管理
- Redis 缓存
- TTL 过期时间
- key 命名规则设计

### 四、AI 应用开发相关
- 大模型 API 调用
- Prompt 基础
- Prompt 模板
- 多轮上下文组织
- RAG 基本链路
- 文本切分
- 向量检索
- Agent 分流思路
- Tool Calling 基础
- AI 后端工程化治理

### 五、工程化能力
- routes / services / tools / core / tests 分层思路
- 功能重构后的回归验证
- 接口契约治理
- 配置治理
- 日志治理与可观测性


## 项目收获
- 理解并实现了 RAG 的基本链路：文本切分、向量化、检索、生成
- 理并实现了 LangGraph 的最小 Agent 工作流
- 理解了多轮上下文、Redis session、Redis cache 在 AI 后端中的作用
- 逐步掌握了 Prompt、响应结构、配置、日志、测试等工程化能力
- 对 AI 后端项目从“能跑”到“可维护”的演进过程有了更完整认识