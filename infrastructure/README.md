# Infrastructure - AWS CDK

AWS CDKを使用したBedrock Knowledge Base Demoのインフラストラクチャ定義

## 概要

このディレクトリには、AWS CDKを使用したインフラストラクチャのコード（IaC）が含まれています。
Python 3.11以上を使用してAWSリソースを定義・デプロイします。

## 前提条件

### 必要なツール

- Python 3.11以上
- Node.js 18以上（AWS CDK CLIのため）
- AWS CLI 2.x
- AWS CDK CLI 2.x

### AWS認証情報

AWSアカウントとリージョンの設定が必要です：

```bash
# AWS CLIの設定
aws configure

# または環境変数で設定
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=123456789012
```

### Bedrockモデルアクセス

使用するリージョン（us-east-1推奨）でBedrockモデルへのアクセスを有効化してください：

1. AWS Console → Amazon Bedrock → Model access
2. Claude 3 Sonnetモデルを有効化

## セットアップ

### 1. 依存パッケージのインストール

プロジェクトルートディレクトリで実行：

```bash
# 仮想環境の作成（推奨）
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows

# 依存パッケージのインストール
pip install -r requirements.txt
```

### 2. AWS CDK CLIのインストール

```bash
npm install -g aws-cdk

# バージョン確認
cdk --version
```

### 3. AWS環境のブートストラップ

初回のみ実行が必要です：

```bash
cd infrastructure
cdk bootstrap aws://ACCOUNT_ID/REGION

# 例
cdk bootstrap aws://123456789012/us-east-1
```

## デプロイ

### スタックの確認

```bash
cd infrastructure

# スタック一覧の表示
cdk ls

# CloudFormationテンプレートの生成
cdk synth

# デプロイ前の差分確認
cdk diff
```

### デプロイ実行

```bash
# 開発環境へのデプロイ（デフォルト）
cdk deploy

# 特定の環境へのデプロイ
cdk deploy --context environment=dev
cdk deploy --context environment=staging
cdk deploy --context environment=prod

# 承認なしでデプロイ（CI/CD用）
cdk deploy --require-approval never
```

### デプロイ後の確認

デプロイが成功すると、以下の出力が表示されます：

```
Outputs:
BedrockKnowledgeBaseStack-dev.DocumentsBucketName = bedrock-kb-demo-documents-dev
BedrockKnowledgeBaseStack-dev.FeedbackTableName = bedrock-kb-demo-feedback-dev
BedrockKnowledgeBaseStack-dev.LambdaExecutionRoleArn = arn:aws:iam::123456789012:role/...
```

## リソース構成（Phase 1）

### S3バケット
- **用途**: ドキュメント保存
- **名前**: `bedrock-kb-demo-documents-{environment}`
- **機能**:
  - バージョニング有効
  - 暗号化（S3マネージド）
  - パブリックアクセスブロック
  - 古いバージョンの自動削除（90日後）

### DynamoDBテーブル
- **用途**: フィードバックデータ保存
- **名前**: `bedrock-kb-demo-feedback-{environment}`
- **キー構成**:
  - パーティションキー: `feedbackId`
  - ソートキー: `timestamp`
- **GSI**: `QuestionIdIndex`（質問IDでの検索用）
- **課金**: オンデマンド

### IAMロール
- **用途**: Lambda実行ロール
- **名前**: `bedrock-kb-demo-lambda-execution-{environment}`
- **権限**:
  - S3バケットの読み取り
  - DynamoDBテーブルの読み書き
  - Bedrockモデルの呼び出し
  - CloudWatch Logsへの書き込み

## スタック削除

リソースを削除する場合：

```bash
cd infrastructure

# 削除前の確認
cdk destroy --context environment=dev

# 承認なしで削除（注意！）
cdk destroy --require-approval never
```

**注意**: S3バケットとDynamoDBテーブルは`RemovalPolicy.RETAIN`が設定されているため、
スタック削除後も残ります。完全に削除する場合は、AWS Consoleから手動で削除してください。

## トラブルシューティング

### エラー: "CDK app has no stacks"

`infrastructure/`ディレクトリで実行していることを確認してください。

```bash
cd infrastructure
cdk ls
```

### エラー: "Unable to resolve AWS account"

AWS認証情報が設定されていません：

```bash
aws configure
# または
export AWS_ACCOUNT_ID=123456789012
export AWS_REGION=us-east-1
```

### エラー: "This stack uses assets, so the toolkit stack must be deployed"

ブートストラップが必要です：

```bash
cdk bootstrap aws://ACCOUNT_ID/REGION
```

### エラー: Python モジュールが見つからない

依存パッケージをインストールしてください：

```bash
pip install -r requirements.txt
```

## ディレクトリ構造

```
infrastructure/
├── app.py                           # CDKアプリのエントリーポイント
├── cdk.json                         # CDK設定ファイル
├── README.md                        # このファイル
└── stacks/
    ├── __init__.py
    └── bedrock_knowledge_base_stack.py  # メインスタック定義
```

## 環境変数

### デプロイ時

- `AWS_REGION`: デプロイ先のリージョン（デフォルト: us-east-1）
- `AWS_ACCOUNT_ID`: AWSアカウントID
- `CDK_DEFAULT_ACCOUNT`: CDKが自動検出したアカウントID

### コンテキスト変数

`cdk.json`または`--context`オプションで設定：

- `environment`: 環境名（dev/staging/prod）

## 参考資料

- [AWS CDK Documentation](https://docs.aws.amazon.com/cdk/)
- [AWS CDK Python Reference](https://docs.aws.amazon.com/cdk/api/v2/python/)
- [CDK Best Practices](https://docs.aws.amazon.com/cdk/v2/guide/best-practices.html)
- [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/)

## 次のステップ

1. **Lambda関数の追加**: RAGクエリ処理、メタデータハンドラー
2. **API Gatewayの追加**: REST APIエンドポイント
3. **Bedrock Knowledge Baseの作成**: ベクトルDBとナレッジベース
4. **モニタリング**: CloudWatch ダッシュボード、アラーム
5. **CI/CD**: GitHub Actionsでの自動デプロイ

詳細は`docs/architecture.md`を参照してください。
