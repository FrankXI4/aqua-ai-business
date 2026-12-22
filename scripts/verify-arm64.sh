#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker buildx build --platform linux/arm64 --load -t aqua-ai-2-frontend:arm64 ./frontend
docker buildx build --platform linux/arm64 --load -t aqua-ai-2-e2e-tests:arm64 -f tests/e2e/Dockerfile .
docker buildx imagetools inspect ghcr.io/open-webui/open-webui:v0.14.3
docker buildx imagetools inspect infiniflow/ragflow:v1.1.0
