# AGENTS.md

## Scope

AquaAI 2.0 uses native Open WebUI, RAGFlow and Model Context Protocol capabilities. The application path is Open WebUI → native Streamable HTTP MCP → RAGFlow. Do not add identity introspection, permission-mapping services, external Harness adapters, chat proxies, usage aggregation or another self-developed backend. The RAGFlow-side Agent HTTP→MCP extension is owned by the AI developer and must remain inside RAGFlow; do not implement it in this repository.

## Ownership

- `frontend/`: static product portal and native console links only.
- `openwebui/`: native setup guide, group/model/MCP matrix and system prompts.
- `deploy/ragflow/`: RAGFlow upstream deployment files; preserve upstream provenance.
- `deploy/user-side/`: Nginx and raw-archive deployment.
- `docs/`: requirements, architecture, setup and verification.
- `tests/` and `scripts/`: portal, native MCP and deployment verification.

Do not implement model inference, RAGFlow internals, retrieval, file parsing or citation generation in this repository.

## Development environment

Use Ubuntu 24.04 under WSL2 for Docker Compose and tests. Keep the same configuration for WSL2 and Linux/ARM64 deployment. Run commands in this 2.0 worktree, not the 1.0 directory.

```bash
wsl.exe -d Ubuntu-24.04 -- bash -lc "cd /mnt/d/Dev\ projects/aqua-ai-business-2.0 && docker compose version"
```

## Required practices

- Use Docker Compose for integration and end-to-end tests.
- Keep RAGFlow MCP on the internal Docker network; do not expose it publicly.
- Enforce data access with Open WebUI group access plus group-specific RAGFlow service accounts and dataset permissions. System prompts are not a security boundary.
- Bind each model preset to its intended MCP connector and group. Do not implement permissions, retrieval, file parsing or citation logic in browser code.
- Configure generation models through native Open WebUI model connections.
- Do not place secrets in source files. Commit only `.env.example` files.
- Keep upstream RAGFlow files aligned with the pinned release and document local changes.
- After changes, run `bash scripts/verify.sh`; run `bash scripts/verify-arm64.sh` for release verification. Record unexecuted real-user or real-model checks as unresolved rather than claiming success.

## Start here

Read `docs/HANDOFF.md`, `docs/architecture/system-architecture.md`, `docs/openwebui-setup.md` and `compose.yaml` before making changes.
