import * as cdk from 'aws-cdk-lib';
import * as budgets from 'aws-cdk-lib/aws-budgets';
import * as cloudfront from 'aws-cdk-lib/aws-cloudfront';
import * as origins from 'aws-cdk-lib/aws-cloudfront-origins';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import { Construct } from 'constructs';
import { buildUserData } from './user-data';

export interface MaterialCompareStackProps extends cdk.StackProps {
  /** GitHub リポジトリ "owner/repo"。このリポジトリの main ブランチからのみ AWS を操作できる */
  readonly githubRepo: string;
  /** 既にアカウントに GitHub の OIDC プロバイダーがある場合はその ARN（1アカウントに1つしか作れないため） */
  readonly githubOidcProviderArn?: string;
  /** CloudFront の origin-facing マネージドプレフィックスリスト ID（未指定ならルックアップ） */
  readonly cloudFrontPrefixListId?: string;
  /** 予算アラートの通知先メール（未指定なら予算アラートを作らない） */
  readonly alertEmail?: string;
  /** 月額予算（USD） */
  readonly monthlyBudgetUsd?: number;
}

export class MaterialCompareStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props: MaterialCompareStackProps) {
    super(scope, id, props);

    // ========== ネットワーク: NAT Gateway は高いので作らず、パブリックサブネットのみ ==========
    const vpc = new ec2.Vpc(this, 'Vpc', {
      maxAzs: 1,
      natGateways: 0,
      subnetConfiguration: [{ name: 'public', subnetType: ec2.SubnetType.PUBLIC }],
    });

    // ========== コンテナイメージ置き場 ==========
    const apiRepo = new ecr.Repository(this, 'ApiRepository', {
      imageScanOnPush: true, // push 時に脆弱性スキャン
      lifecycleRules: [{ maxImageCount: 10 }],
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      emptyOnDelete: true,
    });

    // DB のアプリ用パスワード（自動生成。コードやリポジトリに置かない）
    const dbSecret = new secretsmanager.Secret(this, 'DbPassword', {
      description: 'material-compare MySQL app user password',
      generateSecretString: { excludePunctuation: true, passwordLength: 32 },
    });

    // ========== API + MySQL を動かす EC2（必要な時だけ起動） ==========
    const prefixList = props.cloudFrontPrefixListId
      ? ec2.PrefixList.fromPrefixListId(this, 'CloudFrontPrefixList', props.cloudFrontPrefixListId)
      : ec2.PrefixList.fromLookup(this, 'CloudFrontPrefixList', {
          prefixListName: 'com.amazonaws.global.cloudfront.origin-facing',
        });

    const apiSg = new ec2.SecurityGroup(this, 'ApiSecurityGroup', {
      vpc,
      description: 'API: only CloudFront can reach port 8080. No SSH (use SSM).',
      allowAllOutbound: true,
    });
    apiSg.addIngressRule(ec2.Peer.prefixList(prefixList.prefixListId), ec2.Port.tcp(8080), 'CloudFront only');

    const instanceRole = new iam.Role(this, 'ApiInstanceRole', {
      assumedBy: new iam.ServicePrincipal('ec2.amazonaws.com'),
      managedPolicies: [iam.ManagedPolicy.fromAwsManagedPolicyName('AmazonSSMManagedInstanceCore')],
    });
    apiRepo.grantPull(instanceRole);
    dbSecret.grantRead(instanceRole);

    const instance = new ec2.Instance(this, 'ApiInstance', {
      vpc,
      vpcSubnets: { subnetType: ec2.SubnetType.PUBLIC },
      instanceType: ec2.InstanceType.of(ec2.InstanceClass.T4G, ec2.InstanceSize.SMALL), // ARM(Graviton) で安価
      machineImage: ec2.MachineImage.latestAmazonLinux2023({ cpuType: ec2.AmazonLinuxCpuType.ARM_64 }),
      securityGroup: apiSg,
      role: instanceRole,
      requireImdsv2: true,
      blockDevices: [
        {
          deviceName: '/dev/xvda',
          volume: ec2.BlockDeviceVolume.ebs(20, { volumeType: ec2.EbsDeviceVolumeType.GP3, encrypted: true }),
        },
      ],
      userData: buildUserData({ region: this.region, repositoryUri: apiRepo.repositoryUri, secretArn: dbSecret.secretArn }),
    });

    // 停止・起動しても変わらない固定 IP
    const eip = new ec2.CfnEIP(this, 'ApiEip', { instanceId: instance.instanceId });

    // CloudFront のオリジンは IP ではなくドメイン名が必要なため、EIP から EC2 のパブリック DNS 名を組み立てる
    // 例: 13.112.1.2 -> ec2-13-112-1-2.ap-northeast-1.compute.amazonaws.com
    const apiOriginDomain = cdk.Fn.join('', [
      'ec2-',
      cdk.Fn.join('-', cdk.Fn.split('.', eip.attrPublicIp)),
      `.${this.region}.compute.amazonaws.com`,
    ]);

    // ========== フロントエンド: S3（非公開）+ CloudFront ==========
    const siteBucket = new s3.Bucket(this, 'SiteBucket', {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      encryption: s3.BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });

    // Angular のルーティング（/compare 等）を index.html に寄せる。拡張子付き（.js/.css）はそのまま
    const spaRewrite = new cloudfront.Function(this, 'SpaRewrite', {
      runtime: cloudfront.FunctionRuntime.JS_2_0,
      code: cloudfront.FunctionCode.fromInline(`
function handler(event) {
  var request = event.request;
  if (request.uri.indexOf('.') === -1) {
    request.uri = '/index.html';
  }
  return request;
}`),
    });

    const securityHeaders = new cloudfront.ResponseHeadersPolicy(this, 'SecurityHeaders', {
      securityHeadersBehavior: {
        contentSecurityPolicy: {
          contentSecurityPolicy:
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; " +
            "connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'",
          override: true,
        },
        strictTransportSecurity: { accessControlMaxAge: cdk.Duration.days(365), includeSubdomains: true, override: true },
        frameOptions: { frameOption: cloudfront.HeadersFrameOption.DENY, override: true },
        contentTypeOptions: { override: true },
        referrerPolicy: { referrerPolicy: cloudfront.HeadersReferrerPolicy.STRICT_ORIGIN_WHEN_CROSS_ORIGIN, override: true },
      },
    });

    const distribution = new cloudfront.Distribution(this, 'Distribution', {
      defaultRootObject: 'index.html',
      priceClass: cloudfront.PriceClass.PRICE_CLASS_200, // 日本を含む安価な区分
      defaultBehavior: {
        origin: origins.S3BucketOrigin.withOriginAccessControl(siteBucket),
        viewerProtocolPolicy: cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
        responseHeadersPolicy: securityHeaders,
        functionAssociations: [{ function: spaRewrite, eventType: cloudfront.FunctionEventType.VIEWER_REQUEST }],
      },
      // /api/* は同じドメインで EC2 に転送 → CORS 不要、Cookie・CSRF がそのまま動く
      additionalBehaviors: {
        '/api/*': {
          origin: new origins.HttpOrigin(apiOriginDomain, {
            protocolPolicy: cloudfront.OriginProtocolPolicy.HTTP_ONLY,
            httpPort: 8080,
          }),
          viewerProtocolPolicy: cloudfront.ViewerProtocolPolicy.HTTPS_ONLY,
          allowedMethods: cloudfront.AllowedMethods.ALLOW_ALL,
          cachePolicy: cloudfront.CachePolicy.CACHING_DISABLED,
          originRequestPolicy: cloudfront.OriginRequestPolicy.ALL_VIEWER_EXCEPT_HOST_HEADER,
        },
      },
    });

    // ========== GitHub Actions 用ロール（OIDC: 長期のアクセスキーを使わない） ==========
    const oidcProvider = props.githubOidcProviderArn
      ? iam.OidcProviderNative.fromOidcProviderArn(this, 'GithubOidc', props.githubOidcProviderArn)
      : new iam.OidcProviderNative(this, 'GithubOidc', {
          url: 'https://token.actions.githubusercontent.com',
          clientIds: ['sts.amazonaws.com'],
        });

    const deployRole = new iam.Role(this, 'GithubActionsRole', {
      description: 'Assumed by GitHub Actions (main branch only)',
      maxSessionDuration: cdk.Duration.hours(1),
      assumedBy: new iam.WebIdentityPrincipal(oidcProvider.oidcProviderArn, {
        StringEquals: {
          'token.actions.githubusercontent.com:aud': 'sts.amazonaws.com',
          'token.actions.githubusercontent.com:sub': `repo:${props.githubRepo}:ref:refs/heads/main`,
        },
      }),
    });

    // 最小権限: このスタックのリソースだけを操作できる
    apiRepo.grantPullPush(deployRole);
    siteBucket.grantReadWrite(deployRole);
    deployRole.addToPolicy(new iam.PolicyStatement({
      actions: ['cloudfront:CreateInvalidation'],
      resources: [`arn:aws:cloudfront::${this.account}:distribution/${distribution.distributionId}`],
    }));
    const instanceArn = `arn:aws:ec2:${this.region}:${this.account}:instance/${instance.instanceId}`;
    deployRole.addToPolicy(new iam.PolicyStatement({
      actions: ['ec2:StartInstances', 'ec2:StopInstances'],
      resources: [instanceArn],
    }));
    deployRole.addToPolicy(new iam.PolicyStatement({
      actions: ['ec2:DescribeInstances', 'ec2:DescribeInstanceStatus', 'ssm:GetCommandInvocation'],
      resources: ['*'], // Describe 系はリソース指定ができない
    }));
    deployRole.addToPolicy(new iam.PolicyStatement({
      actions: ['ssm:SendCommand'],
      resources: [instanceArn, `arn:aws:ssm:${this.region}::document/AWS-RunShellScript`],
    }));

    // ========== 予算アラート（使いすぎ防止） ==========
    if (props.alertEmail) {
      new budgets.CfnBudget(this, 'MonthlyBudget', {
        budget: {
          budgetType: 'COST',
          timeUnit: 'MONTHLY',
          budgetLimit: { amount: props.monthlyBudgetUsd ?? 10, unit: 'USD' },
        },
        notificationsWithSubscribers: [
          {
            notification: { notificationType: 'ACTUAL', comparisonOperator: 'GREATER_THAN', threshold: 80 },
            subscribers: [{ subscriptionType: 'EMAIL', address: props.alertEmail }],
          },
          {
            notification: { notificationType: 'FORECASTED', comparisonOperator: 'GREATER_THAN', threshold: 100 },
            subscribers: [{ subscriptionType: 'EMAIL', address: props.alertEmail }],
          },
        ],
      });
    }

    // ========== GitHub の Variables に設定する値 ==========
    new cdk.CfnOutput(this, 'AwsRoleArn', { value: deployRole.roleArn });
    new cdk.CfnOutput(this, 'SiteBucketName', { value: siteBucket.bucketName });
    new cdk.CfnOutput(this, 'DistributionId', { value: distribution.distributionId });
    new cdk.CfnOutput(this, 'EcrRepositoryUri', { value: apiRepo.repositoryUri });
    new cdk.CfnOutput(this, 'InstanceId', { value: instance.instanceId });
    new cdk.CfnOutput(this, 'SiteUrl', { value: `https://${distribution.distributionDomainName}` });
  }
}
