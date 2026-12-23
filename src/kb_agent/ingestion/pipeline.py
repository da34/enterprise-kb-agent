from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from kb_agent.config import get_settings
from kb_agent.db.models import Document
from kb_agent.db.session import get_session
from kb_agent.llm import get_embeddings
from kb_agent.vectorstore.milvus import get_client, insert_chunks, resolve_scope

DATA_ROOT = Path("data/zh")

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=120,
    separators=[
        "\n## ",
        "\n### ",
        "\n\n",
        "\n",
        "。",
        "！",
        "？",
        "；",
        " ",
        "",
    ],
)


def split_text(text: str, chunk_size: int = 800, chunk_overlap: int = 120) -> list[str]:
    """
    将长文本按段落、换行优先切分为带重叠的切片列表
    chunk_size: 单片最大字符串
    chunk_overlap: 相邻重复字符数
    """

    text = text.strip()

    if not text:
        return []

    return [c.strip() for c in _splitter.split_text(text) if c.strip()]


embeddings = get_embeddings()


def emned_texts(
    texts: list[str],
    model: str = get_settings().embedding_model,
    dimensions: int = get_settings().embedding_dim,
    batch_size: int = 10,
) -> list[list[float]]:
    """
    批量调用 Emnedding 接口，接口与 texts 一一对应的 1024 维向量列表
    """
    if not texts:
        return []

    safe_texts = [t if t.strip() else " " for t in texts]
    return embeddings.embed_documents(safe_texts)


def embed_query(query: str) -> list[float]:
    """单挑问题向量化（检索用）"""
    return embeddings.embed_query(query)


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

    # 读取文档内容
    text = path.read_text(encoding="utf-8", errors="ignore").strip()
    if not text:
        raise ValueError(f"文件内容为空: {path}")

    # 获取分类
    source_path = path.resolve().relative_to(DATA_ROOT.resolve()).as_posix()
    scope = resolve_scope(source_path)
    # 向数据库插入记录（id 会由 Document 的 default=_uuid 自动生成）
    with get_session() as session:
        doc = Document(
            tenant_id=tenant_id,
            source_path=source_path,
            scope=scope,
            status="processing",
        )
        session.add(doc)
        session.commit()
        doc_id = doc.id

    # 切分 -> 向量化 -> 写入 milvus
    try:
        chunks = split_text(text)  # 返回 list[str]
        vectors = emned_texts(chunks)  # 返回 list[list[float]] (1024)

        records = [
            {
                "text": chunk,
                "source_path": source_path,
                "scope": scope,
                "vector": vec,
                "document_id": doc_id,
            }
            for chunk, vec in zip(chunks, vectors)
        ]

        insert_chunks(get_client(), records, tenant_id)

        # milvus 写入成功后，把 postgres 状态更新为 ready
        with get_session() as session:
            doc = session.get(Document, doc_id)
            if doc is not None:
                doc.status = "ready"
                session.commit()

    except Exception:
        # 写入 Milvus 失败时，标记 Postgres 记录为 failed，避免脏状态
        with get_session() as session:
            doc = session.get(Document, doc_id)
            if doc is not None:
                doc.status = "failed"
                session.commit()
        raise

    return doc_id
