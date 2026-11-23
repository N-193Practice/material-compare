# Material Compare — 建材検索・比較アプリ

メーカー横断で建材を検索し、最大3件を横並びで比較できる Web アプリです。
建材選定の「カタログを1冊ずつ見比べる」手間を減らすことを目的にしています。

![建材検索画面](docs/images/SC01_検索結果_比較追加.png)

## 技術スタック
| 領域 | 技術 |
|---|---|
| フロントエンド | Angular（Standalone / Signals / Reactive Forms）, TypeScript |
| テスト | Jest, Angular Testing Library, JUnit 5, MockMvc |
| バックエンド | Spring Boot 4.1 (Java 25), Spring Security 7, Spring Data JPA |
| DB | MySQL 8, Flyway |
| インフラ | AWS（CloudFront, S3, EC2, ECR, Secrets Manager）, AWS CDK (TypeScript), Docker Compose |
| CI/CD | GitHub Actions（OIDC 連携）, Dependabot |

## 構成
```mermaid
flowchart LR
    U[ブラウザ] -->|HTTPS| CF[CloudFront]
    CF -->|"/*"| S3[(S3: Angular)]
    CF -->|"/api/*"| EC2[EC2: Spring Boot + MySQL]
    GH[GitHub Actions] -->|OIDC| AWS[デプロイ / 起動・停止]
```

**デモ環境はコスト削減のため必要な時だけ起動しています。** 停止中はフロント画面のみ表示され、API は「停止中」と表示されます（構成の詳細: [docs/07_infrastructure.md](docs/07_infrastructure.md)）。

## ドキュメント

**Excel 版の設計書**（`docs/excel/`）

| ドキュメント | 内容 |
|---|---|
| 基本設計書.xlsx | システム概要・構成図、機能/非機能要件、画面一覧・遷移図、デザインガイド、画面設計（画面イメージ・項目定義・イベント定義）、API、メッセージ、セキュリティ、インフラ・コスト試算、CI/CD |
| テーブル定義書.xlsx | ER図、テーブル一覧、カラム定義、インデックス、初期データ |
| テスト仕様書.xlsx | テスト方針、結果サマリ（自動集計）、単体・インフラ・結合テストのケースと結果 |

**Markdown 版**（GitHub 上で読みやすい版）

| 内容 | ファイル |
|---|---|
| 要件定義 | [docs/01_requirements.md](docs/01_requirements.md) |
| 画面設計・画面遷移 | [docs/02_screens.md](docs/02_screens.md) |
| ER図 | [docs/03_er.md](docs/03_er.md) |
| API仕様（OpenAPI） | [docs/04_api.yaml](docs/04_api.yaml) |
| セキュリティ対策 | [docs/05_security.md](docs/05_security.md) |
| テスト方針 | [docs/06_test.md](docs/06_test.md) |
| インフラ構成・CI/CD・コスト | [docs/07_infrastructure.md](docs/07_infrastructure.md) |
| 技術選定の記録（ADR） | [docs/adr/](docs/adr/) |

## 起動方法
```bash
cp .env.example .env
docker compose up -d --build      # MySQL + API (http://localhost:8080)

cd frontend
npm ci
npm start                         # http://localhost:4200 （/api は 8080 へプロキシ）
```

## テスト
```bash
cd frontend && npm run test:coverage
cd backend  && mvn test
cd infra    && npm test          # インフラのセキュリティ要件（CDK）
```

## セキュリティ対策（抜粋）
XSS（自動エスケープ + CSP）、CSRF（Cookie トークン + ヘッダ検証）、SQLインジェクション（バインドパラメータ + LIKE エスケープ）、
エラー時の内部情報非公開、BCrypt、秘密情報の環境変数化、依存関係の脆弱性チェック。詳細は [docs/05_security.md](docs/05_security.md)。

## AWS へのデプロイ
[docs/07_infrastructure.md](docs/07_infrastructure.md) の「初回セットアップ手順」を参照。以降は main に push すると自動デプロイされ、Actions タブの `Start environment` / `Stop environment` で起動・停止できます。

## 今後の改善
- ログイン（JWT / HttpOnly Cookie）とお気に入り
- 比較画面で優れた値のハイライト
- Playwright による E2E テスト
