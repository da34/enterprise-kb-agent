import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="kg-agent start...")
    # 这里后面按需要加子命令或参数，比如 --question、ingest 等
    parser.add_argument('-q', help="要提问的问题")
    args = parser.parse_args()
    print("kb-agent started:", args)
