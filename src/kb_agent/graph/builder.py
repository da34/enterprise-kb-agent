from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph

from kb_agent.graph.state import RAGState


def retrieve(state: RAGState) -> dict:
    """检索节点：为当前问题找出相关的知识库片段。

    输入：state 中的 question 与 tenant_id。
    输出：对状态的增量更新，写入 contexts（片段列表，每项含 text、document_id、score）。

    约束：
        - 只能检索 state 中 tenant_id 所属租户的数据，不得跨租户。
        - 问题的向量化所用模型必须与摄取阶段一致。
        - 无相关结果时 contexts 为空列表，不应抛异常。
    """
    raise NotImplementedError


def generate(state: RAGState) -> dict:
    """生成节点：基于检索到的片段回答问题。

    输入：state 中的 question 与 contexts。
    输出：对状态的增量更新，写入 answer（字符串）。

    约束：
        - 回答只能依据 contexts 中的资料；资料不足或 contexts 为空时，要明确表示无法回答，
          不得凭模型自身知识编造。
    """
    raise NotImplementedError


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
    raise NotImplementedError
