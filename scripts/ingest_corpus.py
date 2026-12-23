from pathlib import Path

from kb_agent.ingestion.pipeline import ingest_text_file
from kb_agent.vectorstore.milvus import collection_name, get_client

for path in sorted(Path("data/zh").rglob("*.mdx")):
    print("ingesting: ", path)
    ingest_text_file(path, "demo")


get_client().flush(collection_name)
print("done")
