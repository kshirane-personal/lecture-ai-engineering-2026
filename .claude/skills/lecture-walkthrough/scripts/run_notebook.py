"""振り返りノートブックを上から1セルずつ実行する。

使い方（リポジトリの直下で。uv.lock は変わらない）:
    uv run --with nbclient --with ipykernel --with nbformat \
        python .claude/skills/lecture-walkthrough/scripts/run_notebook.py notes/lec05_walkthrough.ipynb [--resume]

- タグ "api" の付いたセル（LLM・埋め込みを呼ぶ）だけ、混雑（503）やレート制限で失敗したら待ってやり直す
- "api" の付いていないセルでエラーが出たら、待たずにその場で止める（コードの誤りなので、待っても直らない）
- 1セル実行するたびにノートブックを保存する。途中で止めても、そこまでの出力は残る
- --resume：出力が正常に入っている "api" セルは実行し直さない（API の回数を節約する）。それ以外のセルは実行し直す
"""

import argparse
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

sys.path.insert(0, str(Path(__file__).parent))
from common import FAILURE_MARKERS  # noqa: E402


def text_of(cell) -> str:
    parts = []
    for output in cell.get("outputs", []):
        parts.append(output.get("text", "") or "")
        parts.append(str(output.get("data", {}).get("text/plain", "")))
        parts.append(output.get("evalue", "") or "")
        if output.get("output_type") == "error":
            parts.append("__ERROR__")
    return "\n".join(parts)


def failed(cell) -> bool:
    text = text_of(cell)
    return "__ERROR__" in text or any(marker in text for marker in FAILURE_MARKERS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("notebook")
    parser.add_argument("--resume", action="store_true", help="正常な出力がある api セルを実行し直さない")
    parser.add_argument("--retries", type=int, default=8, help="api セルの最大試行回数（既定 8）")
    parser.add_argument("--wait", type=int, default=120, help="やり直す前に待つ秒数（既定 120）")
    args = parser.parse_args()

    path = Path(args.notebook)
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=900, kernel_name="python3",
                            resources={"metadata": {"path": str(path.parent)}})

    def save():
        nbformat.write(nb, path)

    with client.setup_kernel():
        for index, cell in enumerate(nb.cells):
            if cell.cell_type != "code":
                continue
            tags = cell.metadata.get("tags") or []
            name = next((t for t in tags if t != "api"), f"cell{index}")
            is_api = "api" in tags

            if args.resume and is_api and cell.get("outputs") and not failed(cell):
                print(f"keep  {name}", flush=True)
                continue

            for attempt in range(1, (args.retries if is_api else 1) + 1):
                try:
                    client.execute_cell(cell, index)
                    bad = is_api and failed(cell)
                except CellExecutionError as error:
                    last = str(error).strip().splitlines()[-1][:200] if str(error).strip() else ""
                    print(f"error {name}: {last}", flush=True)
                    bad = True
                save()
                if not bad:
                    print(f"ok    {name}", flush=True)
                    break
                if not is_api:
                    print(f"中止: {name} は API を使わないセルなのにエラーになった。コードを直して --resume で再開する", flush=True)
                    return 1
                if attempt < args.retries:
                    print(f"retry {name}（{attempt}回目の失敗。{args.wait}秒待つ）", flush=True)
                    cell.outputs = []
                    time.sleep(args.wait)
            else:
                print(f"中止: {name} が {args.retries} 回続けて失敗した。時間をおいて --resume で再開する", flush=True)
                return 1
    print("完了：すべてのセルを実行した", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
