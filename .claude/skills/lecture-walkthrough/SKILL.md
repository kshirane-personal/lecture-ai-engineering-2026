---
name: lecture-walkthrough
description: AIE2026 講座の第N回の演習・宿題を実際に実行し、各ブロックの冒頭に解説を置いて、その下にコマンドと生の出力を並べた Jupyter ノートブック（notes/lecNN_walkthrough.ipynb）を作る。利用者が「第N回を解説して」「第N回の振り返り」「第N回をじっくり学びたい」「演習を追体験したい」「ノートブックで解説して」「宿題でやったことを順に見たい」と言ったら、ノートブックと言われていなくても必ずこのスキルを使う。この講座の回の内容を解説・復習するときの標準のやり方。walkthrough notebook, explain lecture N, review exercises and homework with real outputs.
---

# 回の振り返りノートブックを作る

利用者（Python の初学者寄り）が、その回の演習・宿題を**実際にやったとおりに追体験**できるノートブックを作る。
各ブロックは「やること → 解説 → コマンドと生の出力」の順に並べる。利用者は、解説を読んでから生の出力を確かめる読み方をしたい（第5回で、解説を後ろに置いた版を見て、冒頭に移すよう指示された）。

完成例：`notes/lec05_walkthrough.ipynb`。迷ったら、その並びと解説の粒度に合わせる。

## 前提（このリポジトリの決まり）

- `CLAUDE.md`・`WORKFLOW.md` に従う。講座の要件は `lectures/NN/problem.md` が正
- Gemini API は**無料枠**で使う。LLM の呼び出しは必要な回数に絞る。課金につながる操作はしない
- フォークは公開。ノートブックに API キー・ホームのパス・個人情報を入れない
- 追跡中のファイル（`app/`・`lectures/` など）は書き換えない。設定を変えて比べるときは、実行中の値だけを変える
- `uv.lock`・`pyproject.toml` は変えない。ノートブックの実行には `uv run --with …` を使う（一時的な環境なので lock は変わらない）

## 手順

### 1. 材料を集める

| 読むもの | 何のため |
|---|---|
| `lectures/NN/problem.md` | 演習の STEP とコマンド、宿題の内容。ノートブックの骨格になる |
| `lectures/NN/answer.md` | 提出した結果（数値・選んだレベル）。今回の出力と比べる |
| 宿題の変更：`git log --oneline main -- lectures/NN app` と `gh pr list --repo kshirane-personal/lecture-ai-engineering-2026 --state merged` | 宿題で何を変えたか（変更前後の差分）。元に戻した変更は answer.md に書いてある |
| 関係するコード（`app/` の該当関数） | 「中身を覗く」セルで何を呼べば、画面に出ない部分を見せられるか |
| 講義スライドの本文：`data/rag_data/lectures.json` の `lecNN-main`・`lecNN-exercise`（無い回は `data/lectures/NN.md`） | 解説の「講義とのつながり」。引用するページは本文を確かめてから書く |
| `WORKFLOW.md` の「講座の想定と違う進め方」 | 手元の Mac で実行しない回・課題がある（下の「回ごとの注意」） |

### 2. 設計して、API の回数を見積もる

- 演習の STEP ごとに1ブロック、宿題は「変更の説明 → 事前確認 → 変更前後の比較 → 根拠の確認 → まとめ」で組む
- 各ブロックに、演習のコマンドをそのまま実行するセルと、画面に出ない部分を見せる「中身を覗く」セルを置く（trace は途中で切れる、プロンプト全体は見えない、など。何を覗くと理解が進むかを考える）
- LLM の呼び出し回数（エージェントの応答回数の合計）と所要時間を見積もり、利用者に1行で伝えてから進める。目安として LLM 応答が30回を超えそうなら、削り方を相談する

### 3. 骨組みを書く

- スクラッチパッドに nbformat で組み立てるスクリプトを書いて生成する（型は `references/notebook-patterns.md`）。保存先は `notes/lecNN_walkthrough.ipynb`
- コードセルにはタグを付ける：名前（`step1_cli` など）、外部 API を呼ぶセルには `api`、何も表示しないセルには `no-output`
- 解説セルは、説明するコードの**前**に、タグ `note:ID` と中身「（解説：実行後に書く）」で置いておく。解説は実行結果を見てから書くので、この時点では空にする（先に書くと、実際の出力と食い違う）

### 4. 実行する（バックグラウンドで）

```bash
uv run --with nbclient --with ipykernel --with nbformat \
    python .claude/skills/lecture-walkthrough/scripts/run_notebook.py notes/lecNN_walkthrough.ipynb
```

- `run_in_background` で実行し、終わりの通知を待つ。進み具合はログの `ok`／`retry`／`error` で分かる
- `api` セルは、混雑（503）やレート制限で失敗したら2分待ってやり直す。それ以外のセルでエラーが出たら、その場で止まる（コードの誤りなので、直して再開する）
- 再開は `--resume` を付ける。正常な出力がある `api` セルは実行し直さないので、API の回数を無駄にしない
- 1セルごとに保存されるので、止めたいときは止めてよい（プロセスに `kill -INT` を送る）

### 5. 出力を読む

```bash
python3 .claude/skills/lecture-walkthrough/scripts/dump_outputs.py notes/lecNN_walkthrough.ipynb > スクラッチパッド/outputs.txt
```

読みながら、answer.md の結果と違うところを拾う。LLM の出力は毎回変わるので、違いが出るのは普通のこと。むしろ違いは学びになる（第5回では、宿題の質問2の成否が提出時と逆になり、「モデルが検索を分けるかどうかで結果が変わる」ことが分かった）。

### 6. 解説を書いて差し込む

スクラッチパッドに解説ファイル（`<!-- note: ID -->` で区切る）を書き、差し込む。

```bash
uv run --with nbformat python .claude/skills/lecture-walkthrough/scripts/fill_notes.py notes/lecNN_walkthrough.ipynb スクラッチパッド/notes.md
```

書き方は下の「解説の書き方」。同じ ID を書き直して流し直せば、その解説だけ差し替わる。

### 7. 確かめる

```bash
uv run --with nbformat python .claude/skills/lecture-walkthrough/scripts/check_notebook.py notes/lecNN_walkthrough.ipynb
python3 .claude/skills/lecture-walkthrough/scripts/dump_outputs.py notes/lecNN_walkthrough.ipynb --outline
```

- 未記入の解説、エラー、API の失敗、公開してはいけないものが残っていないか
- `--outline` で、解説がそれぞれ説明するコードの前にあるか
- 解説の中の「上の」「下の」が、実際の並びと合っているか

### 8. 渡す

- 置き場所と開き方を伝える（Cursor で開けば、読むだけなら準備はいらない）
- セルを実行し直したい場合：カーネルに `.venv（Python 3.12.4）` を選ぶ。`.venv` に ipykernel がなければ `uv pip install ipykernel` で入れる（lock は変わらないが、`uv sync --frozen` で消える）
- 今回の実行で answer.md と違った点を、要点だけ伝える
- **コミットは利用者の了承を得てから**。了承されたら `main` に直接コミットして push する（`lecNN` の PR には混ぜない）

## ノートブックの並び

```
# 第N回 振り返り：…（読み方、実行日、answer.md と数字が違いうること）
準備のセル
---
## STEP 1：…（やること・見るところ。problem.md・スライドとの違いがあれば一言）
  解説（結果・読み取り・講義とのつながり）
  コマンドのセルと生の出力
  ### 中身を覗く：…
    解説
    覗くセルと出力
## STEP 2 … （同じ並び）
## STEP N：結果を比べる（比較表と読み取り。要約なので最後に置く）
---
# 宿題（レベル）：…
  変えたもの（diff）・仮説・比べる質問
  ### 事前確認 → 解説 → セル
  ### 比較ごとの見出し → 解説 → 変更前のセル → 変更後のセル
  ### 根拠の確認 → 解説 → セル
  ## 宿題のまとめ（表、answer.md との違い、わかったこと）
---
## 実行した環境（混雑でやり直したセルなどの記録）＋ 環境のセル
```

## 解説の書き方

- 各解説は **結果**（実際の数値・出力の要点）→ **読み取り**（それが何を意味するか）→ **講義とのつながり**（スライドのページ番号）の順。実際の数値で書き、「大きい」「速い」だけで済ませない
- 講義スライドのページは、`lectures.json` の本文を確かめてから引く。こじつけになるなら書かない
- 仮説は「**未確認**」と明記し、確かめ方（何を1つだけ変えて、何回呼ぶか）を添える
- answer.md と違う結果は隠さず、「提出時は…、今回は…」と並べる
- 文体は平易な日本語。専門用語には言い換えを添える。コードの部品（構文・引数など）の細かい説明は、聞かれたときに足す（差分を承認してもらうときの説明形式は CLAUDE.md の別の決まりで、ここでは使わない）
- 解説の後ろに生の出力が来るので、「下の出力の p.21」のように、読む順に合った指し方をする

## つまずきやすい点（第5回で実際に起きたこと）

- **確認のつもりのコマンドに、実行のコマンドを混ぜない。** 状態を見るだけのコマンドと、ノートブックの実行は別々に打つ（第5回で、確認のつもりが全体の再実行を始めてしまった）
- Gemini は時間帯によって 503（混雑）が続く。`api` セルの自動やり直しに任せ、手で何度も打ち直さない
- `!` の行の `$名前` は Python の変数が展開される。`os.environ.pop("VIRTUAL_ENV")` をしないと、`!uv run` が警告を出したり別の環境を見たりする
- ノートブックの中では `await agent.run(...)` を使う（`run_sync` は使わない）
- 設定の値は、それを読み込んだモジュールの変数を書き換える（`retrieval.RAG_TOP_K`）
- pydantic-ai の版は `pydantic_ai.__version__` で取る（パッケージ名が `pydantic-ai-slim` なので、メタデータからは引けない）
- 何も表示しないセル（関数を定義するだけなど）は、`print("…を定義した")` を足すか、`no-output` タグを付ける

## 回ごとの注意

- **第2回**：学習は Google Colab（GPU）で行う回なので、手元では実行しない。コマンドやノートブックの手順は Markdown で示し、`lectures/02/` に保存した結果のファイル（`result.json`・`eval_*.json` など）を読み込んで表示する
- **第3回 発展(b)**：Pi は手元の Mac で動かさない（WORKFLOW.md）。その部分は説明だけにする
- **演習で設定ファイルを書き換える回**（例：第6回の `app/mcp_servers.json`）：追跡中のファイルは書き換えず、スクラッチパッドに一時的な設定ファイルを作って、そのパスを渡す。渡す方法がなければ、書き換えたあと必ず元に戻し、最後に `git status` がきれいなことを確かめる
- 外部のサービスに接続する STEP（第6回の外部 MCP サーバーなど）は、送る内容が公開されて困らないものか確かめてから実行する
