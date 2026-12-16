from typing import TypedDict


class RAGState(TypedDict, total=False):
    tenant_id: str
    question: str
    contexts: list[dict]
    answer: str
