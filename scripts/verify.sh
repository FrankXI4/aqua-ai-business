#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose config --quiet
docker compose run --build --rm user-service-tests
docker compose run --build --rm contract-tests
docker compose run --build --rm skeleton-tests
docker run --rm -v "$PWD/frontend:/app" -w /app node:22-alpine sh -c "npm ci && npm test"
