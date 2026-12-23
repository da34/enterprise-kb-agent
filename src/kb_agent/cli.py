import argparse

from kb_agent.graph.builder import build_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="kg-agent start...")
    # 这里后面按需要加子命令或参数，比如 --question、ingest 等
    parser.add_argument('-q', "--question", help="要提问的问题")
    parser.add_argument('-t', "--tenant-id", default="demo", help="租户 ID")
    args = parser.parse_args()

    result = build_graph().invoke({ "tenant_id": args.tenant_id, "question": args.question })
    print(f"命中片段数：{len(result.get('contexts', []))}")
    print(f"\n回答: \n {result.get('answer')}")
