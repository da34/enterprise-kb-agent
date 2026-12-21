from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from kb_agent.config import get_settings


def get_chat_model() -> ChatOpenAI:
    s = get_settings()
    return ChatOpenAI(model=s.llm_model, base_url=s.llm_base_url, api_key=s.llm_api_key)


def get_embeddings() -> OpenAIEmbeddings:
    s = get_settings()
    return OpenAIEmbeddings(
        model=s.embedding_model,
        base_url=s.embedding_base_url,
        api_key=s.embedding_api_key,
        dimensions=s.embedding_dim,
        # 非 OpenAI 兼容服务通常不接受 token id 输入，需发送原始文本
        check_embedding_ctx_length=False,
    )
