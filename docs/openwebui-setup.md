# Open WebUI + RAGFlow 原生配置手册

## 1. 前置条件

1. 已复制根目录和 `deploy/ragflow/` 的 `.env.example` 为 `.env`，并修改所有开发/生产凭据。
2. `docker compose up -d --build` 已启动。
3. RAGFlow 控制台 `http://localhost:8082/` 可访问。
4. Open WebUI `http://localhost:8080/` 可访问，首位管理员已创建。
5. 已有支持工具调用的 OpenAI 兼容生成模型，以及 Open WebUI 会话文件和 RAGFlow 知识库所需的 Embedding/Rerank 模型配置。
6. 另一位开发者已提供包含 Agent HTTP→MCP 扩展的 RAGFlow 镜像版本/digest、真实工具 schema 和 Agent/Workflow 资源授权方式；当前上游 `v1.1.0` 镜像本身不包含该扩展。

以下配置不是可选增强，而是四组权限和真实问答生效的必要步骤。

## 2. 配置 RAGFlow 知识与服务账号

### 2.1 知识库

在 RAGFlow 创建三类知识库并上传文档：

| 类型 | 示例名称 | 授权目标 |
|---|---|---|
| 通用 | `kb_general` | 四个服务账号 |
| 业务 | `kb_business` | super、management、business |
| 内部 | `kb_internal` | super、management |

文档处理完成后，用 RAGFlow 原生检索测试确认内容可用。知识库实际 ID 和资源共享方式以 `v1.1.0` 控制台为准，不在浏览器或 Prompt 中维护权限映射代码。

### 2.2 组级服务账号

创建四个专用 RAGFlow 用户：

```text
svc_owui_super
svc_owui_management
svc_owui_business
svc_owui_guest
```

为每个账号配置上表知识库和允许执行的 Agent/Workflow 资源可见性并分别创建 API Key。不得复用 RAGFlow 超管 Key，不得四组共用一个 Key。通用 Agent 执行工具的 `agent_id` 参数不能代替资源授权。

在每类知识库放入仅属于该类别的 canary 文档，用于后续验证：

- 通用文档包含唯一短语 `AQUA_GENERAL_CANARY`。
- 业务文档包含唯一短语 `AQUA_BUSINESS_CANARY`。
- 内部文档包含唯一短语 `AQUA_INTERNAL_CANARY`。

## 3. 配置 Open WebUI 基础能力

### 3.1 认证

在 Admin Settings → Authentication 确认：

- 禁止公开注册。
- 新用户默认角色 `pending`。
- 开启 API Keys。
- API Key Endpoint Restrictions 只开放实际需要的原生模型和聊天路径。

### 3.2 生成模型

在 Admin Settings → Connections 添加 OpenAI 兼容模型连接。要求：

- 支持流式回答。
- 支持原生工具调用/function calling。
- 模型名称和上下文长度满足实际部署。
- API Base URL 与 Key 仅保存在 Open WebUI 服务端。

在 Settings → Models 将底层原始模型对普通用户隐藏。后续只通过四个受控模型预设开放。

在 Settings → Documents 确认 Embedding Engine 为 `openai`，填写当前模型服务实际支持的 Embedding 模型名，或在首次启动前设置根 `.env` 的 `OPENWEBUI_EMBEDDING_MODEL`。该配置属于 Open WebUI 会话文件处理，与 RAGFlow 知识库的 Embedding 配置分别核对。未配置真实模型前，容器健康检查可以通过，但文件上传向量化不可用。

## 4. 创建四个 MCP 连接

进入 Admin Settings → Integrations → Tools → Connectors，点击 `+`，选择 **MCP**。

四个连接都使用：

```text
Type: MCP (Streamable HTTP)
URL: http://ragflow-cpu:9380/api/v1/mcp
Auth: Bearer
Function Name Filter List: ragflow_retrieval,<实际Agent MCP工具名>
```

`<实际Agent MCP工具名>` 必须替换为扩展后 `tools/list` 返回的名称，多个工具用逗号分隔。只允许检索的组删除 Agent 工具项；若每个 Workflow 是独立工具，可按名称分别开放，若是通用执行工具，则由 RAGFlow Agent 资源权限限制目标范围。

| Connection ID | Key 所属 RAGFlow 账号 | Access |
|---|---|---|
| `aqua_super_kb` | `svc_owui_super` | 仅 `super` |
| `aqua_management_kb` | `svc_owui_management` | 仅 `management` |
| `aqua_business_kb` | `svc_owui_business` | 仅 `business` |
| `aqua_guest_kb` | `svc_owui_guest` | 仅 `guest` |

每次保存前执行 Verify Connection，再用对应 Key 做一次只读工具调用。Verify Connection 成功不等于所有工具调用权限正确。

不要配置为 SSE，不要填写 `/sse`，不需要 mcpo，也不要启用 RAGFlow 可选自托管单 Key listener。内置 `/api/v1/mcp` 会对每个连接自己的 Bearer Key 鉴权。

## 5. 创建用户组

在 Admin → Groups 创建：

```text
super
management
business
guest
```

- 每个普通用户只加入一个业务组。
- 新批准用户默认加入 `guest`，再按需调整。
- 外部系统使用独立非 Admin 服务账号，加入所需组。
- 检查组内 Workspace、Tools 等默认权限，只开放必要能力，避免普通用户自行创建共享模型或工具绕过标准配置。

## 6. 创建四个模型预设

进入 Workspace → Models，为每组创建一个预设。每个预设配置：

1. **Base Model**：同一个已验证工具调用的底层模型。
2. **System Prompt**：合并 `openwebui/prompts/common.md` 与对应组文件内容。
3. **Tools**：只选择 `openwebui/access-matrix.md` 同行的 MCP 连接。
4. **Access**：只授予同行用户组。
5. **Citations/Status Updates**：按原生界面能力开启，但仍需验证 MCP 文本结果的实际展示。
6. **File Upload**：按会话文件需求开启；它由 Open WebUI 处理，不会转发给 RAGFlow MCP。

| 名称 | 固定模型 ID | Prompt 补充文件 | Tools |
|---|---|---|---|
| AquaAI 超管 | `aqua-super` | `super.md` | `aqua_super_kb` |
| AquaAI 管理层 | `aqua-management` | `management.md` | `aqua_management_kb` |
| AquaAI 业务 | `aqua-business` | `business.md` | `aqua_business_kb` |
| AquaAI 游客 | `aqua-guest` | `guest.md` | `aqua_guest_kb` |

模型 ID 保存后不要改名，外部 API 会使用它。System Prompt 中保留“检索时省略 dataset_ids”，让 RAGFlow 自动搜索当前服务账号所有可访问知识库。

## 7. 配置检查

对每组同时确认：

- 登录后只看到本组模型预设。
- 新会话默认只加载本组 MCP 工具。
- `+ → Tools` 中看不到其他组连接。
- 直接调用 `/api/models` 也只返回授权资源。
- RAGFlow 服务账号只能看到自己的目标知识库和 Agent/Workflow。
- 新会话的 `tools/list` 包含本组允许的检索与 Agent 工具，不包含其他组工具。
- 修改组或撤销 Key 后，新请求权限及时变化。

## 8. 真实问答验证

1. 执行 `RAGFLOW_API_KEY=<组Key> bash scripts/verify-mcp.sh`，四个 Key 分别验证原生检索，并通过 `tools/list` 确认实际 Agent 工具。
2. 每组用三个 canary 问题测试网站问答。
3. 每组用独立服务账号/API Key 重复三个 canary 问题的 API 测试。
4. 对每组授权 Agent/Workflow 执行正常、超时/取消、错误和来源测试，并尝试未授权 Agent/Workflow ID 验证服务端拒绝。
5. 检查回答、工具原始结果、Agent 执行日志和来源，不能仅检查最终回答。
6. 验证未命中、工具不可用、文件问答和会话隔离。
7. 按 `docs/test-matrix.md` 保存结果。

如果模型不调用工具，优先检查模型工具调用能力、模型预设 Tools 绑定和 System Prompt。不得通过恢复身份内省或权限 Adapter 来绕过问题。
