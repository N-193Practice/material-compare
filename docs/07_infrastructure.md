# インフラ構成・CI/CD

## 構成図
```mermaid
flowchart LR
    U[ユーザー] -->|HTTPS| CF[CloudFront<br/>セキュリティヘッダー付与]
    CF -->|"/* (OAC)"| S3[(S3<br/>Angular ビルド成果物<br/>非公開)]
    CF -->|"/api/* (キャッシュなし)"| EC2

    subgraph VPC["VPC（パブリックサブネットのみ / NAT なし）"]
        EC2["EC2 t4g.small (ARM)<br/>Docker Compose<br/>API(Spring Boot) + MySQL<br/>SG: CloudFront からの 8080 のみ"]
    end

    EC2 -->|pull| ECR[(ECR)]
    EC2 -->|DB パスワード| SM[Secrets Manager]

    GH[GitHub Actions] -->|OIDC で一時認証| IAM[IAM Role<br/>main ブランチ限定]
    GH -->|push| ECR
    GH -->|sync| S3
    GH -->|SSM Run Command| EC2
    GH -->|start / stop| EC2
```

## 方針
| 方針 | 内容 |
|---|---|
| 必要な時だけ起動 | API と DB を載せた EC2 を GitHub Actions のボタンで起動・停止する。毎日 0:00 JST に自動停止 |
| 常時公開 | フロント（S3 + CloudFront）は常時公開。API 停止中は画面に「停止中」と表示 |
| 同一オリジン | `/api/*` を CloudFront 経由で EC2 に流すため、CORS 不要で Cookie・CSRF 対策がそのまま動く |
| IaC | AWS CDK (TypeScript) で全リソースをコード化（`infra/`）。セキュリティ要件は Jest でテスト |
| 鍵を持たない | GitHub → AWS は OIDC。アクセスキーを発行しない。EC2 への SSH なし（SSM で操作） |

## CI/CD
| ワークフロー | トリガー | 内容 |
|---|---|---|
| `ci.yml` | PR | フロント（Jest・ビルド・npm audit）、バックエンド（mvn verify）、インフラ（型チェック・Jest） |
| `deploy.yml` | main への push | CI → フロントを S3 へ配置＋CloudFront 無効化 / API の arm64 イメージを ECR へ push → EC2 が起動中なら SSM で入れ替え |
| `env-start.yml` | 手動 | EC2 を起動し、API が応答するまで待つ |
| `env-stop.yml` | 手動 ＋ 毎日 0:00 JST | EC2 を停止 |

## 月額コストの目安（東京リージョン・2026年11月時点・税別）
| 項目 | 停止中 | 起動中（1時間あたり） |
|---|---|---|
| EC2 t4g.small | 0 | 約 $0.022 |
| パブリック IPv4（Elastic IP） | 約 $3.7/月 | （左に含む） |
| EBS gp3 20GB | 約 $1.9/月 | （左に含む） |
| Secrets Manager | $0.4/月 | - |
| S3 / CloudFront / ECR | ほぼ 0（少量のため） | - |
| **合計** | **約 $6/月** | 月30時間起動しても +$1 未満 |

> 正確な金額は AWS Pricing Calculator で確認すること。予算アラート（既定 $10/月）をメールで受け取れる。
> 常時起動にする場合は ALB + ECS Fargate + RDS 構成が定石だが、ALB と RDS だけで月 $40 以上かかるため今回は採用しない（[ADR-0003](adr/0003-on-demand-ec2.md)）。

## 初回セットアップ手順
1. AWS CLI で認証（`aws configure sso` 等）し、CDK をブートストラップ
   ```bash
   cd infra && npm ci
   npx cdk bootstrap aws://<アカウントID>/ap-northeast-1
   ```
2. デプロイ（GitHub の OIDC プロバイダーが既にある場合は `-c githubOidcProviderArn=...` を追加）
   ```bash
   npx cdk deploy -c githubRepo=<owner>/<repo> -c alertEmail=<メールアドレス>
   ```
3. 出力された値を GitHub リポジトリの **Settings → Secrets and variables → Actions → Variables** に登録
   | Variable | CDK の Output |
   |---|---|
   | `AWS_ROLE_ARN` | AwsRoleArn |
   | `SITE_BUCKET` | SiteBucketName |
   | `DISTRIBUTION_ID` | DistributionId |
   | `ECR_REPOSITORY_URI` | EcrRepositoryUri |
   | `INSTANCE_ID` | InstanceId |
   | `SITE_URL` | SiteUrl |
4. main に push → `Deploy` が走り、アプリが公開される
5. 使い終わったら Actions タブから `Stop environment` を実行

## 片付け
```bash
cd infra && npx cdk destroy -c githubRepo=<owner>/<repo>
```
