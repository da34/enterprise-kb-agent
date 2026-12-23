from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import END, START, CompiledStateGraph, StateGraph

from kb_agent.graph.state import RAGState
from kb_agent.ingestion.pipeline import embed_query
from kb_agent.llm import get_chat_model
from kb_agent.vectorstore.milvus import get_client, search


def retrieve(state: RAGState) -> dict:
    """检索节点：为当前问题找出相关的知识库片段。

    输入：state 中的 question 与 tenant_id。
    输出：对状态的增量更新，写入 contexts（片段列表，每项含 text、document_id、score）。

    约束：
        - 只能检索 state 中 tenant_id 所属租户的数据，不得跨租户。
        - 问题的向量化所用模型必须与摄取阶段一致。
        - 无相关结果时 contexts 为空列表，不应抛异常。
    """
    tenant_id = state.get("tenant_id", "")
    question = state.get("question", "")
    if not question or not tenant_id:
        return {"contexts": []}

    vector = embed_query(question)
    raw = search(get_client(), vector, tenant_id, [], 5)
    hits = raw[0] if raw else []

    contexts = [
        {
            "text": hit["entity"]["text"],
            "document_id": hit["entity"].get("document_id", ""),
            "score": hit["distance"],
        }
        for hit in hits
    ]
    return {"contexts": contexts}


def generate(state: RAGState) -> dict:
    """生成节点：基于检索到的片段回答问题。

    输入：state 中的 question 与 contexts。
    输出：对状态的增量更新，写入 answer（字符串）。

    约束：
        - 回答只能依据 contexts 中的资料；资料不足或 contexts 为空时，要明确表示无法回答，
          不得凭模型自身知识编造。
    """
    contexts = state.get("contexts") or []
    question = state.get("question", "")
    if not contexts:
        return {"answer": "抱歉，知识库没有找到相关信息，无法回答"}

    context_text = "\n\n".join(c["text"] for c in contexts)
    prompt = (
        "你是一个企业知识库助手。请严格根据下面的参考资料回答问题；"
        "如果参考资料里没有答案，请直接说明无法回答，不要编造。\n\n"
        f"参考资料：\n{context_text}\n\n"
        f"问题：{question}"
    )
    resp = get_chat_model().invoke(prompt)
    return {"answer": resp.content}


def build_graph(checkpointer: BaseCheckpointSaver | None = None) -> CompiledStateGraph:
    """组装并编译 RAG 流程图。

    输入：
        checkpointer: 可选的状态持久化组件；为 None 时不持久化。
    输出：编译后的可执行图。

    约束：
        - 流程顺序为先 retrieve 后 generate，状态类型使用 RAGState。
        - 调用方传入 tenant_id 与 question 即可运行，返回的最终状态含 answer。
        - 节点引用需保证测试中可通过替换模块级函数来 mock。
    """
    graph = StateGraph(RAGState)
    graph.add_node("retrieve", retrieve)
    graph.add_node("generate", generate)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)
    return graph.compile(checkpointer=checkpointer)
