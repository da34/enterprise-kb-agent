from types import SimpleNamespace

import pytest

from kb_agent.graph import builder


@pytest.mark.skip(reason="graph/builder.py 核心实现待手写，完成后移除 skip 并按实际实现调整 mock")
def test_graph_wires_retrieve_then_generate(monkeypatch):
    monkeypatch.setattr(
        builder, "retrieve", lambda s: {"contexts": [{"text": "公司年假 10 天"}]}
    )
    monkeypatch.setattr(builder, "get_chat_model", lambda: SimpleNamespace(
        invoke=lambda p: SimpleNamespace(content="10 天" if "年假" in p else "?")
    ))
    # 节点在 build_graph 内按名引用，需重新构建
    result = builder.build_graph().invoke({"tenant_id": "t1", "question": "年假几天？"})
    assert result["answer"] == "10 天"
