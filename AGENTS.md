# AGENTS.md

## Scope

This repository contains only the user-business side of AquaAI MVP. Do not implement the other developer's AI backend, Harness, model service, RAG engine, inference runtime, or AI usage aggregation.

## Ownership

- `frontend/`: portal, admin UI, Open WebUI frontend integration.
- `openwebui/`: Open WebUI configuration, groups, session ownership.
- `user-service/`: user-business API, identity introspection, business database.
- `mock/`: contract mocks for local development only.
- `contracts/`: shared fixtures and contract artifacts.
- `docs/`: requirements, architecture, API and integration documents.
- `deploy/user-side/`: business deployment and backups.
- `deploy/shared/`: shared networking and integration deployment.
- `tests/`: business, contract and end-to-end tests.

Do not add model-service directories or AI backend implementations.

## Development environment

Use Ubuntu 24.04 under WSL2 for dependency installation, Git, Docker and tests. The Windows editor may access the same source tree. Keep one implementation for WSL2 and Mac ARM64.

Example command form from the Windows host:

```bash
wsl.exe -d Ubuntu-24.04 -- bash -lc "cd /mnt/d/Dev\ projects/aqua-ai-business && docker compose version"
```

## Required practices

- Use Docker Compose for integration and end-to-end tests.
- Keep OpenAPI contracts and reference mocks aligned.
- Do not place secrets in source files. Commit only `.env.example`.
- Do not implement permissions, retrieval, file parsing or citation logic in browser code.
- Keep the AI chat endpoint configurable through `AI_CHAT_BASE_URL`.
- Keep the identity introspection endpoint configurable through `USER_IDENTITY_BASE_URL`.
- Do not change shared contracts without updating examples and contract tests.
- Run the relevant build and tests after each change and report the commands and results.

## Handoff and module forks

- Start with `docs/HANDOFF.md` for current state, versions, validation and unresolved items.
- Follow the relevant work package in `docs/FORK_TASKS.md` and do not modify directories outside that package.
- New conversations must first complete read-only acceptance and confirm boundaries before editing code.

## Approval gates

Development proceeds in reviewed stages: environment and initialization, contracts and mocks, minimal business skeleton, tests and integration readiness, final verification before module forks. Do not advance beyond the current approved stage.
