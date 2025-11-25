# アーキテクチャ詳細

## システム全体図

```
┌──────────────────────────────────────────────────────────┐
│                     ユーザー                              │
│                 (Streamlit / Slack)                      │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ↓
┌────────────────────────────────────────────────────────────┐
│                    API Gateway                             │
└────────────────────┬───────────────────────────────────────┘
                     │
                     ↓
         ┌───────────────────────┐
         │  Lambda (RAG Query)   │
         └───────┬───────────────┘
                 │
      ┌──────────┼──────────┐
      │          │          │
      ↓          ↓          ↓
┌─────────┐ ┌─────────┐ ┌──────────┐
│Bedrock  │ │DynamoDB │ │CloudWatch│
│KB       │ │(Feedback)│ │(Metrics) │
└────┬────┘ └─────────┘ └──────────┘
     │
     ↓
┌─────────────────┐
│  S3 (Documents) │
│  + Metadata     │
└─────────────────┘
```

## コンポーネント詳細

### 1. Bedrock Knowledge Base

**役割**: ドキュメント検索とベクトル検索

**主な機能**:
- S3 のドキュメントを自動インデックス化
- ベクトル検索（埋め込みモデルによる）
- メタデータフィルタリング

**設定**:
```python
{
  "knowledgeBaseId": "XXXXXX",
  "dataSource": {
    "s3": {
      "bucketName": "your-bucket",
      "inclusionPrefixes": ["documents/"]
    }
  },
  "embeddingModel": "amazon.titan-embed-text-v1",
  "vectorStore": "managed"  # Bedrockマネージド
}
```

### 2. Lambda Functions

#### rag_query

RAG クエリの処理

```python
def lambda_handler(event, context):
    # 1. ユーザーの質問を取得
    query = event['query']
    user_id = event['user_id']

    # 2. ユーザー情報から所属案件を取得
    user_projects = get_user_projects(user_id)

    # 3. メタデータフィルタを構築
    filters = build_filters(user_projects)

    # 4. Bedrock Knowledge Base で検索
    response = bedrock.retrieve_and_generate(
        knowledgeBaseId=KB_ID,
        query=query,
        filters=filters
    )

    # 5. 回答を返す
    return {
        'answer': response['output']['text'],
        'sources': response['citations']
    }
```

#### metadata_handler

S3 アップロード時にメタデータを自動付与

```python
def lambda_handler(event, context):
    # S3 イベントからファイルパスを取得
    s3_key = event['Records'][0]['s3']['object']['key']
    # 例: "documents/common/hr/就業規則.pdf"

    # パスを解析
    parts = s3_key.split('/')
    category = parts[1]  # "common"
    department = parts[2] if len(parts) > 3 else "general"

    # メタデータを付与
    s3.copy_object(
        Bucket=bucket,
        CopySource={'Bucket': bucket, 'Key': s3_key},
        Key=s3_key,
        Metadata={
            'category': category,
            'department': department
        },
        MetadataDirective='REPLACE'
    )

    # Knowledge Base に同期トリガー
    bedrock.start_ingestion_job(
        knowledgeBaseId=KB_ID,
        dataSourceId=DS_ID
    )
```

### 3. DynamoDB

#### Feedback テーブル

フィードバックデータの保存

```
Primary Key: feedback_id (String)
Sort Key: timestamp (Number)

Attributes:
- user_id: String
- question: String
- answer: String
- rating: String (helpful / not_helpful)
- comment: String (optional)
- session_id: String
- metadata: Map
```

#### QuestionHistory テーブル

質問履歴の保存

```
Primary Key: question_id (String)
Sort Key: timestamp (Number)

Attributes:
- user_id: String
- question: String
- has_answer: Boolean
- rating: String (optional)
- category: String (auto-classified)
```

### 4. UI Layer

#### Streamlit

```python
import streamlit as st
import boto3

# タイトル
st.title("社内ドキュメント検索")

# 質問入力
query = st.text_input("質問を入力してください")

if st.button("検索"):
    # Lambda 呼び出し
    response = lambda_client.invoke(
        FunctionName='rag-query',
        Payload=json.dumps({'query': query})
    )

    # 回答表示
    st.write(response['answer'])

    # 情報源表示
    st.write("参考ドキュメント:")
    for source in response['sources']:
        st.write(f"- {source['document']} (ページ {source['page']})")

    # フィードバック
    col1, col2 = st.columns(2)
    with col1:
        if st.button("👍 役に立った"):
            save_feedback(query, response, "helpful")
    with col2:
        if st.button("👎 役に立たなかった"):
            save_feedback(query, response, "not_helpful")
```

#### Slack Bot

```python
from slack_bolt import App

app = App(token=SLACK_BOT_TOKEN)

@app.event("app_mention")
def handle_mention(event, say):
    # 質問を抽出
    question = event['text'].replace(f"<@{BOT_USER_ID}>", "").strip()

    # Lambda 呼び出し
    response = lambda_client.invoke(
        FunctionName='rag-query',
        Payload=json.dumps({'query': question, 'user_id': event['user']})
    )

    # Slack に返信
    say(
        text=response['answer'],
        blocks=[
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": response['answer']}
            },
            {
                "type": "context",
                "elements": [{"type": "mrkdwn", "text": f"参考: {sources}"}]
            }
        ]
    )
```

## データフロー

### 1. ドキュメント取り込み

```
1. ドキュメントを S3 にアップロード
   ↓
2. S3 Event → EventBridge
   ↓
3. Lambda (metadata_handler) が起動
   ↓
4. S3 パスからメタデータを抽出・付与
   ↓
5. Bedrock Knowledge Base の同期をトリガー
   ↓
6. Knowledge Base がドキュメントをインデックス化
```

### 2. 質問応答

```
1. ユーザーが質問を入力 (Streamlit / Slack)
   ↓
2. API Gateway → Lambda (rag_query)
   ↓
3. ユーザー情報から所属案件を取得
   ↓
4. メタデータフィルタを構築
   ↓
5. Bedrock Knowledge Base で検索
   ↓
6. 回答 + 情報源を返す
   ↓
7. UI に表示
```

### 3. フィードバック収集

```
1. ユーザーが 👍/👎 をクリック
   ↓
2. フィードバックデータを DynamoDB に保存
   ↓
3. CloudWatch でメトリクス記録
   ↓
4. 週次で Lambda が集計レポート生成
   ↓
5. Slack に通知
```

## セキュリティ

### IAM ポリシー

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:Retrieve",
        "bedrock:RetrieveAndGenerate"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::your-bucket/documents/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:Query"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/onboarding-rag-*"
    }
  ]
}
```

### アクセス制御

- ユーザーの所属案件に基づいてメタデータフィルタリング
- 全社共通ドキュメントは誰でもアクセス可能
- 案件別ドキュメントは所属メンバーのみ

## コスト試算

| サービス | 月額概算 (1000質問/月) |
|---------|----------------------|
| Bedrock (Claude 3 Sonnet) | ¥2,000 |
| Bedrock Knowledge Base | ¥1,000 |
| Lambda | ¥100 |
| DynamoDB | ¥500 |
| S3 | ¥200 |
| API Gateway | ¥100 |
| **合計** | **¥3,900** |

## スケーリング

- Lambda: 自動スケーリング
- Bedrock Knowledge Base: マネージドでスケーラブル
- DynamoDB: オンデマンドまたはプロビジョニング
- API Gateway: 自動スケーリング

## 監視・運用

### CloudWatch メトリクス

- リクエスト数
- エラー率
- レスポンス時間
- 満足度 (👍/👎 の割合)

### アラート

- エラー率 > 5%
- レスポンス時間 > 5秒
- 満足度 < 70%
