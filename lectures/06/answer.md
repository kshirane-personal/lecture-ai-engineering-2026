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
  - STEP 4 では、日本語の検索語で探した1回目の結果が S3 の別の話題（メタデータの検索）で、モデルが英語の検索語で探し直した。そのあと指示文の「必ず search_glossary で確認する」に従って「S3」を用語集で引き、見つからなかった。指示文は用語集サーバー向けに書かれているので、ほかのサーバーのツールを足すと、不要な呼び出しが増えることがある
  - 疑問：STEP 4 の入力トークンは STEP 2 の約22倍だった。AWS の検索結果が長いことと、応答回数が増えたことのほかに、ツールの一覧（説明文）が毎回の応答で渡ることがどれくらい効いているのかを知りたい

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎 / 実装 / 発展
- やったこと：
- 結果：
- 気づき・疑問：
