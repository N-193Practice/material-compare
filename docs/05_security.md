# セキュリティ対策

OWASP Top 10 (2021) を基準に、このアプリで実施している対策を整理する。

| 脅威 | 対策 | 実装箇所 | 状態 |
|---|---|---|---|
| XSS（A03） | Angular のテンプレート補間による自動エスケープ。`innerHTML` / `bypassSecurityTrust*` は使わない | `material-search.html` / テスト: `material-search.spec.ts` | ✅ |
| XSS の被害軽減 | Content-Security-Policy ヘッダー（`script-src 'self'` 等） | `SecurityConfig` | ✅ |
| SQLインジェクション（A03） | JPA Criteria API のバインドパラメータのみ使用。LIKE のワイルドカード（`%` `_`）もエスケープ | `MaterialSpecifications` / テスト: `MaterialRepositoryTest` | ✅ |
| CSRF（A01） | Spring Security の `csrf.spa()`（XSRF-TOKEN Cookie ＋ X-XSRF-TOKEN ヘッダ検証）＋ Angular `withXsrfConfiguration` | `SecurityConfig`, `app.config.ts` / テスト: `MaterialControllerTest` | ✅ |
| 入力値検証 | フロント（Reactive Forms）とサーバー（Bean Validation）の両方で検証。サーバー側を正とする | `MaterialSearchRequest` | ✅ |
| 情報漏えい（A05） | エラーは ProblemDetail で汎用メッセージのみ返す。スタックトレースは返さない | `GlobalExceptionHandler`, `application.yml` | ✅ |
| クリックジャッキング | `X-Frame-Options: DENY`, `frame-ancestors 'none'` | `SecurityConfig` | ✅ |
| 認証情報の保護（A02/A07） | パスワードは BCrypt でハッシュ化。JWT は HttpOnly + Secure + SameSite=Lax Cookie に保存（JS から読めない＝XSS で盗まれにくい） | `SecurityConfig`（AuthController 予定） | 🔶 11/23 |
| 認証失敗時の情報 | 「メールまたはパスワードが違います」とまとめて返す（アカウントの存在を推測させない） | AuthController 予定 | ⬜ |
| 秘密情報の管理 | DB パスワード等は環境変数で渡す。`.env` は Git 管理外 | `application.yml`, `.gitignore` | ✅ |
| 脆弱な依存関係（A06） | Dependabot で週次チェック、CI で `npm audit` | `.github/` | ✅ |
| コンテナ | アプリを root 以外のユーザーで実行。ECR で push 時に脆弱性スキャン | `backend/Dockerfile`, `infra/` | ✅ |
| クラウド認証情報（A07） | GitHub Actions → AWS は OIDC で一時認証。アクセスキーを発行しない。ロールは main ブランチ限定・最小権限 | `infra/lib/material-compare-stack.ts` | ✅ |
| サーバーへの侵入経路 | EC2 は SSH ポートを開けず SSM で操作。8080 番は CloudFront からのみ許可。IMDSv2 必須 | 同上 / テスト: `infra/test/` | ✅ |
| 通信・保存データの暗号化 | CloudFront で HTTPS 強制＋HSTS。S3・EBS は暗号化、S3 は非公開（OAC 経由のみ） | 同上 | ✅ |
| フロントのセキュリティヘッダー | CloudFront の Response Headers Policy で CSP / X-Frame-Options 等を付与。CSP を厳しくするため Angular の critical CSS インライン化を無効化 | 同上, `angular.json` | ✅ |
| コスト面の DoS | 予算アラート、毎日の自動停止 | `infra/`, `env-stop.yml` | ✅ |
| 過剰なデータ公開 | エンティティを直接返さず DTO で必要な項目だけ返す | `MaterialResponse` | ✅ |

## 設計判断メモ
- **JWT を localStorage ではなく HttpOnly Cookie に置く理由**：localStorage は XSS が起きた場合に JS から読み取られる。Cookie にすると CSRF 対策が必要になるため、CSRF トークンとセットで対策した。
