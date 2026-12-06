"""ノートブックの各コードセルの出力を、タグ付きで書き出す（解説を書く前に読むため）。

使い方:
    python3 .claude/skills/lecture-walkthrough/scripts/dump_outputs.py notes/lec05_walkthrough.ipynb [--from TAG] > 出力先.txt
    python3 .claude/skills/lecture-walkthrough/scripts/dump_outputs.py notes/lec05_walkthrough.ipynb --outline

--outline：セルの並び（種類・タグ・先頭行）だけを表示する。解説が説明するコードの前にあるかを確かめるときに使う
"""

import argparse
import json


def as_text(value) -> str:
    return "".join(value) if isinstance(value, list) else (value or "")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("notebook")
    parser.add_argument("--from", dest="start", help="このタグのセルから書き出す")
    parser.add_argument("--outline", action="store_true")
    args = parser.parse_args()

    nb = json.load(open(args.notebook, encoding="utf-8"))
    started = args.start is None
    for cell in nb["cells"]:
        tags = cell.get("metadata", {}).get("tags", [])
        name = next((t for t in tags if t != "api"), "")
        if args.outline:
            first = as_text(cell["source"]).strip().splitlines()[:1]
            api = " [api]" if "api" in tags else ""
            print(f"{cell['cell_type'][:4]:5} {name:28}{api:6} {first[0][:60] if first else ''}")
            continue
        if cell["cell_type"] != "code":
            continue
        if name == args.start:
            started = True
        if not started:
            continue
        print(f"\n######## {name}{' [api]' if 'api' in tags else ''}")
        for output in cell.get("outputs", []):
            text = output.get("text") or output.get("data", {}).get("text/plain") or ""
            if output.get("output_type") == "error":
                text = f"[エラー] {output.get('ename')}: {output.get('evalue')}"
            print(as_text(text))


if __name__ == "__main__":
    main()
