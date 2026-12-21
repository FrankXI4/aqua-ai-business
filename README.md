# AquaAI Business

水产 AI MVP 的用户业务端项目。本仓库只包含官网、管理后台、Open WebUI 整合、用户业务服务、身份内省、用户业务数据库、原始档案及业务测试，不包含另一位开发者的 AI 后端、Harness 或模型服务实现。

## 技术基线

- Windows + WSL2 + Docker Compose
- FastAPI + PostgreSQL
- React + TypeScript + Vite
- Open WebUI
- OpenAPI、参考 Mock、Pytest、Vitest/Playwright

## 目录

```text
frontend/          官网、管理后台及 Open WebUI 前端整合
openwebui/         Open WebUI 配置、用户组及会话归属
user-service/      用户业务 API、身份内省和用户业务数据库
mock/              本地契约 Mock
contracts/         契约测试固定数据
docs/              需求、架构、API 和联调文档
deploy/            用户侧与共享部署配置
tests/             业务、契约及端到端测试
```

## 文档

新对话请先阅读 `docs/HANDOFF.md` 和 `docs/FORK_TASKS.md`。

- `docs/HANDOFF.md`
- `docs/FORK_TASKS.md`
- `docs/requirements/mvp-functional-list.md`
- `docs/architecture/system-architecture.md`
- `docs/ai-backend-integration.md`
- `docs/openwebui-setup.md`
- `docs/integration-runbook.md`
- `docs/test-matrix.md`
- `docs/ai-backend-review.md`
- `docs/raw-archive.md`

## 开发约束

- 业务代码保持 Windows/WSL2 与 Mac ARM64 共用，不维护平台专用实现。
- 真实密钥只放在本地 `.env`，仓库只提交 `.env.example`。
- AI 后端仅通过契约接入，不在本仓库实现模型或 Harness。
- 前端不承担权限计算、知识过滤、文件解析、引用推理或真实 Key 签发。
- 每阶段完成构建和对应测试后，再进入下一阶段。

## 本地启动

在 Ubuntu 24.04（WSL2）的项目目录执行：

```bash
docker compose up -d --build
```

主要入口：

- 官网：`http://localhost:8081/`
- Open WebUI：`http://localhost:8080/`
- 用户业务 API：`http://localhost:9100/internal/health`
- Mock：`http://localhost:9000/internal/health`
- 原始档案只读入口：`http://localhost:8081/archive/`（文件位于 `data/raw-archive`）

开发默认使用 Mock 身份和 Mock 聊天，不包含真实 AI 后端。

## 验证

```bash
bash scripts/verify.sh
```

也可以分别执行：

```bash
docker compose run --build --rm user-service-tests
docker compose run --build --rm contract-tests
docker compose run --build --rm skeleton-tests
```

前端测试：

```bash
docker run --rm -v "$PWD/frontend:/app" -w /app node:22-alpine sh -c "npm ci && npm test"
```

停止服务：

```bash
docker compose down
```

## ARM64 构建验证

```bash
bash scripts/verify-arm64.sh
```

该脚本使用同一批 Dockerfile 构建 `linux/arm64` 镜像，不维护 Mac 专用业务实现。
