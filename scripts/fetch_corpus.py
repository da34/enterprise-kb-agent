"""拉取企业知识库语料：langgenius/dify-docs 的 zh/ 中文文档（CC-BY-4.0）。

用法：
    python scripts/fetch_corpus.py              # clone 后拷到 data/zh/
    python scripts/fetch_corpus.py --source 本地dify-docs目录   # 离线/已 clone 时用

只拷 .mdx（散文内容），保留目录结构——相对路径是 chunk 的 metadata，
引用溯源和按目录的权限分级都靠它。api-reference/openapi_service.json
之类的非文档文件不进语料。增量更新 = 重跑本脚本后 diff data/zh/。
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/langgenius/dify-docs.git"
ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "data" / "zh"


def copy_corpus(src_zh: Path) -> int:
    if not src_zh.is_dir():
        sys.exit(f"找不到语料目录: {src_zh}")
    if DEST.exists():
        shutil.rmtree(DEST)
    count = 0
    for f in sorted(src_zh.rglob("*.mdx")):
        target = DEST / f.relative_to(src_zh)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, target)
        count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", help="本地已 clone 的 dify-docs 目录（跳过 clone）")
    args = parser.parse_args()

    if args.source:
        count = copy_corpus(Path(args.source) / "zh")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                ["git", "clone", "--depth", "1", REPO_URL, tmp + "/dify-docs"],
                check=True,
            )
            count = copy_corpus(Path(tmp) / "dify-docs" / "zh")

    print(f"语料就位: {count} 个 .mdx -> {DEST.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
