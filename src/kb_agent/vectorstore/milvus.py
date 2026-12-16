from pymilvus import DataType, MilvusClient

from kb_agent.config import get_settings


def get_client() -> MilvusClient:
    return MilvusClient(uri=get_settings().milvus_uri)


def ensure_collection(client: MilvusClient) -> None:
    s = get_settings()
    if client.has_collection(s.milvus_collection):
        return
    schema = client.create_schema(auto_id=True)
    schema.add_field("id", DataType.INT64, is_primary=True)
    schema.add_field("vector", DataType.FLOAT_VECTOR, dim=s.embedding_dim)
    schema.add_field("text", DataType.VARCHAR, max_length=8192)
    schema.add_field("tenant_id", DataType.VARCHAR, max_length=36)
    schema.add_field("document_id", DataType.VARCHAR, max_length=36)
    index = client.prepare_index_params()
    index.add_index("vector", index_type="AUTOINDEX", metric_type="COSINE")
    client.create_collection(s.milvus_collection, schema=schema, index_params=index)


def insert_chunks(client: MilvusClient, rows: list[dict]) -> None:
    client.insert(get_settings().milvus_collection, rows)


def search(client: MilvusClient, vector: list[float], tenant_id: str, k: int = 5) -> list[dict]:
    """租户隔离：必须带 tenant_id 过滤，禁止跨租户检索。"""
    hits = client.search(
        get_settings().milvus_collection,
        data=[vector],
        limit=k,
        filter=f'tenant_id == "{tenant_id}"',
        output_fields=["text", "document_id"],
    )[0]
    return [{**h["entity"], "score": h["distance"]} for h in hits]
