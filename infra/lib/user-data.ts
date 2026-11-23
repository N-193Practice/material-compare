import * as ec2 from 'aws-cdk-lib/aws-ec2';

interface UserDataParams {
  region: string;
  repositoryUri: string;
  secretArn: string;
}

/**
 * EC2 初回起動時のセットアップ。
 * - Docker / Docker Compose をインストール
 * - /opt/app/compose.yml（API + MySQL）と /opt/app/deploy.sh を配置
 * アプリの起動は CD（GitHub Actions → SSM Run Command）で deploy.sh を実行して行う。
 * 2回目以降の起動では restart: unless-stopped によりコンテナが自動で立ち上がる。
 */
export function buildUserData({ region, repositoryUri, secretArn }: UserDataParams): ec2.UserData {
  const userData = ec2.UserData.forLinux();
  userData.addCommands(
    'set -euxo pipefail',
    'dnf install -y docker',
    'systemctl enable --now docker',
    'mkdir -p /usr/local/lib/docker/cli-plugins',
    'curl -fsSL https://github.com/docker/compose/releases/latest/download/docker-compose-linux-aarch64 -o /usr/local/lib/docker/cli-plugins/docker-compose',
    'chmod +x /usr/local/lib/docker/cli-plugins/docker-compose',
    'mkdir -p /opt/app',

    `cat > /opt/app/compose.yml <<'COMPOSE'
services:
  db:
    image: mysql:8.4
    restart: unless-stopped
    environment:
      MYSQL_DATABASE: material_compare
      MYSQL_USER: app
      MYSQL_PASSWORD: \${DB_PASSWORD}
      MYSQL_ROOT_PASSWORD: \${DB_ROOT_PASSWORD}
    # t4g.small (2GB) に収まるようメモリを抑える
    command: ["--innodb-buffer-pool-size=128M", "--performance-schema=OFF"]
    volumes:
      - db-data:/var/lib/mysql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 5s
      retries: 30
  api:
    image: \${API_IMAGE}
    restart: unless-stopped
    environment:
      DB_URL: jdbc:mysql://db:3306/material_compare
      DB_USERNAME: app
      DB_PASSWORD: \${DB_PASSWORD}
      JAVA_TOOL_OPTIONS: -XX:MaxRAMPercentage=50
    ports:
      - "8080:8080"
    depends_on:
      db:
        condition: service_healthy
volumes:
  db-data:
COMPOSE`,

    `cat > /opt/app/deploy.sh <<'DEPLOY'
#!/bin/bash
# 使い方: deploy.sh <イメージタグ>   （GitHub Actions から SSM 経由で実行される）
set -euo pipefail
cd /opt/app
REGION="${region}"
REPO="${repositoryUri}"
SECRET_ID="${secretArn}"
TAG="\${1:-latest}"

aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "\${REPO%%/*}"

umask 077
[ -f .db_root_password ] || openssl rand -hex 24 > .db_root_password
DB_PASSWORD=$(aws secretsmanager get-secret-value --region "$REGION" --secret-id "$SECRET_ID" --query SecretString --output text)
cat > .env <<ENV
API_IMAGE=\${REPO}:\${TAG}
DB_PASSWORD=\${DB_PASSWORD}
DB_ROOT_PASSWORD=$(cat .db_root_password)
ENV

docker compose pull api
docker compose up -d
docker image prune -f
DEPLOY`,
    'chmod 700 /opt/app/deploy.sh',
  );
  return userData;
}
