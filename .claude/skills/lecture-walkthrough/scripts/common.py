"""スクリプト間で共通の定数。"""

# 解説セルの書きかけの印。骨組みを作るとき、解説セル（タグ note:ID）にこの文字列を入れておく
PLACEHOLDER = "（解説：実行後に書く）"

# API の失敗とみなす出力。トークン数などの数字に偶然含まれないよう、文として判定する
FAILURE_MARKERS = (
    "混み合っています", "レート制限に達しました", "status_code: 503", "status_code: 429",
    "APIエラー", "UNAVAILABLE", "RESOURCE_EXHAUSTED",
)
