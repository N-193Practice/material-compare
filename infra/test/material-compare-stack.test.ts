import * as cdk from 'aws-cdk-lib';
import { Match, Template } from 'aws-cdk-lib/assertions';
import { MaterialCompareStack } from '../lib/material-compare-stack';

/** インフラのセキュリティ要件をテストで担保する */
describe('MaterialCompareStack', () => {
  const app = new cdk.App();
  const stack = new MaterialCompareStack(app, 'TestStack', {
    env: { account: '123456789012', region: 'ap-northeast-1' },
    githubRepo: 'example/material-compare',
    cloudFrontPrefixListId: 'pl-00000000',
    alertEmail: 'alert@example.com',
  });
  const template = Template.fromStack(stack);

  it('S3 バケットは公開されず、HTTPS 以外のアクセスを拒否する', () => {
    template.hasResourceProperties('AWS::S3::Bucket', {
      PublicAccessBlockConfiguration: {
        BlockPublicAcls: true,
        BlockPublicPolicy: true,
        IgnorePublicAcls: true,
        RestrictPublicBuckets: true,
      },
    });
    template.hasResourceProperties('AWS::S3::BucketPolicy', {
      PolicyDocument: {
        Statement: Match.arrayWith([
          Match.objectLike({ Effect: 'Deny', Condition: { Bool: { 'aws:SecureTransport': 'false' } } }),
        ]),
      },
    });
  });

  it('EC2 はインターネット全体に開放せず、SSH ポートも開けない', () => {
    const inline = Object.values(template.findResources('AWS::EC2::SecurityGroup')).flatMap(
      (sg: any) => sg.Properties.SecurityGroupIngress ?? [],
    );
    const separate = Object.values(template.findResources('AWS::EC2::SecurityGroupIngress')).map(
      (r: any) => r.Properties,
    );
    const rules = [...inline, ...separate];
    expect(rules.length).toBeGreaterThan(0);
    for (const rule of rules) {
      expect(rule.CidrIp).toBeUndefined();
      expect(rule.CidrIpv6).toBeUndefined();
      expect(rule.FromPort).not.toBe(22);
    }
    template.hasResourceProperties('AWS::EC2::SecurityGroupIngress', {
      SourcePrefixListId: 'pl-00000000',
      FromPort: 8080,
      ToPort: 8080,
    });
  });

  it('EC2 は IMDSv2 必須・EBS 暗号化', () => {
    template.hasResourceProperties('AWS::EC2::LaunchTemplate', {
      LaunchTemplateData: { MetadataOptions: { HttpTokens: 'required' } },
    });
    template.hasResourceProperties('AWS::EC2::Instance', {
      BlockDeviceMappings: [Match.objectLike({ Ebs: Match.objectLike({ Encrypted: true }) })],
    });
  });

  it('NAT Gateway を作らない（コスト対策）', () => {
    template.resourceCountIs('AWS::EC2::NatGateway', 0);
  });

  it('GitHub Actions のロールは指定リポジトリの main ブランチだけが引き受けられる', () => {
    template.hasResourceProperties('AWS::IAM::Role', {
      AssumeRolePolicyDocument: {
        Statement: [
          Match.objectLike({
            Action: 'sts:AssumeRoleWithWebIdentity',
            Condition: {
              StringEquals: {
                'token.actions.githubusercontent.com:aud': 'sts.amazonaws.com',
                'token.actions.githubusercontent.com:sub': 'repo:example/material-compare:ref:refs/heads/main',
              },
            },
          }),
        ],
      },
    });
  });

  it('CloudFront は HTTPS にリダイレクトし、セキュリティヘッダーを付ける', () => {
    template.hasResourceProperties('AWS::CloudFront::Distribution', {
      DistributionConfig: Match.objectLike({
        DefaultCacheBehavior: Match.objectLike({ ViewerProtocolPolicy: 'redirect-to-https' }),
        CacheBehaviors: [Match.objectLike({ PathPattern: '/api/*', ViewerProtocolPolicy: 'https-only' })],
      }),
    });
    template.hasResourceProperties('AWS::CloudFront::ResponseHeadersPolicy', {
      ResponseHeadersPolicyConfig: Match.objectLike({
        SecurityHeadersConfig: Match.objectLike({
          FrameOptions: { FrameOption: 'DENY', Override: true },
        }),
      }),
    });
  });

  it('予算アラートを作成する', () => {
    template.resourceCountIs('AWS::Budgets::Budget', 1);
  });
});
