import json

from pymilvus import DataType, MilvusClient

from kb_agent.config import get_settings

collection_name = "docs_knowledge_base"
expected_dim = 1024


def resolve_scope(source_path: str) -> str:
    # 统一路径分隔符，起到开头的斜杠
    path = source_path.replace("\\", "/").lstrip("/")
    top_dir = path.split("/", 1)[0]

    if top_dir == "self-host":
        return "运维"
    elif top_dir in {"api-reference", "develop-plugin", "cli"}:
        return "开发"
    elif top_dir in {"learn", "cloud"}:
        return "全员"
    return "全员"  # 兜底策略，可按需改为抛异常或 "未分类"


def get_client() -> MilvusClient:
    """返回连接到配置项 milvus_uri 所指 Milvus 服务的客户端。

    输出：可用于后续各函数的 Milvus 客户端。
    """
    config = get_settings()
    client = MilvusClient(uri=config.milvus_uri, token="root:Milvus")
    return client


def ensure_collection(client: MilvusClient) -> None:
    """保证配置项 milvus_collection 指定的 collection 存在，可重复调用（幂等）。

    Collection 至少需要存放：主键、向量（维度等于配置 embedding_dim，相似度度量为余弦）、
    chunk 文本、tenant_id、document_id。
    约束：
        - 已存在时不得重建或清空已有数据。
        - 文本字段长度需能容纳摄取阶段产生的单个 chunk。
    """
    schema = client.create_schema(
        auto_id=True,  # 自动生成主键 id
        enable_dynamic_field=True,
    )
    schema.add_field(field_name="id", is_primary=True, datatype=DataType.INT64)
    # 向量字段
    schema.add_field(field_name="vector", datatype=DataType.FLOAT_VECTOR, dim=expected_dim)

    # 标量字段
    schema.add_field(field_name="text", datatype=DataType.VARCHAR, max_length=8192)
    schema.add_field(field_name="source_path", datatype=DataType.VARCHAR, max_length=512)
    schema.add_field(field_name="scope", datatype=DataType.VARCHAR, max_length=32)
    schema.add_field(field_name="document_id", datatype=DataType.VARCHAR, max_length=64)

    # 多租户字段
    schema.add_field(
        field_name="tenant_id", datatype=DataType.VARCHAR, max_length=64, is_partition_key=True
    )
    # 配置向量索引
    index_params = client.prepare_index_params()
    index_params.add_index(field_name="vector", metric_type="COSINE")
    index_params.add_index(field_name="scope", index_type="INVERTED")
    index_params.add_index(field_name="tenant_id", index_type="INVERTED")

    # 创建集合
    # 存在就跳过
    if client.has_collection(collection_name):
        return

    client.create_collection(
        collection_name=collection_name, schema=schema, index_params=index_params
    )
    print(f"集合 {collection_name} 创建成功")


def truncate_utf8(text: str, max_bytes: int = 8192) -> str:
    """按 UTF-8 字节长度安全截断，避免 Milvus VARCHAR 超长报错"""
    encoded = text.encode("utf-8")
    if len(encoded) <= max_bytes:
        return text
    # errors="ignore" 防止把多字节中文字符从中间截断导致解码报错
    return encoded[:max_bytes].decode("utf-8", errors="ignore")


def insert_chunks(client: MilvusClient, rows: list[dict], tenant_id="1", batch_size=100):
    """批量写入文本块。

    输入：
        rows: 每个元素表示一个 chunk，包含 vector、text、tenant_id、document_id、scope、source_path。
    约束：
        - 每条记录必须带非空的 tenant_id 和 document_id、scope，缺失时应报错而不是静默写入。
        - 主键由 collection 自动生成，调用方不传。
    """
    if not rows:
        return 0

    records = []

    for i, chunk in enumerate(rows):
        vector = chunk["vector"]
        if len(vector) != expected_dim:
            raise ValueError(f"第 {i} 条切片向量维度错误：期望 {expected_dim}，实际 {len(vector)}")

        source_path = chunk["source_path"]
        records.append(
            {
                "vector": vector,
                "text": truncate_utf8(chunk["text"], max_bytes=8192),
                "source_path": truncate_utf8(source_path, max_bytes=512),
                "scope": chunk.get("scope") or resolve_scope(source_path),
                "document_id": chunk["document_id"],
                "tenant_id": tenant_id,
            }
        )

    total_inserted = 0
    for start in range(0, len(records), batch_size):
        batch = records[start : start + batch_size]
        res = client.insert(collection_name=collection_name, data=batch)
        total_inserted += res["insert_count"]

    return total_inserted


def search(
    client: MilvusClient, vector: list[float], tenant_id: str, scope: list[str], k: int = 5
) -> list[dict]:
    """在指定租户的数据范围内做向量相似度检索。

    输入：
        vector: 查询向量，维度需与 collection 一致。
        tenant_id: 当前租户 ID。
        k: 返回的最大条数。
    输出：
        按相关度从高到低排列的命中列表，每项为包含 text、document_id、score 的字典。

    约束：
        - 必须带 tenant_id 过滤，严禁跨租户检索；tenant_id 为空时必须拒绝执行。
        - tenant_id 来自外部输入，拼接进过滤条件时要防止过滤表达式被注入。
        - 无命中时返回空列表。
    """

    if not tenant_id:
        return []

    filter_expr = f"tenant_id == {json.dumps(tenant_id)}"
    if scope:
        filter_expr += f" and scope in {json.dumps(scope, ensure_ascii=False)}"
    result = client.search(
        collection_name=collection_name,
        data=[vector],
        limit=k,
        filter=filter_expr,
        output_fields=["text", "source_path", "scope", "tenant_id", "document_id"],
    )
    # print(result)
    return result
