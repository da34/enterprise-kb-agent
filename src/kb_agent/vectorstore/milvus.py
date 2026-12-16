from pymilvus import MilvusClient


def get_client() -> MilvusClient:
    """返回连接到配置项 milvus_uri 所指 Milvus 服务的客户端。

    输出：可用于后续各函数的 Milvus 客户端。
    """
    raise NotImplementedError


def ensure_collection(client: MilvusClient) -> None:
    """保证配置项 milvus_collection 指定的 collection 存在，可重复调用（幂等）。

    Collection 至少需要存放：主键、向量（维度等于配置 embedding_dim，相似度度量为余弦）、
    chunk 文本、tenant_id、document_id。
    约束：
        - 已存在时不得重建或清空已有数据。
        - 文本字段长度需能容纳摄取阶段产生的单个 chunk。
    """
    raise NotImplementedError


def insert_chunks(client: MilvusClient, rows: list[dict]) -> None:
    """批量写入文本块。

    输入：
        rows: 每个元素表示一个 chunk，包含 vector、text、tenant_id、document_id。
    约束：
        - 每条记录必须带非空的 tenant_id 和 document_id，缺失时应报错而不是静默写入。
        - 主键由 collection 自动生成，调用方不传。
    """
    raise NotImplementedError


def search(client: MilvusClient, vector: list[float], tenant_id: str, k: int = 5) -> list[dict]:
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
    raise NotImplementedError
