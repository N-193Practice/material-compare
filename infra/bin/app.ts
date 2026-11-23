#!/usr/bin/env node
import * as cdk from 'aws-cdk-lib';
import { MaterialCompareStack } from '../lib/material-compare-stack';

const app = new cdk.App();

const githubRepo = app.node.tryGetContext('githubRepo');
if (!githubRepo) {
  throw new Error('githubRepo を指定してください: npx cdk deploy -c githubRepo=<owner>/<repo>');
}

new MaterialCompareStack(app, 'MaterialCompareStack', {
  env: { account: process.env.CDK_DEFAULT_ACCOUNT, region: 'ap-northeast-1' },
  githubRepo,
  githubOidcProviderArn: app.node.tryGetContext('githubOidcProviderArn'),
  cloudFrontPrefixListId: app.node.tryGetContext('cloudFrontPrefixListId'),
  alertEmail: app.node.tryGetContext('alertEmail'),
});

cdk.Tags.of(app).add('Project', 'material-compare');
