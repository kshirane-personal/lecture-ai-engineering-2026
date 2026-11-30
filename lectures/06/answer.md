# 第6回 解答

> 実施環境：講座の想定（Codespaces）の代わりに、手元の Mac で実施した（2026-11-30）。API キーは環境変数 `GEMINI_API_KEY` から読み込み、Gemini API の無料枠で実行した。回答モデルは既定の gemini-3.5-flash-lite。

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：`glossary_search_glossary({'query': '3レベル'})`
- STEP 3 の [tool call]：`fetch_fetch({'url': 'https://modelcontextprotocol.io/'})`
- STEP 4 の [tool call]：次の3行（AWS の検索を2回呼び、そのあと用語集も引いた）
  - `aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 バージョニング 概要'})`
  - `aws_aws___search_documentation({'search_phrase': 'Using versioning in S3 buckets overview', 'topics': ['general']})`
  - `glossary_search_glossary({'query': 'S3'})`
- 各 STEP の記録：

  | STEP | モデルに見えたツール | `[usage]`（入力／出力 tokens・モデル応答回数） |
  |---|---|---|
  | 2（用語集のみ） | 1 個 | 715 / 158・2 回 |
  | 3（＋fetch） | 2 個 | 2,230 / 111・2 回 |
  | 4（＋aws） | 7 個（aws が 5 個を公開） | 15,959 / 171・4 回 |

- 気づき・疑問：
  - STEP 1 で、第3回のエージェント（`app.agent`）には、第3回の宿題で足した `make_quiz` も並んでいた。関数を直接登録したツールも、MCP サーバーから受け取ったツールも、モデルには「名前・説明文・引数」の同じ形で渡っている
  - `fetch_fetch` の説明文は英語で、「もともとインターネットにアクセスできなかったが、このツールでできるようになった」とモデルに語りかける文だった。サーバーの作者が書いた文が、そのままモデルへの指示になる。外部のサーバーを足す前に、提供元とリスクだけでなく、説明文も読んでおくべきだと思った
  - STEP 3 の実行ログには、ページの前に `robots.txt` を取りに行く行が出ていた。補足の表にある「`robots.txt` で禁止されたページは取得しない」という既定の動作が、実際に動いていることを確認できた
  - STEP 4 では、日本語の検索語で探した1回目の結果の先頭が、S3 のメタデータを検索する手順（`querying-aws-s3`）で、バージョニングの説明ではなかった。モデルは英語の検索語で探し直し、2回目で「What is Amazon S3?」の「S3 Versioning」の節を得て答えた。そのあと指示文の「必ず search_glossary で確認する」に従って「S3」を用語集で引き、見つからなかった。指示文は用語集サーバー向けに書かれているので、ほかのサーバーのツールを足すと、不要な呼び出しが増えることがある
  - 疑問：STEP 4 の入力トークンは STEP 2 の約22倍だった。AWS の検索結果が長いことと、応答回数が増えたことのほかに、ツールの一覧（説明文）が毎回の応答で渡ることがどれくらい効いているのかを知りたい

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎
- やったこと：サーバー側の `app/mcp_server.py` の `TODO` の下に `server.tool()(tools.get_lecture_summary)` の1行を書き足し、第3回で作った `get_lecture_summary`（指定した回の要点を返す関数）を MCP のツールとして公開した。エージェント側（`app/mcp_servers.json`・`app/mcp_agent.py`）は変えていない。`git status` で、変更が `app/mcp_server.py` だけであることを確認した
- 結果：
  - `--list-tools`：モデルに見えるツールが 7 個 → 8 個になり、`glossary_get_lecture_summary` が増えた。説明文は関数の docstring（「指定した回（1始まりの整数）の講義の要点を返す。…」）、引数は型ヒントから作られた `{"lecture": {"title": "Lecture", "type": "integer"}}`
  - 「第2回では何を学びますか？」の `[tool call]`：`glossary_get_lecture_summary({'lecture': 2})`。返った要点（`# 第2回 ファインチューニングとLoRA` …）をもとに、事前学習とファインチューニングの違い・SFT・PEFT と LoRA・Colab での演習の4点で答えた。`[usage]` は 入力 5,942 / 出力 240 tokens・モデル応答 2 回
  - `uv run pytest -q`：23 passed
- 気づき・疑問：
  - エージェントは起動のたびにサーバーへツールの一覧を問い合わせるので、サーバー側に1行足すだけで、エージェント側の設定もコードも変えずに新しいツールが使えた。ツールを「使う側」と「提供する側」が分かれているのが MCP の利点だと分かった
  - 第3回は関数をエージェントに直接登録し、第6回は MCP サーバーが公開しているが、説明文（docstring）と引数（型ヒント）がそのままモデルに渡る点は同じだった
  - 指示文（`INSTRUCTIONS`）には、もともと「回の内容を聞かれたら get_lecture_summary を使う」と書かれていた。宿題の前はこのツールが公開されていなかったので、同じ質問をしたらモデルはどう振る舞ったのか（用語集で代用するのか、「ない」と答えるのか）を確かめていない
