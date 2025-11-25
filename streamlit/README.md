# Streamlit UI

Bedrock Knowledge Base を使った質問応答システムの Web UI

## 機能

- 質問入力フォーム
- RAG による回答表示
- 情報源（ドキュメント名・ページ番号）の表示
- フィードバックボタン（👍/👎）
- 質問履歴の表示

## 起動方法

```bash
# このディレクトリに移動
cd streamlit

# Streamlit アプリの起動
streamlit run app.py
```

ブラウザで `http://localhost:8501` にアクセス

## 実装予定

- `app.py`: メインアプリケーション
- UI コンポーネント
- Bedrock Knowledge Base との連携
- フィードバックデータの保存
