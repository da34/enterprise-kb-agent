from pathlib import Path


def ingest_text_file(path: Path, tenant_id: str) -> str:
    """将一个 UTF-8 文本文件摄取进知识库，使其内容之后可被该租户检索到。

    输入：
        path: 待摄取的文本文件路径。
        tenant_id: 文档所属租户 ID。
    输出：
        新建文档在 Postgres `documents` 表中的 ID（字符串）。

    约束：
        - 文档元数据写入 Postgres，正文内容及其向量写入 Milvus，两边通过 document_id 关联。
        - 写入 Milvus 的每条记录都必须带上 tenant_id 与 document_id。
        - 向量维度必须与配置中的 embedding_dim 一致。
        - 目前只需支持纯文本；PDF/Word 等格式留待后续扩展，不在本函数范围内。
        - 需要考虑两个存储之间写入不一致（部分失败）时的处理策略。
    """
    raise NotImplementedError
