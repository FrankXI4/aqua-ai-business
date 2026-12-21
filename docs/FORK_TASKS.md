# AquaAI 模块 Fork 工作包（Draft）

状态：Draft，待任务边界最终确认后冻结。本文只描述工作包，不代表已创建实际 Fork。

## 1. 全局规则

### 必读文档

- `AGENTS.md`
- `docs/HANDOFF.md`
- `docs/FORK_TASKS.md`
- `docs/architecture/system-architecture.md`
- `docs/api/README.md`
- `compose.yaml`

### 共享约束

- 主对话负责架构决策、共享契约变更和最终联调。
- 任何 Fork 不得实现另一位开发者的 AI 后端、Harness、模型、检索或推理逻辑。
- 共享契约变更必须先评审并同步示例、Mock 和契约测试，不允许单模块直接修改。
- 新对话先只读验收，确认理解后再开发。
- 串行开发可共用工作目录；并行开发必须使用不同分支或 Worktree。
- 每项工作必须保留测试证据，不以代码生成量作为完成标准。

## 2. Fork A：业务前端

### 目标

- 完善官网、Open WebUI 前端整合、业务管理后台和原生 API 使用入口。
- 保持轻前端，页面只负责展示和交互。

### 非目标

- 不开发用户业务后端、权限计算、知识过滤、文件解析、引用处理或真实 Key 签发。
- 不修改共享契约、用户业务数据库或 AI 后端。

### 允许修改

- `frontend/`
- `openwebui/` 中前端展示和原生配置说明。

### 禁止修改

- `user-service/`
- `mock/`
- `deploy/`
- `docs/api/`、`docs/architecture/` 和其他共享契约。
- 另一位开发者的所有 AI 后端目录。

### 依赖

- 用户业务后端提供 `/api/v1/bootstrap` 和 `/api/v1/admin/bootstrap`。
- AI 后端聊天契约和引用格式。

### 必做验证

```bash
docker run --rm -v "$PWD/frontend:/app" -w /app node:22-alpine sh -c "npm ci && npm test"
docker compose run --build --rm skeleton-tests
```

### 完成标准

- 官网和开发者入口可用，管理控制台链接正确。
- 非超管不会获得管理入口。
- 页面不包含服务端密钥或业务数据逻辑。
- 前端构建和测试通过，相关端到端场景通过。

## 3. Fork B：用户业务后端

### 目标

- 完善用户组、会话归属、身份内省、用户业务 API、数据库和原始档案。
- 实现并验证 Open WebUI 真实身份接入。

### 非目标

- 不实现模型、Harness、检索、推理、内容安全或 AI 用量统计。
- 不开发前端业务页面，不修改共享聊天契约。

### 允许修改

- `user-service/`
- `openwebui/` 中用户、用户组和后端配置。
- `deploy/user-side/` 中用户侧配置与备份。
- `tests/user-side/` 中对应测试。

### 禁止修改

- `frontend/`
- `mock/` 和共享契约。
- 另一位开发者的所有 AI 后端目录。
- 未经评审的部署共享配置。

### 依赖

- Open WebUI 用户查询接口和组映射。
- AI 后端身份内省客户端及 KnowledgeScope 映射。

### 必做验证

```bash
docker compose run --build --rm user-service-tests
docker compose run --build --rm contract-tests
docker compose run --build --rm skeleton-tests
```

### 完成标准

- 身份内省真实接口稳定返回可信 UserContext。
- Pending、停用、未知和多业务用户组被拒绝。
- 用户只能访问自己的会话、文件和业务数据。
- 原始档案目录与 Harness 内部文件保持隔离。
- 数据库就绪检查和所有相关测试通过。

## 4. Fork C：联调与部署

### 目标

- 执行契约测试、真实接口联调、备份恢复和 Mac ARM64 验证。
- 完成两位开发者之间的通信和验收证据。

### 非目标

- 不改变业务功能，不新增非必要组件，不实现 AI 后端或推理逻辑。

### 允许修改

- `tests/`
- `deploy/`
- `docs/`
- `scripts/`

### 禁止修改

- `frontend/`、`user-service/`、`openwebui/` 的业务实现。
- 未经主对话评审的共享契约。
- 另一位开发者的所有 AI 后端目录。

### 依赖

- Fork A 的页面和入口。
- Fork B 的身份内省和用户业务接口。
- 另一位开发者的聊天真实接口、Harness 日志和用量接口。

### 必做验证

```bash
bash scripts/verify.sh
bash scripts/verify-arm64.sh
```

另需完成：

- 身份、聊天和 ID 关联的真实接口契约测试。
- 四角色与三级知识权限测试。
- 外部原生 API 调用与 Harness 原生用量直拉测试。
- 分侧备份及整体恢复测试。

### 完成标准

- 所有现有测试保持通过。
- 真实接口可通过环境配置替换 Mock，业务代码不变。
- 同一业务代码可完成 ARM64 构建和端到端验证。
- 联调问题能通过 requestId 在两侧日志中定位。

## 5. 启动验收模板

每个新对话开始时应先回答：

```text
当前已完成功能：
任务目标：
任务非目标：
允许修改的目录：
禁止实现的功能：
共享依赖：
准备运行的验证命令：
```

回答与本文一致后，再分配具体开发任务。
