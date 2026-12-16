# enterprise-kb-agent

企业知识库 RAG 助手：LangGraph（编排）+ Milvus（向量）+ Postgres（租户/用户/文档元数据）。

## 快速开始

```powershell
uv sync
copy .env.example .env      # 填入模型密钥
docker compose up -d        # Postgres + Milvus
uv run pytest
```

## 结构

```
src/kb_agent/
  config.py        环境变量配置
  llm.py           OpenAI 兼容的 LLM / Embedding 工厂
  db/              Postgres 模型（tenants/users/documents）与会话
  vectorstore/     Milvus collection、写入、带租户过滤的检索
  graph/           LangGraph 状态与流程（retrieve -> generate）
  ingestion/       文档摄取：解析 -> 切块 -> 向量化 -> 入库
```

## 约定

- 所有检索必须携带 `tenant_id` 过滤。
- 表结构稳定后用 Alembic 取代 `init_db()` 的 `create_all`。
