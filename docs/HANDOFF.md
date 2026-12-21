# AquaAI Business 项目交接

## 1. 项目状态

当前业务骨架、契约、测试和 ARM64 构建验证已完成。本文是新对话的首要交接文档，不依赖任何历史对话记录。

- Git 基线：`7ced22e`（`feat: add AquaAI business skeleton and verification`）。
- 契约版本：`0.1.0-draft`，另一位 AI 后端开发者确认前不得视为冻结。
- Open WebUI 镜像：`ghcr.io/open-webui/open-webui@sha256:f910de1a833329094ae470cf4dafadebd11dbc597e18a40023e6dc1ae551edd6`。
- 当前未创建实际模块 Fork，`docs/FORK_TASKS.md` 仍为 Draft。

## 2. 项目目标与非目标

### 已实现目标

- 官网、开发者入口和业务管理首页。
- Open WebUI 容器及原生 API Key 配置入口。
- FastAPI 用户业务 API、bootstrap、admin bootstrap 和身份内省真实接口。
- PostgreSQL 用户业务数据库及就绪检查。
- Nginx 统一入口。
- 原始档案本地目录和只读访问。
- 身份、聊天、ID 关联契约及本地 Mock。
- Windows + WSL2 + Docker 开发、测试和 ARM64 构建验证。

### 非目标

- 不实现另一位开发者的 AI 后端、Harness、模型、检索或推理逻辑。
- 不实现真实用量统计、定时推送、独立 API 网关或自研内容审核。
- 不实现公开注册、多模型、会话分享、复杂审计后台和 Kubernetes。
- 不维护 Windows 与 Mac 两套业务实现。
- 不在前端处理权限、知识过滤、文件解析、引用推理或真实 Key 签发。

## 3. 架构与双方职责

### 主代理与业务端

- 官网、管理后台和 Open WebUI 前后端整合。
- 用户、用户组、会话归属和开发者权限。
- 身份内省接口、用户业务 API 和用户业务数据库。
- Open WebUI 原生 API Key、外部调用配置和验证。
- 原始档案目录、用户侧备份、前端构建、单元测试、契约测试和端到端测试。
- Windows + WSL2 业务开发和 Mac 上同一业务代码的 ARM64、配置和接口联通验证。

### 另一位 AI 后端开发者

- 权限映射中间层、HarnessAdapter、Harness 和模型服务。
- RAG、文件处理、引用、内容安全、AI 日志和原生用量接口。
- 统一维护身份、聊天、ID 关联契约及参考 Mock。
- 提供聊天真实接口并调用业务端身份内省接口计算 KnowledgeScope。
- Harness、模型及 AI 侧备份和验证。

## 4. 目录所有权

```text
frontend/          官网、管理后台和 Open WebUI 前端整合
openwebui/         Open WebUI 配置、用户组和会话归属
user-service/      用户业务 API、身份内省和用户业务数据库
mock/              本地契约 Mock
contracts/         契约测试固定数据
docs/              需求、架构、API、测试与交接文档
deploy/user-side/  用户侧部署、Nginx 和备份
deploy/shared/     共享部署与联调
scripts/           验证脚本
tests/             业务、契约及端到端测试
```

禁止新增模型服务目录或在业务目录实现 AI 后端。

## 5. Windows + WSL2 启动

在 Ubuntu 24.04 的项目目录执行：

```bash
docker compose up -d --build
```

主要入口：

- 官网：`http://localhost:8081`
- Open WebUI：`http://localhost:8080`
- 用户业务健康检查：`http://localhost:9100/internal/health`
- 用户业务就绪检查：`http://localhost:9100/internal/ready`
- Mock：`http://localhost:9000/internal/health`
- 原始档案：`http://localhost:8081/archive/`

开发默认使用 Mock 身份和 Mock 聊天，不包含真实 AI 后端。

## 6. 验证命令

全量验证：

```bash
bash scripts/verify.sh
```

分别执行：

```bash
docker compose run --build --rm user-service-tests
docker compose run --build --rm contract-tests
docker compose run --build --rm skeleton-tests
docker run --rm -v "$PWD/frontend:/app" -w /app node:22-alpine sh -c "npm ci && npm test"
```

ARM64 构建验证：

```bash
bash scripts/verify-arm64.sh
```

停止服务：

```bash
docker compose down
```

## 7. 当前验证结果

| 验证项 | 结果 |
|---|---:|
| 用户业务单元测试 | 10 项通过 |
| 契约测试 | 17 项通过 |
| 骨架端到端测试 | 11 项通过 |
| 前端测试 | 2 项通过 |
| 合计 | 40 项通过 |
| 用户业务 ARM64 镜像 | 构建成功 |
| 前端 ARM64 镜像 | 构建成功 |
| 契约测试 ARM64 镜像 | 构建成功 |
| 端到端测试 ARM64 镜像 | 构建成功 |
| npm 依赖审计 | 0 漏洞 |

另外已在真实浏览器中验证官网及开发者管理后台入口。

## 8. 未决事项

1. **Open WebUI 真实身份接入**：确认当前版本的用户查询接口、组 ID、最小凭据及生产 `IDENTITY_PROVIDER=openwebui` 配置。
2. **Harness 选型**：由另一位开发者在 RAGFlow 与 Dify 之间确定，并验证权限、文件、引用、内容安全和原生插件。
3. **真实聊天接口**：确认地址、认证、SSE、错误终态、引用和 Mock/真实切换。
4. **Harness 原生用量接口**：确认 Token/执行字段、外部平台拉取方式、凭据和 VPN/IP 白名单。
5. **生产安全**：设置真实用户、管理员和内部服务凭据，禁止沿用开发默认值。
6. **Fork 边界**：评审并冻结 `docs/FORK_TASKS.md` 后再创建实际模块对话。

## 9. 新对话只读验收

新对话开始前必须只读：

- `AGENTS.md`
- `docs/HANDOFF.md`
- `docs/FORK_TASKS.md`
- `docs/architecture/system-architecture.md`
- `docs/api/README.md`
- `compose.yaml`

新对话应能回答：

1. 当前已完成哪些功能？
2. 本任务的目标、非目标和依赖是什么？
3. 哪些功能禁止实现？
4. 允许修改哪些目录，哪些共享契约不得修改？
5. 将运行哪些验证命令？

理解确认后，才允许进入具体模块开发。

## 10. 当前验收标准

- 所有现有测试保持通过。
- 不破坏 Mock 与真实接口契约。
- 权限、身份和 ID 关联逻辑不得绕过业务后端。
- 不引入重复 AI 能力或非必要组件。
- Windows/WSL2 与 Mac 使用同一业务代码和 Dockerfile。
- 未决事项未确认前，不将 Mock 行为描述为真实 AI 能力。
