# ノートブックで使うコードの型

骨組みを書くときにそのまま使う。完成例は `notes/lec05_walkthrough.ipynb`。

## 目次

1. 準備のセル
2. 演習のコマンドをそのまま実行するセル
3. コマンドの出力を、次のセルで使う
4. 中身を覗くセル
5. 同じ処理を Python から実行する（設定を変えて比べるとき）
6. ループの全メッセージを表示する
7. 実行した環境のセル
8. 骨組みを作るスクリプトの型

---

## 1. 準備のセル（タグ `setup`）

```python
# 準備：リポジトリの直下を作業場所にして、app パッケージを読み込めるようにする
import json, os, sys, time
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == "notes" else Path.cwd()
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
os.environ["PYDANTIC_AI_NO_BANNER"] = "1"   # 実行のたびに出る大きなロゴを消す
os.environ.pop("VIRTUAL_ENV", None)         # !uv run がリポジトリの .venv を使うようにする

# 演習の手順どおりの変数（以降のセルで "$AIE_QUESTION" として使う）
AIE_QUESTION = "…problem.md の質問をそのまま…"

def pause(seconds=20):
    """Gemini の無料枠は1分あたりの回数に上限がある。LLM を呼ぶ前に少し待つ。"""
    time.sleep(seconds)

print("APIキー:", "設定済み" if os.getenv("GEMINI_API_KEY") else "未設定（API を使うセルは失敗します）")
```

- `ROOT` の絶対パスは表示しない（フォークは公開。ホームのユーザー名が出る）
- API キーは「設定済みかどうか」だけを表示する

## 2. 演習のコマンドをそのまま実行するセル（タグ `stepN_cli` と `api`）

```python
pause()
!uv run python -m app.agent --trace "$AIE_QUESTION"
```

- `!` の行の `$名前` は、IPython が **Python の変数**の値に置き換える（シェルの環境変数ではない）。problem.md の `"$AIE_QUESTION"` をそのまま書ける
- コマンドは problem.md・講義スライドと同じ形にする。スライドの `¥` は改行の `\`
- LLM を呼ぶセルの先頭には `pause()`。埋め込みだけのセルは `pause(5)` か省略

## 3. コマンドの出力を、次のセルで使う

モデルが選んだ検索語などを「中身を覗く」セルで使いたいときは、出力を変数に受け取ってから表示する。

```python
pause()
graph_out = !uv run python -m app.agent --graph --trace "$AIE_QUESTION"
print(graph_out.n)   # 出力を変数に受け取ってから表示する（下のセルで使うため）
```

```python
import re
query = re.search(r"search_graph\(\{'query': '(.+?)'\}\)", graph_out.n).group(1)
```

検索語を手で書き写すと、実行のたびに変わる語と食い違う（第5回で実際に起きた）。

## 4. 中身を覗くセル

trace や画面表示で見えない部分（ツールが返した全文、プロンプト全体、距離、目次の中身など）を、関数を直接呼んで表示する。API を使わずに済むものを優先し、使う場合は `api` タグを付ける。

```python
from app import tools
raw = tools.search_materials(query)          # モデルが受け取ったのと同じ JSON
data = json.loads(raw)
print(f"モデルに返る文字列の長さ: {len(raw):,}文字 / {len(data['results'])}件")
print(raw[:600])
```

長い出力は、件数・文字数などの要約と、先頭の一部だけを出す。

## 5. 同じ処理を Python から実行する（設定を変えて比べるとき）

追跡しているファイル（`app/config.py` など）は書き換えない。実行中の値だけを変える。

```python
from time import perf_counter
from app import agent as agent_app, retrieval

async def run(question, top_k):
    """RAG_TOP_K を一時的に top_k にして、通常モードで1回答えさせる。"""
    pause()
    retrieval.RAG_TOP_K = top_k          # search() はこのモジュールの変数を読む
    try:
        print(f"[model] {agent_app.MODEL}  [RAG_TOP_K] {top_k}")
        started = perf_counter()
        result = await agent_app.agent.run(question, model=agent_app.build_model())
        elapsed = perf_counter() - started
    finally:
        retrieval.RAG_TOP_K = 5          # 元の設定に戻す
    print(result.output)
    agent_app.print_trace(result, elapsed)   # CLI の --trace と同じ表示
    return result

print("run() を定義した")
```

```python
r1 = await run(AIE_QUESTION, 2)
```

- ノートブックの中では `run_sync` ではなく `await agent.run(...)` を使う（ノートブックはすでにイベントループの中で動いている）
- 指示文やツールを差し替えるときは `with agent_app.agent.override(instructions=..., tools=[...]):` を使う
- `from app.config import X` で読み込まれた値は、**読み込んだ側のモジュール**の変数を書き換える（例：`retrieval.RAG_TOP_K`）。`config.RAG_TOP_K` を変えても効かない
- 実行中の値の変更では済まない変更（ファイルの中身そのものを使う設定など）は、スクラッチパッドに一時ファイルを作り、そのパスを渡す。どうしても追跡中のファイルを変えるなら、最後に元に戻して `git status` がきれいなことを確かめる

## 6. ループの全メッセージを表示する

第3回の「モデル＋ループ＋ツール」の1往復を、そのまま見せる。

```python
print("=== 指示文（モデルへの system 指示）===")
print(r1.all_messages()[0].instructions)
for i, message in enumerate(r1.all_messages(), 1):
    print(f"\n=== メッセージ {i}: {type(message).__name__} ===")
    for part in message.parts:
        body = getattr(part, "content", None) or getattr(part, "args", "")
        print(f"--- {type(part).__name__}")
        print(str(body)[:500])
```

## 7. 実行した環境のセル（タグ `env_cell`）

```python
import platform, datetime
import pydantic_ai
from app import agent as agent_app
print("実行日:", datetime.date.today())
print("Python:", platform.python_version())
print("pydantic-ai:", pydantic_ai.__version__)   # パッケージ名は pydantic-ai-slim なので、メタデータからは引かない
print("回答モデル:", agent_app.MODEL)
```

## 8. 骨組みを作るスクリプトの型

スクラッチパッドに置いて `uv run --with nbformat python build.py notes/lecNN_walkthrough.ipynb` で実行する。

```python
import sys
import nbformat as nbf

PLACEHOLDER = "（解説：実行後に書く）"
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))

def note(note_id):
    """解説セル。実行後に fill_notes.py で中身を入れる。説明するコードの前に置く。"""
    c = nbf.v4.new_markdown_cell(PLACEHOLDER)
    c.metadata["tags"] = [f"note:{note_id}"]
    cells.append(c)

def code(text, tag, api=False, no_output=False):
    c = nbf.v4.new_code_cell(text.strip())
    c.metadata["tags"] = [tag] + (["api"] if api else []) + (["no-output"] if no_output else [])
    cells.append(c)

md("# 第N回 振り返り：…")
code(SETUP, "setup")
md("---\n## STEP 1：…（やること・見るところ）")
note("step1")                                  # ← 解説はコードの前
code('pause()\n!uv run python -m app.… "$AIE_QUESTION"', "step1_cli", api=True)
md("### 中身を覗く：…")
note("step1_inside")
code("…", "step1_inside")
# …
nb = nbf.v4.new_notebook()
nb.cells = cells
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
```
