# Slack Bot

社内 Slack から直接質問できる Bot

## 機能

- Slack メンションでの質問受付
- RAG による回答を Slack に返信
- 情報源のリンク表示
- リアクション（👍/👎）でフィードバック収集

## アーキテクチャ

```
Slack App
  ↓ Events API
API Gateway
  ↓
Lambda (この関数)
  ↓
Bedrock Knowledge Base
```

## セットアップ

### 1. Slack App の作成

1. [Slack API](https://api.slack.com/apps) で新しい App を作成
2. Bot Token Scopes を設定:
   - `app_mentions:read`
   - `chat:write`
   - `reactions:read`
3. Event Subscriptions を有効化:
   - `app_mention`
   - `reaction_added`

### 2. 環境変数の設定

`.env` に以下を追加:

```bash
SLACK_BOT_TOKEN=xoxb-...
SLACK_SIGNING_SECRET=...
```

### 3. Lambda デプロイ

```bash
cd slack-bot
zip -r function.zip lambda_function.py
aws lambda update-function-code --function-name slack-bot-rag --zip-file fileb://function.zip
```

## 実装予定

- `lambda_function.py`: メインハンドラー
- Slack イベントの処理
- Bedrock Knowledge Base クエリ
- フィードバックの記録
