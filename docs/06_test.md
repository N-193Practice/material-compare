# テスト方針

| レベル | ツール | 対象 | 方針 |
|---|---|---|---|
| フロント ユニット | Jest | サービス、状態管理（`CompareStore`） | ロジックの分岐を網羅 |
| フロント コンポーネント | Jest + Angular Testing Library | 画面単位 | 実装の詳細ではなく **ユーザーから見た振る舞い** をテストする（ラベル・ロールで要素を取得） |
| API | JUnit 5 + MockMvc (`@WebMvcTest`) | Controller、バリデーション、セキュリティ設定 | 正常系・入力エラー・認可・CSRF・ヘッダー |
| リポジトリ | `@DataJpaTest` + H2 (MySQLモード) | 検索条件 | Flyway の初期データで検証 |
| インフラ | Jest + CDK assertions | CloudFormation テンプレート | S3 非公開・SSH なし・IMDSv2・OIDC の条件などセキュリティ要件 |
| E2E（余裕があれば） | Playwright | 検索→比較の一連の流れ | 主要シナリオ1〜2本 |

## 実行方法
```bash
cd frontend && npm test            # npm run test:coverage でカバレッジ
cd backend  && mvn test
cd infra    && npm test
```

## テストケース一覧
テストケースと実施結果は **[docs/excel/テスト仕様書.xlsx](excel/テスト仕様書.xlsx)** で管理する（FT: フロント単体 / BT: API 単体 / IT: インフラ / MT: 結合・手動）。
