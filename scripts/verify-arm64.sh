#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker buildx build --platform linux/arm64 --load -t aqua-business-user-service:arm64 -f user-service/Dockerfile .
docker buildx build --platform linux/arm64 --load -t aqua-business-frontend:arm64 ./frontend
docker buildx build --platform linux/arm64 --load -t aqua-business-contract-tests:arm64 -f tests/contract/Dockerfile .
docker buildx build --platform linux/arm64 --load -t aqua-business-e2e-tests:arm64 -f tests/e2e/Dockerfile .
