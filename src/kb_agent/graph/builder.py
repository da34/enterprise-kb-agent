from langgraph.graph import END, START, StateGraph

from kb_agent.graph.state import RAGState
from kb_agent.llm import get_chat_model, get_embeddings
from kb_agent.vectorstore import milvus


def retrieve(state: RAGState) -> dict:
    vector = get_embeddings().embed_query(state["question"])
    contexts = milvus.search(milvus.get_client(), vector, state["tenant_id"])
    return {"contexts": contexts}


def generate(state: RAGState) -> dict:
    context = "\n\n".join(c["text"] for c in state.get("contexts", []))
    prompt = (
        "仅依据下列资料回答问题；资料不足时明确说明不知道。\n\n"
        f"资料:\n{context}\n\n问题: {state['question']}"
    )
    return {"answer": get_chat_model().invoke(prompt).content}


def build_graph(checkpointer=None):
    g = StateGraph(RAGState)
    g.add_node("retrieve", retrieve)
    g.add_node("generate", generate)
    g.add_edge(START, "retrieve")
    g.add_edge("retrieve", "generate")
    g.add_edge("generate", END)
    return g.compile(checkpointer=checkpointer)
