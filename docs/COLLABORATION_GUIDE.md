# AquaAI 业务端与 AI 后端合作指引

## 1. 合作目标

本指引面向另一位 AI 后端开发者，分别说明：

- **目的 1**：开始设计并开发 AI 后端，理解双方职责、通信和配合方式。
- **目的 2A**：使用本地 Mock 进行通信、权限和联调测试。
- **目的 2B**：使用真实接口进行端到端测试、部署和恢复验证。

当前 Git 基线为 `a0f82d2`。业务骨架、契约、测试和 ARM64 构建验证已完成，共 40 项测试通过。

## 2. 双方职责

### 业务端已经提供

- 官网、管理首页和 Open WebUI 前后端整合。
- 用户、用户组、会话归属和开发者权限。
- 身份内省真实接口、用户业务 API 和用户业务数据库。
- Open WebUI 原生 API Key 配置入口。
- 原始档案目录、用户侧备份和业务测试。
- 身份、聊天、ID 关联契约初稿及本地 Mock。
- Windows + WSL2 + Docker 开发环境及 ARM64 构建验证。

### AI 后端需要负责

- 权限映射中间层、HarnessAdapter、Harness 和模型服务。
- RAG、文件处理、引用、内容安全、AI 日志和原生用量接口。
- 统一维护身份、聊天、ID 关联契约及参考 Mock。
- 提供聊天真实接口，调用业务端身份内省并计算 KnowledgeScope。
- Harness、模型及 AI 侧部署和备份。

业务端不提供模型格式、推理运行时或模型内部部署说明，AI 后端也不需要这些信息来完成联调。

## 3. 目的 1：开始 AI 后端设计开发

### 当前即可开始，不需要先开发业务模块。

### 必读顺序

1. `docs/HANDOFF.md`：当前状态、未决事项和验收标准。
2. `docs/FORK_TASKS.md`：模块边界、允许和禁止修改的内容。
3. `docs/architecture/system-architecture.md`：架构、权限和核心数据流。
4. `docs/ai-backend-integration.md`：身份、聊天、ID 关联和联调方式。
5. `docs/api/README.md`：契约目录及验证方法。
6. `AGENTS.md`：工程规范、目录所有权和开发约束。

### 需要重点使用的材料

| 目的 | 文件 |
|---|---|
| 身份内省 | `docs/api/identity-openapi.yaml`、`docs/api/examples/identity-request.json`、`docs/api/examples/identity-response.json` |
| 聊天与 SSE | `docs/api/chat-contract.md`、`docs/api/examples/chat-request.json`、`docs/api/examples/chat-stream.txt` |
| ID 关联 | `docs/api/id-correlation.yaml` |
| 错误格式 | `docs/api/errors.yaml`、`docs/api/examples/error.json` |
| 用户业务接口 | `docs/api/user-business-openapi.yaml` |
| 真实接口切换 | `docs/integration-runbook.md` |
| Open WebUI 配置 | `docs/openwebui-setup.md` |
| 双方确认事项 | `docs/ai-backend-review.md` |
| 测试场景 | `docs/test-matrix.md` |

### AI 后端需要确认并交付

1. 身份、聊天和 ID 关联契约的确认版本及差异。
2. 聊天真实接口、参考 Mock、认证、SSE 和错误终态。
3. 权限映射方式，确保权限在 Harness 检索前生效。
4. 引用 `aqua_citations` 与 Harness 原生结果的映射。
5. requestId、Open WebUI 会话 ID、Harness 会话/执行 ID 的关联方式。
6. Harness 原生用量 API、Token/执行字段、凭据和 VPN/IP 白名单要求。
7. 内部服务认证方式、开发凭据和健康检查。

## 4. 目的 2A：Mock 联调

### 当前即可开始，不需要等待真实 AI 后端。

### 启动方式

在 Ubuntu 24.04 的项目根目录执行：

```bash
docker compose up -d --build
```

主要地址：

- 官网：`http://localhost:8081`
- Open WebUI：`http://localhost:8080`
- 用户业务健康检查：`http://localhost:9100/internal/health`
- 用户业务就绪检查：`http://localhost:9100/internal/ready`
- Mock：`http://localhost:9000/internal/health`
- 原始档案：`http://localhost:8081/archive/`

### 联调材料

| 用途 | 内容 |
|---|---|
| 本地 Mock | `mock/main.py` |
| 契约测试 | `tests/contract/test_mock_api.py` |
| 骨架端到端测试 | `tests/e2e/test_skeleton.py` |
| 用户业务单元测试 | `user-service/tests/test_api.py` |
| 前端测试 | `frontend/src/App.test.tsx` |
| 统一验证 | `scripts/verify.sh` |
| 联调排障 | `docs/integration-runbook.md` |
| 测试矩阵 | `docs/test-matrix.md` |

### Mock 用户

- `user-super`：超管。
- `user-management`：管理层。
- `user-business`：业务用户。
- `user-guest`：游客。
- `user-pending`：未激活用户。
- `user-disabled`：停用用户。
- `user-multi-group`：多业务用户组异常。

Mock 内部 Token：`dev-internal-token`，仅用于本地开发，禁止用于生产。

### 验证命令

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

### 目的 2A 验收点

- AI 后端可以调用身份内省并获得正确用户组。
- Pending、停用、未知和多用户组用户被拒绝。
- Mock 聊天包含回答、引用、Token 和 ID 关联。
- SSE 包含 chunk、引用和 `[DONE]`。
- 双方能够通过 requestId 对照日志。

## 5. 目的 2B：真实端到端联调

### 开始真实联调前需要四项准备

#### 1. Open WebUI 真实身份接入

业务端需要创建真实用户组和服务账号，确认用户查询接口和最小管理凭据，并配置：

```dotenv
IDENTITY_PROVIDER=openwebui
AUTH_MODE=openwebui
OPENWEBUI_BASE_URL=http://openwebui:8080
OPENWEBUI_ADMIN_API_KEY=<最小可用管理凭据>
OPENWEBUI_GROUP_SUPER=super
OPENWEBUI_GROUP_MANAGEMENT=management
OPENWEBUI_GROUP_BUSINESS=business
OPENWEBUI_GROUP_GUEST=guest
```

详细配置见 `docs/openwebui-setup.md`。

#### 2. AI 聊天真实接口

AI 后端提供：

- 真实聊天地址、认证和健康检查。
- 流式和非流式回答。
- 引用、错误和最终状态。
- 权限映射和真实知识范围。

详细约定见 `docs/api/chat-contract.md`。

#### 3. Harness 原生用量接口

AI 后端确认：

- 原生 Token、执行时间和会话/执行 ID 字段。
- 外部平台直接拉取方式。
- 最小原生凭据。
- VPN/IP 白名单和 Nginx 路径限制。

#### 4. 集成环境与测试资料

- 双方接口地址、内部服务凭据和受控网络。
- 通用、业务、内部三级知识文档。
- 四角色测试用户和独立外部集成服务账号。
- 文件问答样本、复杂 Excel/PDF 和异常文件。
- 分侧备份、恢复目录和整体恢复测试数据。

### 真实联调顺序

1. 先执行目的 2A，确认 Mock 场景全部通过。
2. 业务端将身份内省真实地址提供给 AI 后端。
3. AI 后端将 `AI_CHAT_BASE_URL` 切换为真实聊天接口。
4. 执行四角色与三级知识权限测试。
5. 执行文件、引用、真实 API 和 Harness 原生用量直拉测试。
6. 使用相同 requestId 对照双方日志。
7. 在 Mac 上验证同一业务代码的 ARM64、环境配置和接口联通。
8. 完成分侧备份和整体恢复验证。

## 6. 共享契约变更规则

- AI 后端先更新契约、样例和参考 Mock，再通知业务端。
- 优先增加可选字段，不删除或改变已有字段语义。
- 破坏性变更需要双方评审、版本升级和迁移说明。
- 任一方不得直接修改对方真实实现。
- Mock 与真实接口必须使用同一份契约，不能维护两套字段。
- 未通过契约测试的真实接口不能替换当前联调 Mock。

## 7. 本包使用建议

本包包含业务源码、契约、Mock、启动配置、测试和文档，不包含：

- 真实密钥、密码或生产配置。
- `.git` 元数据。
- `node_modules`、`dist`、构建缓存和运行时档案。
- 模型、Harness 或推理实现。

首次合作建议从 `docs/HANDOFF.md` 和本指引开始，再按目的分别阅读对应材料。
