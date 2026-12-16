from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from kb_agent.db.models import Document
from kb_agent.db.session import get_session
from kb_agent.llm import get_embeddings
from kb_agent.vectorstore import milvus


def ingest_text_file(path: Path, tenant_id: str) -> str:
    """最小摄取流程：读取 -> 切块 -> 向量化 -> 写 Postgres 元数据与 Milvus。
    PDF/Word 解析待扩展，在此之前新增 loader 即可。"""
    text = path.read_text(encoding="utf-8")
    chunks = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100).split_text(text)

    with get_session() as session:
        doc = Document(tenant_id=tenant_id, title=path.name, source=str(path))
        session.add(doc)
        session.commit()

    vectors = get_embeddings().embed_documents(chunks)
    client = milvus.get_client()
    milvus.ensure_collection(client)
    milvus.insert_chunks(
        client,
        [
            {"vector": v, "text": c, "tenant_id": tenant_id, "document_id": doc.id}
            for c, v in zip(chunks, vectors)
        ],
    )
    return doc.id
