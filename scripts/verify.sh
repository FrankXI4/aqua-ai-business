#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -f .env || ! -f deploy/ragflow/.env ]]; then
  echo "Create .env and deploy/ragflow/.env from their .env.example files first." >&2
  exit 1
fi

docker compose config --quiet
docker compose up -d --build
docker compose run --build --rm skeleton-tests
docker run --rm -v "$PWD/frontend:/app" -w /app node:22-alpine sh -c "npm ci && npm test && npm run build"
