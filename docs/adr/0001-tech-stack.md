# ADR-0001: 技術スタックの選定

- 日付: 2026-11-20
- 状態: 採用

## 背景
1週間でフロントエンドを中心としたポートフォリオを作る。応募先のプロダクト（TypeScript / Angular）に近い構成で、設計・テスト・セキュリティまで示したい。

## 決定
- フロントエンド: **Angular（Standalone Components / Signals / Reactive Forms）+ TypeScript**
- テスト: **Jest + Angular Testing Library**（Angular 標準の Vitest ではなく、応募先と同じ構成にした）
- バックエンド: **Spring Boot 4.1（Java 25 LTS）**。業務で使い慣れており短期間で堅いAPIを作れるため。3.5 は 2026年6月に OSS サポートが終了しているので、新規開発として最新の安定版を選んだ
- DB: MySQL 8 + Flyway（スキーマのバージョン管理）
- 実行環境: Docker Compose（ローカル・AWS 共通）
- インフラ: AWS + AWS CDK (TypeScript)。フロントと同じ言語でインフラも書け、型チェックとテストができるため（[ADR-0003](0003-on-demand-ec2.md)）

## 検討した代替案
- バックエンドを Laravel にする → 応募先と同じだが学習コストで期限に間に合わないリスク。API仕様（OpenAPI）で境界を明確にしているので、後から差し替え可能
- バックエンドをモックにする → フロントに集中できるが、CSRF・認証の一連の流れを示せない

## 結果
- フロントとバックの境界は `docs/04_api.yaml` で管理する
