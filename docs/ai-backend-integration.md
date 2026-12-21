# 水产 AI MVP：AI 后端通信与联调说明

## 1. 文档目的

本文交给另一位 AI 后端开发者，说明业务端与 AI 集成侧的职责边界、通信方式、契约交付物和联调顺序。

主代理只负责业务端自动化开发，不实现、不修改也不验证 AI 后端内部的模型、推理或 Harness 实现。

## 2. 双方职责

### 2.1 主代理负责：全部用户业务侧

- 官网、管理首页和 Open WebUI 前后端整合。
- 用户、用户组、会话归属和开发者权限。
- 用户业务 API、bootstrap、admin bootstrap 和用户业务数据库。
- 身份内省真实接口：`POST /internal/v1/identity/introspect`。
- Open WebUI 原生 API Key、外部服务账号和端点限制配置。
- 原始档案 Bucket、线下台账和用户侧备份。
- 前端构建、业务单元测试、契约测试和业务端到端测试。
- Windows + WSL2 + Docker 本地业务开发，以及 Mac 上同一业务代码的 ARM64、环境配置和接口联通验证。

### 2.2 另一位开发者负责：AI 集成侧

- 权限映射中间层、HarnessAdapter、Harness 和模型服务。
- RAG、文件处理、引用、内容安全、AI 日志和原生用量接口。
- 统一维护身份、聊天、ID 关联三类契约及参考 Mock。
- 提供聊天真实接口：`POST /v1/chat/completions`。
- 调用业务端身份内省接口并计算 `KnowledgeScope`。
- 模型服务内部部署、格式、推理运行时和模型效果验证。
- Harness、中间层、模型服务相关数据和内部文件备份。

## 3. 通信拓扑

```mermaid
flowchart LR
    Browser[浏览器] -->|Open WebUI会话| OW[Open WebUI后端<br/>业务端]
    External[外部系统] -->|Open WebUI原生API Key| OW
    Admin[管理首页] -->|/api/v1/*| UserAPI[用户业务API<br/>业务端]
    UserAPI -->|用户/用户组/开发者权限| OW

    OW -->|OpenAI兼容聊天请求| MW[权限映射中间层<br/>AI后端]
    MW -->|POST /internal/v1/identity/introspect| UserAPI
    MW --> HA[HarnessAdapter<br/>AI后端]
    HA --> H[Harness<br/>AI后端]
    H --> MS[模型服务<br/>AI后端内部黑盒]
    Usage[外部用量平台] -->|VPN/IP白名单<br/>Harness原生用量API| H
```

关键方向：

- 业务端不直接调用模型服务，只调用 AI 后端提供的聊天契约。
- AI 后端不直接读取业务数据库，只通过身份内省接口获得可信身份。
- 浏览器和外部调用方不能自行声明业务角色或 `KnowledgeScope`。
- Harness 原生管理 Key、模型密钥和内部服务凭据不能进入前端。

## 4. 三类共享契约

### 4.1 身份契约

AI 后端维护契约和参考 Mock，业务端实现真实接口。

#### 接口

```http
POST /internal/v1/identity/introspect
Content-Type: application/json
Authorization: Bearer <AI_INTERNAL_SERVICE_TOKEN>
X-Request-Id: <requestId>
```

#### 请求示例

```json
{
  "userId": "owui-user-123",
  "openwebuiChatId": "chat-456",
  "requestId": "01J..."
}
```

#### 成功响应

```json
{
  "userId": "owui-user-123",
  "systemRole": "user",
  "businessGroup": "business",
  "active": true,
  "requestId": "01J..."
}
```

#### 规则

- 接口仅允许 AI 中间层通过内网和内部服务凭据调用。
- 业务端从 Open WebUI 实时核对用户状态和用户组，不信任请求中的角色字段。
- Pending、停用、归档或无效用户返回拒绝，不返回可检索身份。
- 多业务用户组属于配置异常，按架构约定拒绝并记录日志。
- 身份接口失败时，AI 后端默认拒绝问答，不使用缓存身份长期放行。

### 4.2 聊天契约

AI 后端提供 OpenAI 兼容接口：

```http
POST /v1/chat/completions
Content-Type: application/json
X-Request-Id: <requestId>
```

```json
{
  "model": "aquaculture-default",
  "stream": true,
  "messages": [
    {"role": "user", "content": "虾出现红体怎么办？"}
  ]
}
```

要求：

- 支持 OpenAI 兼容的流式和非流式响应。
- 用户角色不能通过 `messages`、模型名或自定义字段指定。
- AI 中间层完成身份内省后，将 `UserContext` 映射为 `KnowledgeScope`。
- 引用最小字段为 `documentId`、`documentName`、`snippet`，`position` 和 `score` 可选。
- SSE 必须有明确完成、取消和错误终态，心跳与错误格式由聊天契约固定。
- 业务端只展示结果，不实现检索、内容安全或模型推理逻辑。

### 4.3 ID 关联契约

双方日志至少保留：

| 字段 | 责任方 | 用途 |
|---|---|---|
| `requestId` | 首接服务生成，双方透传 | 跨组件定位同一次请求 |
| `openwebuiUserId` | 业务端 | 用户关联 |
| `openwebuiChatId` | 业务端 | 用户会话关联 |
| `harnessConversationId` | AI 后端 | Harness 会话关联，可为空 |
| `harnessExecutionId` | AI 后端 | Harness 执行关联，可为空 |

业务端不保存 Harness 全量执行记录，AI 后端不复制 Open WebUI 完整用户和会话数据。

## 5. Mock 与真实接口

### 5.1 AI 后端提供

- 三类契约版本和变更记录。
- 身份、聊天、ID 关联参考 Mock 和样例。
- 聊天真实接口地址、健康检查和就绪检查。
- 内部服务认证方式及开发凭据。
- Harness 原生用量接口文档和请求示例。
- 测试所需的 AI 侧错误、引用和流式响应样例。

### 5.2 业务端实现

- 用户业务真实 API。
- 身份内省真实接口及健康检查。
- Open WebUI 测试用户、用户组和外部集成服务账号。
- 用户业务数据库、原始档案和分侧备份。
- 业务侧单元测试、契约测试和端到端测试。

## 6. 环境配置

业务端在 Windows + WSL2 + Docker 中使用环境变量切换 Mock 和真实接口：

```dotenv
OPENWEBUI_BASE_URL=http://localhost:8080
AI_CHAT_BASE_URL=http://localhost:9000
USER_IDENTITY_BASE_URL=http://localhost:9100
AI_INTERNAL_SERVICE_TOKEN=replace-with-development-secret
REQUEST_ID_HEADER=X-Request-Id
```

- `AI_CHAT_BASE_URL`：业务端调用 AI 后端聊天接口的地址。
- `USER_IDENTITY_BASE_URL`：AI 后端调用业务端身份内省接口的地址。
- 真实密钥只保存在部署环境，不提交仓库。
- Windows、集成环境和 Mac 使用同一份业务代码，仅替换配置。

## 7. 联调顺序

1. AI 后端提供三类契约、参考 Mock、样例和版本号。
2. 业务端在 Windows + WSL2 + Docker 启动 Open WebUI、用户业务服务和 Mock。
3. 双方分别完成各自单元测试和契约测试，不等待对方全部完成。
4. 业务端身份内省真实接口通过后，AI 后端将 `USER_IDENTITY_BASE_URL` 指向该接口。
5. AI 后端聊天真实接口通过后，业务端将 `AI_CHAT_BASE_URL` 指向真实地址。
6. 使用共享集成环境或受控 VPN/Tailscale 联调，不将开发接口暴露公网。
7. 按四角色验证聊天、身份、知识权限、文件、引用、真实 API 和用量直拉。
8. 使用同一 `requestId` 对照 Open WebUI、用户业务 API、AI 中间层和 Harness 日志。
9. 真实接口替换 Mock 后重新运行全部契约测试。
10. Mac 部署时仅验证同一业务镜像的 ARM64、环境地址、业务容器和接口联通；模型内部验证由 AI 后端独立完成。

## 8. 联调测试矩阵

| 场景 | 业务端负责 | AI 后端负责 |
|---|---|---|
| 登录与用户组 | 用户状态、用户组和会话归属正确 | 使用身份内省结果，不读取业务数据库 |
| 身份内省 | 返回实时可信身份，拒绝无效用户 | 调用失败默认拒绝，计算 KnowledgeScope |
| 聊天与 SSE | Open WebUI 正确展示流式、错误和终态 | 提供真实聊天、Harness 编排和模型 API |
| 知识权限 | 提供四角色测试账号 | 验证三级知识召回和引用不越权 |
| 文件 | 验证用户和会话归属展示 | 验证 Harness 文件处理、归属和清理 |
| 外部 API | 配置原生 Key、服务账号和端点限制 | 提供聊天及权限支持 |
| 用量直拉 | 配合外部平台账号和网络验证 | 提供原生用量接口、字段和访问限制 |
| 日志排障 | 记录业务 requestId 和用户/会话 ID | 记录 requestId 和 Harness 执行 ID |
| 恢复测试 | 恢复 Open WebUI、用户数据和原始档案 | 恢复 Harness、中间层和 AI 侧数据 |

## 9. 契约变更规则

- AI 后端先更新三类契约、样例和参考 Mock，再通知业务端。
- 优先增加可选字段，不删除或改变已有字段语义。
- 破坏性变更需要双方评审、版本升级和迁移说明。
- 任一侧不得直接修改对方真实实现。
- Mock 与真实接口必须使用同一份契约，不能手工维护两套字段。
- 未通过契约测试的真实接口不能替换当前联调 Mock。

## 10. 业务端不需要的信息

业务端不需要了解或接入：

- 模型权重、模型格式、量化方式和推理运行时。
- Mac B 的模型内部部署过程。
- Harness 内部检索实现、切片逻辑或模型提示词细节。
- 模型服务的 GPU/内存调优和内部效果验证。

业务端只需要稳定的身份、聊天、ID 关联契约，以及可测试的 Mock 和真实接口。
