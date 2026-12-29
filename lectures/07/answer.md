# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- 実施環境：講座の想定は Codespaces だが、手元の Mac（Terraform 1.15.6、AWS CLI 2.34.32）で実施した。コマンドは Claude Code が実行し、plan の確認と apply の承認、ログインと質問は自分で行った
- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E3PHWW0U1ZSAQP`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/2 401`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-29T13:37:00.625000+00:00 2026/12/29/[$LATEST]9a8bbd3bfee5404ba608199b5b78846e Using model: us.amazon.nova-lite-v1:0
2026-12-29T13:37:01.529000+00:00 2026/12/29/[$LATEST]9a8bbd3bfee5404ba608199b5b78846e Bedrock response: {"output": {"message": {"content": [{"text": "Terraform は、クラウドサービスやオンプレミスのインフラを一元的に管理・運用するためのツールです。インフラの構成をコードとして記述し、自動化されたデプロイメントや管理を可能にします。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 11, "outputTokens": 53, "totalTokens": 64, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-29T13:37:01.532000+00:00 2026/12/29/[$LATEST]9a8bbd3bfee5404ba608199b5b78846e REPORT RequestId: 5a76b025-39ba-4573-a688-8106d0d3b734	Duration: 2665.47 ms	Billed Duration: 3000 ms	Memory Size: 128 MB	Max Memory Used: 91 MB	Init Duration: 334.11 ms
2026-12-29T13:37:11.481000+00:00 2026/12/29/[$LATEST]9a8bbd3bfee5404ba608199b5b78846e Using model: us.amazon.nova-lite-v1:0
2026-12-29T13:37:12.032000+00:00 2026/12/29/[$LATEST]9a8bbd3bfee5404ba608199b5b78846e Bedrock response: {"output": {"message": {"content": [{"text": "Terraform は、コンピュータのプログラミングのように、言葉や文字を使って、インターネット上のサーバーやコンピュータの設定を自動的に作ったり、管理したりするおもちゃみたいなものです。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 78, "outputTokens": 41, "totalTokens": 119, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-29T13:37:12.046000+00:00 2026/12/29/[$LATEST]9a8bbd3bfee5404ba608199b5b78846e REPORT RequestId: fc959bf0-c959-41f0-8e51-9e053ac5387c	Duration: 565.03 ms	Billed Duration: 566 ms	Memory Size: 128 MB	Max Memory Used: 91 MB
```

- 気づき・疑問：
  - plan は、作るときだけでなく、ずれを見つけるときにも役立つ。Lambda のタイムアウトを Terraform を通さずに 30 秒から 60 秒へ変えてみると、plan に `timeout` の差分だけが出て、apply で 30 秒に戻った
  - 一度使った plan のファイルをもう一度 apply すると、`Saved plan is stale` で止まった。確かめた内容と違うものが適用されないようになっている
  - ログインしていないと、API Gateway が 401 を返して Lambda は動かない。アプリのコードに届く前に止まるので、認証をコードに書かなくて済み、Lambda の料金もかからない
  - 同じような質問でも 1 回目は 2.67 秒、2 回目は 0.57 秒だった。しばらく使われていない Lambda は、最初の 1 回が遅くなる
  - 疑問：急ぎの対応で AWS を直接変えたとき、コードと実物のどちらに合わせるのがよいか。上の例では、そのまま apply すると急ぎの対応が元に戻ってしまう

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎
- やったこと：演習の STEP 5 までを終え、動作・公開範囲・構成を実際の環境で確かめて、月額費用を試算した。設定とコードは変えていない（記録の時点の `terraform plan` は `No changes.`）
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

  **動作**（画面から続けて送った質問 2 つ。Lambda のログから。時刻は日本時間）

  | | 1 回目 | 2 回目 |
  |---|---|---|
  | 時刻 | 2026-12-29 22:37:01 | 2026-12-29 22:37:12 |
  | 使ったモデル | `us.amazon.nova-lite-v1:0` | 同じ |
  | 入力トークン | 11 | 78 |
  | 出力トークン | 53 | 41 |
  | 実行時間（`Duration`） | 2.67 秒（ほかに起動の時間 0.33 秒） | 0.57 秒 |

  - 2 回目の入力が増えたのは、1 回目の質問と回答も一緒に送っているため
  - 共有の Bedrock への切り替え（`Switching to ...`）はログになく、自分のアカウントの Bedrock で動いた

  **公開範囲**

  | 対象 | 使える人 | 確かめた結果 |
  |---|---|---|
  | 画面の URL | URL を知っている人なら誰でも開ける（ログイン画面まで） | ログインなしで 200 |
  | S3 の画面ファイルの直接の URL | 誰も開けない（CloudFront 経由だけ） | 403 |
  | チャットの API | ログインした利用者だけ | ログインなしも、でたらめなトークンも 401。ログインなしの 401 では Lambda のログも出ない |
  | サインアップ | 自分ではできない。`allowed_emails` に書いたアドレスだけが登録される | Cognito の `AllowAdminCreateUserOnly` が `true`、登録は 1 人（設定の値で確認。実際のサインアップは試していない） |

  - ログインしないと、画面を見ることはできるが、質問はできない

  **構成**（`terraform state list` の結果を、役割ごとに整理）

  | 役割 | リソース |
  |---|---|
  | 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website` |
  | 画面ファイルの保存 | `aws_s3_bucket.website`（公開の禁止とポリシーは `aws_s3_bucket_public_access_block`・`aws_s3_bucket_policy`、ファイルは `aws_s3_object`） |
  | 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]`。トークンの確認は `aws_api_gateway_authorizer.cognito` |
  | API の入口 | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_method.chat_post`、`aws_api_gateway_integration.chat_post`、`aws_api_gateway_stage.prod` など |
  | アプリの処理 | `aws_lambda_function.chat`、実行ロール `aws_iam_role.chat_lambda`、API Gateway からの呼び出しの許可 `aws_lambda_permission.api_gateway` |
  | 回答の生成 | Bedrock 側に作ったリソースはない。呼び出す権限 `aws_iam_role_policy.chat_lambda_bedrock` と、Lambda の環境変数 `MODEL_ID` で使う |
  | ログ | `aws_cloudwatch_log_group.chat_lambda`（保持 7 日） |

  **月額試算（推論）**

  - 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 20,000 回。モデルは Nova Lite（us-east-1、オンデマンド）
  - 単価：入力 100 万トークンあたり 0.06 ドル、出力 0.24 ドル（AWS の価格表 AmazonBedrock・us-east-1、2026-12-28 公開版。料金ページの本文からは単価を読み取れなかったため、AWS が公開している価格表のファイルを使った）

  | 場合 | 入力 / 出力（1 回の平均） | 推論の月額 |
  |---|---|---|
  | A：測った 2 回の平均のまま | 44.5 / 47 | 約 0.28 ドル |
  | **B：1 日の 10 回を 1 つの会話で続ける** | 312.5 / 47 | **約 0.60 ドル** |
  | C：上限の長さ（512）の回答が続き、履歴も上限の 20 件 | 5,274 / 512 | 約 8.79 ドル |

  - B の計算：20,000 ×（312.5 × 0.06 ＋ 47 × 0.24）÷ 1,000,000 = 0.375 ＋ 0.226 = 0.60 ドル
  - B の入力は、1 往復ごとに 67 トークン増える（11 → 78）と仮定した 10 回の平均。実測は 2 回だけなので、3 回目以降は推定

  **月額試算（推論以外、無料利用枠を引く前）**

  | サービス | 前提 | 月額 |
  |---|---|---|
  | Cognito（Essentials） | 月に 100 人が利用 × 0.015 ドル | 1.50 ドル |
  | CloudFront | 画面を 2,000 回表示 × 1.1 MB（圧縮なし、日本からの単価 0.114 ドル / GB） | 0.26 ドル |
  | API Gateway | 質問 20,000 回と、事前の確認（OPTIONS）20,000 回 × 100 万回あたり 3.5 ドル | 0.14 ドル |
  | Lambda | 128 MB × 1 回 1.78 秒（課金時間の 2 回の平均） | 0.08 ドル |
  | CloudWatch Logs | 1 回 約 1.7 KB（2 回の平均）× 0.5 ドル / GB | 0.02 ドル |
  | S3 | 1.1 MB の保存と読み出し | 0.01 ドル未満 |
  | 合計 | | 約 2.00 ドル |

  - B と合わせて月 約 2.6 ドル。この規模では、推論より Cognito の料金のほうが大きい（無料利用枠を引く前）
  - 無料利用枠（2026-12-29 に各料金ページで確認）：Cognito は Lite・Essentials で月 10,000 人まで（12 か月を過ぎても続く）、Lambda は月 100 万回と 400,000 GB 秒まで。API Gateway は新しい利用者だけで最長 12 か月、2025-07-15 以降の新しい利用者はクレジット制。配布されたアカウントにどれが適用されるかは未確認
- AI ツールを使った箇所と、自分で確かめた範囲：
  - Claude Code（Claude Opus 5.6）：コマンドの実行、価格表の取得、試算の計算
  - 自分：配布されたアカウントとの一致の確認、ログと設定の確認、plan の要約を読んで apply を承認、ブラウザでのログインと質問 2 つ
- 気づき・疑問：
  - 月額でいちばん高いのは、AI の推論（約 0.60 ドル）ではなく、ログインの機能（Cognito、1.50 ドル）だった。ただし Cognito は月 10,000 人までの無料利用枠があるので、枠が適用されれば順番は変わる
  - 会話を続けるほど、1 回あたりの入力が増える。履歴を 20 件までに切るコード（`MAX_HISTORY_MESSAGES`）は、料金の上限を決める役割もある
  - 「公開されている」と言っても、画面・API・利用者の登録で範囲が違う。画面は誰でも開けるが、料金がかかる質問はログインした人しかできない
  - 疑問：利用者ごとの質問の回数の上限は、コードにも Terraform にも見当たらなかった。ログインした人が大量に質問したときの料金は、どこで止めるのがよいか
  - 疑問：Lambda が Bedrock を呼ぶ権限の対象が `"*"`（すべてのモデル）になっている。使うモデルだけに絞れるのか

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：
- plan の差分（最後の行と、変わるリソース）：
- 変更の前後の結果（同じ質問での違い）：
- 戻し方と、戻した結果：

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-30。S3・CloudFront・Lambda・API Gateway・Cognito・CloudWatch Logs に残っていないことを AWS CLI で確認）
- `terraform destroy` の最後の行：`Apply complete! Resources: 0 added, 0 changed, 36 destroyed.`（確かめた削除の計画だけを実行するため、`terraform plan -destroy -out=destroy.tfplan` で保存し、`terraform apply destroy.tfplan` で削除した。所要 3 分 17 秒）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
