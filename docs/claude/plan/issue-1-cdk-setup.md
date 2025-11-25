# Issue #1: IaCプロジェクトのセットアップ（AWS CDK）

## 概要

AWS CDKを使用してインフラストラクチャをコード化するための基盤を構築します。

## Issue情報

- **Issue番号**: #1
- **タイトル**: IaCプロジェクトのセットアップ（AWS CDK）
- **ラベル**: infrastructure, phase-1, priority-high
- **ブランチ**: feature/1-setup-aws-cdk-project

## 実装タスク

### 1. infrastructure/ディレクトリの作成
- CDKプロジェクトのルートディレクトリを作成
- プロジェクト構造の基盤を整備

### 2. AWS CDKプロジェクトの初期化（Python）
- CDKの基本構造をセットアップ
- Python 3.11+を使用
- CDK v2を使用（aws-cdk-lib）

### 3. infrastructure/stacks/ディレクトリと__init__.pyの作成
- スタック定義用のディレクトリ構造を作成
- Pythonパッケージとして認識させるため__init__.pyを配置

### 4. 基本的なスタック構成の作成（BedrockKnowledgeBaseStack）
- Bedrock Knowledge Base用のメインスタックを実装
- 以下のリソース定義を含む:
  - S3バケット（ドキュメント保存用）
  - DynamoDB テーブル（フィードバックデータ用）
  - Lambda関数（RAGクエリ処理、メタデータハンドラー）
  - API Gateway（REST API）
  - IAMロール・ポリシー
  - Bedrock Knowledge Base（今後の実装で追加）

### 5. CDKアプリケーションのエントリーポイント（app.py）作成
- CDKアプリケーションのメインファイルを作成
- スタックのインスタンス化
- 環境変数の設定（AWS_REGION等）

### 6. requirements.txtにCDK依存関係を追加
必要なパッケージ:
- `aws-cdk-lib>=2.100.0`
- `constructs>=10.0.0`
- その他必要なAWS CDKライブラリ

### 7. cdk.jsonの設定ファイル作成
- CDKの設定ファイルを作成
- Python 3.11対応
- アプリケーションエントリーポイントの指定
- コンテキスト設定

### 8. infrastructure/README.mdの作成（デプロイ手順を記載）
以下の内容を記載:
- セットアップ手順
- 前提条件
- デプロイコマンド
- 削除方法
- トラブルシューティング

### 9. 動作確認（cdk ls, cdk synthコマンドの実行）
- `cdk ls`: スタック一覧の表示
- `cdk synth`: CloudFormationテンプレートの生成
- エラーがないことを確認

## 成果物

```
infrastructure/
├── app.py                           # CDKアプリケーションのエントリーポイント
├── cdk.json                         # CDK設定ファイル
├── README.md                        # デプロイ手順
├── requirements.txt                 # CDK依存関係（infrastructure用）
└── stacks/
    ├── __init__.py
    └── bedrock_knowledge_base_stack.py  # メインスタック
```

ルートディレクトリの`requirements.txt`にもCDK関連の依存関係を追加

## 技術仕様

### AWS CDK
- **バージョン**: CDK v2 (aws-cdk-lib)
- **言語**: Python 3.11+
- **リージョン**: us-east-1（Bedrock対応リージョン）

### スタック設計
- **スタック名**: BedrockKnowledgeBaseStack
- **命名規則**: {プロジェクト名}-{環境}-{リソース種別}
- **タグ**: Project, Environment, Phase

### リソース構成（Phase 1）
1. **S3バケット**
   - ドキュメント保存用
   - バージョニング有効化
   - ライフサイクルポリシー設定

2. **DynamoDBテーブル**
   - フィードバックデータ保存用
   - オンデマンド課金モード
   - GSI: 質問ID、タイムスタンプでの検索

3. **Lambda関数**
   - RAGクエリ処理
   - メタデータ自動付与

4. **API Gateway**
   - REST API
   - CORS設定
   - APIキー認証（初期）

5. **IAMロール**
   - Lambda実行ロール
   - Bedrock アクセス権限
   - S3、DynamoDB アクセス権限

## 依存関係

なし（最初のタスク）

## 見積もり

1日

## チェックリスト

- [ ] infrastructure/ディレクトリの作成
- [ ] AWS CDKプロジェクトの初期化（Python）
- [ ] infrastructure/stacks/ディレクトリと__init__.pyの作成
- [ ] 基本的なスタック構成の作成（BedrockKnowledgeBaseStack）
- [ ] CDKアプリケーションのエントリーポイント（app.py）作成
- [ ] requirements.txtにCDK依存関係を追加
- [ ] cdk.jsonの設定ファイル作成
- [ ] infrastructure/README.mdの作成（デプロイ手順を記載）
- [ ] 動作確認（cdk ls, cdk synthコマンドの実行）

## 参考資料

- [AWS CDK Documentation](https://docs.aws.amazon.com/cdk/)
- [AWS CDK Python Reference](https://docs.aws.amazon.com/cdk/api/v2/python/)
- [Bedrock Knowledge Base](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
