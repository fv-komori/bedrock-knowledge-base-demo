# サンプルドキュメント

検証用のサンプルドキュメントを配置するディレクトリ

## 推奨する階層構造

```
sample-documents/
├── common/               # 全社共通ドキュメント
│   ├── hr/              # 人事関連
│   │   ├── 就業規則.pdf
│   │   ├── 有給休暇ガイド.md
│   │   └── 福利厚生.pdf
│   ├── finance/         # 経理関連
│   │   ├── 経費精算マニュアル.pdf
│   │   └── 交通費申請.md
│   └── it/              # IT 関連
│       ├── VPN接続ガイド.md
│       └── セキュリティポリシー.pdf
└── projects/            # 案件別ドキュメント
    ├── project-a/
    │   ├── 開発環境構築.md
    │   └── API仕様書.pdf
    └── project-b/
        └── マニュアル.pdf
```

## S3 へのアップロード

このディレクトリのドキュメントを S3 にアップロード:

```bash
# AWS CLI でアップロード
aws s3 sync ./sample-documents/ s3://your-bucket/documents/ --recursive
```

## メタデータの自動付与

Lambda が S3 パスから自動的にメタデータを付与:

- `common/hr/就業規則.pdf` → `category=common, department=hr`
- `projects/project-a/開発環境構築.md` → `category=projects, project=project-a`

## サンプルドキュメントの作成

検証用のサンプルドキュメントを作成してください:

1. **全社共通** (common/): 誰でも参照できる情報
2. **案件別** (projects/): 特定案件に関連する情報

対応フォーマット: PDF, Word (.docx), Markdown (.md), Text (.txt)
