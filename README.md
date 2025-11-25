# Bedrock Knowledge Base Demo

新入社員向けオンボーディング支援 RAG システムの検証用リポジトリ

## 概要

社内ドキュメントを活用した質問応答システムの PoC 実装です。
Amazon Bedrock Knowledge Base を使用し、就業規則や経費精算などの社内情報に自動で回答します。

## 主な機能

- 社内ドキュメントからの自動回答
- 情報源の表示（どのドキュメントの何ページか）
- フィードバック機能による継続的改善
- 案件別・部署別のドキュメント管理

## アーキテクチャ

### 技術スタック

- **LLM**: Amazon Bedrock (Claude)
- **埋め込み**: Amazon Bedrock Embeddings
- **ベクトル DB**: Bedrock Knowledge Base (マネージド)
- **API**: API Gateway + Lambda
- **UI**: Streamlit / Slack Bot
- **データ保存**: DynamoDB, S3

### システム構成

```
┌─────────────┐
│ Streamlit   │
│ Slack Bot   │
└──────┬──────┘
       │
       ↓
┌──────────────┐
│ API Gateway  │
└──────┬───────┘
       │
       ↓
┌──────────────┐      ┌────────────────┐
│   Lambda     │ ───→ │ Bedrock KB     │
│  (RAG Query) │      │ (S3 + Vector)  │
└──────────────┘      └────────────────┘
       │
       ↓
┌──────────────┐
│  DynamoDB    │
│ (Feedback)   │
└──────────────┘
```

## プロジェクト構造

```
bedrock-knowledge-base-demo/
├── README.md                    # このファイル
├── .gitignore
├── .env.example                 # 環境変数のサンプル
├── requirements.txt             # Python 依存パッケージ
│
├── streamlit/                   # Streamlit UI
│   ├── app.py
│   └── README.md
│
├── slack-bot/                   # Slack Bot
│   ├── lambda_function.py
│   └── README.md
│
├── lambda/                      # Lambda 関数
│   ├── rag_query/              # RAG クエリ処理
│   │   └── lambda_function.py
│   └── metadata_handler/       # メタデータ自動付与
│       └── lambda_function.py
│
├── docs/                        # ドキュメント
│   └── architecture.md         # アーキテクチャ詳細
│
└── sample-documents/            # サンプルドキュメント
    └── README.md
```

## セットアップ

### 前提条件

- Python 3.11+
- AWS アカウント
- AWS CLI 設定済み
- Bedrock にアクセス可能なリージョン (us-east-1, us-west-2 など)

### 環境変数

`.env.example` をコピーして `.env` を作成し、以下の値を設定：

```bash
AWS_REGION=us-east-1
BEDROCK_KNOWLEDGE_BASE_ID=your-kb-id
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
DYNAMODB_TABLE_NAME=onboarding-rag-feedback
```

### インストール

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# Streamlit アプリの起動
cd streamlit
streamlit run app.py
```

## ドキュメント管理

### S3 階層構造

```
s3://your-bucket/documents/
├── common/                 # 全社共通ドキュメント
│   ├── hr/                # 人事関連
│   ├── finance/           # 経理関連
│   └── it/                # IT 関連
└── projects/               # 案件別ドキュメント
    ├── project-a/
    └── project-b/
```

### メタデータ自動付与

Lambda がアップロード時に S3 パスからメタデータを自動生成：

- `category`: common / projects
- `department`: hr / finance / it など
- `project`: プロジェクト名（該当する場合）

## フィードバック機能

### 評価データ

- 各回答に 👍/👎 の評価ボタン
- DynamoDB に保存（質問、回答、評価、コメント）

### レポート

- 満足度ダッシュボード (CloudWatch / QuickSight)
- 週次レポート（満足度の低い質問を集計）

## 開発ロードマップ

### Phase 1: PoC (現在)

- [ ] 基本的な RAG 機能実装
- [ ] Streamlit UI
- [ ] 全社共通ドキュメントのみ対応

### Phase 2: MVP

- [ ] Slack Bot 実装
- [ ] フィードバック機能
- [ ] メタデータによるフィルタリング

### Phase 3: 本番運用

- [ ] 案件別ドキュメント対応
- [ ] QuickSight ダッシュボード
- [ ] セキュリティ強化（IAM、認証認可）

## ライセンス

MIT

## 参考資料

- [Amazon Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Bedrock Knowledge Base](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
- [Streamlit Documentation](https://docs.streamlit.io/)
