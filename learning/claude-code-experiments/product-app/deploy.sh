#!/bin/bash
# Run this from the other laptop after: git pull
# Prerequisites: aws cli, docker, cdk cli, python with uv

set -e

REGION=${AWS_REGION:-us-east-1}
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
ECR_URI="$ACCOUNT.dkr.ecr.$REGION.amazonaws.com/product-app"

echo "==> Installing CDK dependencies"
cd cdk
uv venv .venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt

echo "==> Bootstrapping CDK (safe to run multiple times)"
cdk bootstrap aws://$ACCOUNT/$REGION \
  -c account=$ACCOUNT \
  -c region=$REGION

echo "==> Deploying infra (DynamoDB + ECR + App Runner)"
cdk deploy \
  -c account=$ACCOUNT \
  -c region=$REGION \
  --require-approval never

cd ..

echo "==> Logging in to ECR"
aws ecr get-login-password --region $REGION \
  | docker login --username AWS --password-stdin "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com"

echo "==> Building and pushing Docker image"
docker build --platform linux/amd64 -t product-app .
docker tag product-app:latest "$ECR_URI:latest"
docker push "$ECR_URI:latest"

echo "==> Done. App Runner will deploy the new image automatically."
echo "    Check the AppURL output above for your app URL."
