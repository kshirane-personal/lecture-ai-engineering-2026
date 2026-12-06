"""振り返りノートブックを渡す前の確認。問題があれば終了コード 1。

使い方:
    uv run --with nbformat python .claude/skills/lecture-walkthrough/scripts/check_notebook.py notes/lec05_walkthrough.ipynb

確かめること:
- ノートブックの形式が正しいか
- 書き残した解説（プレースホルダー）がないか
- エラーや API の失敗（503 など）が出力に残っていないか
- 公開してはいけないもの（API キー、ホームディレクトリのパス・ユーザー名、git のメールアドレス）が入っていないか
  ※ 見つけても値そのものは表示しない
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import nbformat

sys.path.insert(0, str(Path(__file__).parent))
from common import FAILURE_MARKERS, PLACEHOLDER  # noqa: E402


def git_config(key: str) -> str:
    try:
        return subprocess.run(["git", "config", key], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def main() -> int:
    path = sys.argv[1]
    raw = Path(path).read_text(encoding="utf-8")
    nb = nbformat.reads(raw, as_version=4)
    problems = []

    try:
        nbformat.validate(nb)
    except nbformat.ValidationError as error:
        problems.append(f"形式が正しくない: {str(error)[:200]}")

    for cell in nb.cells:
        tags = cell.metadata.get("tags") or []
        name = next((t for t in tags if t != "api"), "(タグなし)")
        if cell.cell_type == "markdown" and PLACEHOLDER in cell.source:
            problems.append(f"解説が未記入: {name}")
        if cell.cell_type == "code":
            if not cell.get("outputs") and "no-output" not in tags:
                problems.append(f"出力がない（未実行？）: {name}")
            for output in cell.get("outputs", []):
                text = str(output.get("text", "")) + str(output.get("evalue", ""))
                if output.get("output_type") == "error":
                    problems.append(f"エラーが出力に残っている: {name}")
                elif "api" in tags and any(m in text for m in FAILURE_MARKERS):
                    problems.append(f"API の失敗が出力に残っている: {name}")

    secrets = {
        "API キーらしき文字列": re.search(r"AIza[0-9A-Za-z_\-]{20,}", raw),
        "環境変数 GEMINI_API_KEY の値": os.getenv("GEMINI_API_KEY") and os.getenv("GEMINI_API_KEY") in raw,
        "ホームディレクトリのパス": str(Path.home()) in raw,
        "ホームのユーザー名": Path.home().name in raw,
        "git のメールアドレス": git_config("user.email") and git_config("user.email") in raw,
    }
    problems += [f"公開してはいけないものが入っている: {label}" for label, found in secrets.items() if found]

    if problems:
        print("\n".join(problems))
        return 1
    print(f"問題なし（{len(nb.cells)} セル）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
