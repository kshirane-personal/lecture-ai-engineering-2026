"""実行済みのノートブックの解説セル（タグ note:ID）に、解説ファイルの文章を入れる。セルは実行し直さない。

使い方:
    uv run --with nbformat python .claude/skills/lecture-walkthrough/scripts/fill_notes.py notes/lec05_walkthrough.ipynb 解説.md

解説ファイルの書き方（ID はノートブックの note:ID と同じにする）:
    <!-- note: step1 -->
    **結果**
    - ...
    <!-- note: step2 -->
    ...

同じ ID を書き直して流し直せば、その解説だけ差し替わる。ファイルにない ID の解説セルはそのまま残す。
"""

import re
import sys

from pathlib import Path

import nbformat

sys.path.insert(0, str(Path(__file__).parent))
from common import PLACEHOLDER  # noqa: E402


def parse(text: str) -> dict[str, str]:
    notes, current, lines = {}, None, []
    for line in text.splitlines():
        match = re.fullmatch(r"\s*<!--\s*note:\s*(\S+)\s*-->\s*", line)
        if match:
            if current:
                notes[current] = "\n".join(lines).strip()
            current, lines = match.group(1), []
        elif current:
            lines.append(line)
    if current:
        notes[current] = "\n".join(lines).strip()
    return notes


def main() -> int:
    nb_path, notes_path = sys.argv[1], sys.argv[2]
    nb = nbformat.read(nb_path, as_version=4)
    notes = parse(open(notes_path, encoding="utf-8").read())

    slots = {}
    for cell in nb.cells:
        for tag in cell.metadata.get("tags") or []:
            if tag.startswith("note:") and cell.cell_type == "markdown":
                slots[tag.removeprefix("note:")] = cell

    unknown = sorted(set(notes) - set(slots))
    if unknown:
        print("ノートブックに解説セルがない ID:", ", ".join(unknown))
        return 1
    for note_id, body in notes.items():
        slots[note_id].source = body
    nbformat.write(nb, nb_path)

    empty = sorted(i for i, c in slots.items() if PLACEHOLDER in c.source or not c.source.strip())
    print(f"{len(notes)} 件の解説を入れた")
    if empty:
        print("まだ書いていない解説セル:", ", ".join(empty))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
