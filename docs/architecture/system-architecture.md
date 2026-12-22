# AquaAI 2.0 软件架构设计

## 0. 文档状态

- 状态：2.0 架构基线，替代 1.0 的“身份内省 + 权限映射 + HarnessAdapter”方案。
- 固定选型：Open WebUI `v0.14.3`、RAGFlow `v1.1.0`。
- 连接方式：Open WebUI 原生 MCP Client → RAGFlow 原生 Streamable HTTP MCP Server。
- 已确认边界：知识检索使用 RAGFlow 原生 MCP；Workflow/Agent 通过另一位开发者在 RAGFlow 内部提供的 Agent HTTP→MCP 扩展执行；Open WebUI 负责工具编排与最终呈现；完全删除自研业务后端；接受组级 RAGFlow 服务账号。
- 原生能力依据：[Open WebUI MCP](https://docs.openwebui.com/features/tools/mcp/)、[Open WebUI Models](https://docs.openwebui.com/features/models/)、[RAGFlow MCP Server](https://ragflow.io/docs/use_ragflow_as_mcp_server)、[RAGFlow MCP Tools](https://ragflow.io/docs/mcp_tools)。

## 1. 优化目标与结论

### 1.1 目标

1. 用 RAGFlow 原生知识库和检索能力替代自研 RAG 集成。
2. 用原生 MCP 替代 OpenAI 兼容聊天适配、身份内省和权限映射中间层。
3. 用 Open WebUI 用户组、模型预设和 MCP Access 配置支撑扩展，不为每个业务角色开发代码。
4. 复用现有门户、Nginx、Open WebUI 数据管理经验和 Docker/WSL2 工具链。
5. 保持模型服务黑盒化，不在本仓库实现推理或模型管理。

### 1.2 核心决策

| 决策 | 2.0 结论 |
|---|---|
| AI 平台 | 固定 RAGFlow，不再保留 Dify 抽象或多 Harness 适配。 |
| Open WebUI—RAGFlow | 原生 MCP Streamable HTTP，端点 `POST /api/v1/mcp`，不使用 mcpo。 |
| 身份 | 仅使用 Open WebUI 原生登录、用户和用户组，不提供身份内省 API。 |
| 数据权限 | Open WebUI 组级模型/MCP Access + 组专属 RAGFlow API Key + RAGFlow 知识库资源权限。 |
| 模型行为 | 每组一个模型预设，配置 System Prompt、同一底层生成模型和默认 MCP 工具。 |
| 答案生成 | Open WebUI 模型负责工具编排与最终呈现；RAGFlow MCP 返回检索片段，Agent Workflow 也可在 RAGFlow 内部生成领域结果。 |
| 工作流 | 另一位开发者在 RAGFlow 内部将 Agent HTTP 接口适配为 MCP 工具，经同一 `/api/v1/mcp` 执行，不增加 Open WebUI—RAGFlow 外部中间层。 |
| 会话文件 | Open WebUI 原生文件处理，不经过 RAGFlow MCP，不自动进入共享知识库。 |
| 外部 API | Open WebUI 原生 API Key 和模型预设，继承服务账号的用户组资源权限。 |
| 用量 | Open WebUI 记录最终呈现模型的生成对话，RAGFlow 记录组级检索与 Agent 执行；不开发统一汇总或跨侧 ID 关联服务。 |
| 自研代码 | 仅静态门户、部署配置、配置资产和验证脚本，无业务后端。 |

### 1.3 方案评估

**原生直连成立的部分**

- Open WebUI 原生支持 Streamable HTTP MCP，管理员可通过 Access 将连接授予指定用户组。
- RAGFlow 内置 `/api/v1/mcp`，每次请求以 Bearer API Key 对应用户身份执行。
- `ragflow_retrieval` 只检索认证用户可访问的数据集；未指定 `dataset_ids` 时检索其全部可访问数据集。
- Open WebUI 模型预设可以组合 System Prompt、底层模型、默认 Tools 和 Access，满足“提示词引导 + 默认加载 MCP”的需求。

**原生边界与已确认的扩展决策**

RAGFlow 上游原生 MCP 注册 `ragflow_retrieval`、`ragflow_list_datasets`、`ragflow_list_chats`，本身没有 Workflow/Agent 执行工具。本期通过另一位开发者在 **RAGFlow 内部**增加 Agent HTTP→MCP 适配，将已授权 Agent/Workflow 注册为 MCP 工具。该适配是 RAGFlow 平台内扩展，不属于被删除的独立权限映射层或外部 HarnessAdapter，本仓库不实现其代码。

因此 2.0 的完整权限链是：

```text
用户组 → 模型预设与 MCP 连接 → RAGFlow 服务账号
       → 原生检索工具或 Agent MCP 工具 → 授权知识库/Agent Workflow
```

扩展交付必须提供真实工具名、input schema、超时/取消、返回与错误结构、来源和执行日志语义，以及包含扩展的 RAGFlow 镜像版本/digest。Open WebUI 的连接端点和认证方式不变。

**收益与代价**

- 删除三类自研契约、Mock 和用户业务数据库，显著减少代码、联调面和维护成本。
- 新增角色或知识范围主要通过原生配置完成，扩展成本低于修改 Adapter。
- 权限主体从终端用户变成组级 RAGFlow 服务账号，RAGFlow 日志不能直接提供逐用户归因。
- Open WebUI 最终呈现、会话文件和其自身生成 Token 不全部经过 RAGFlow，不能沿用“RAGFlow 单侧记录完整问答用量”的假设；Agent Workflow 内部执行用量则由 RAGFlow 记录。
- 平台锁定是主动接受的取舍；未来替换 RAGFlow 需要重做 MCP 工具、权限和引用验证，而不是保留一个本期用不到的通用抽象层。

## 2. 总体架构

```mermaid
flowchart TB
    User[内部用户浏览器]
    External[外部系统]
    Admin[超管/运维]

    subgraph Portal[静态用户侧]
        Site[AquaAI 官网与原生控制台链接]
        Nginx[Nginx 入口]
        Archive[(原始档案目录)]
    end

    subgraph OW[Open WebUI v0.14.3]
        Auth[原生认证/用户组/API Key]
        Presets[组级模型预设<br/>System Prompt + 默认 MCP Tools + Access]
        MCPClient[原生 MCP Client]
        Chats[(会话/文件/Open WebUI数据)]
    end

    subgraph RF[RAGFlow v1.1.0 + Agent MCP扩展]
        MCPServer[Go API<br/>POST /api/v1/mcp]
        Retrieval[ragflow_retrieval]
        AgentMCP[Agent HTTP→MCP适配<br/>由AI开发者在RAGFlow内部提供]
        Workflows[授权Agent/Workflow]
        Datasets[(通用/业务/内部知识库)]
        Accounts[四个组级服务账号与API Key]
        RFData[(RAGFlow数据库/索引/对象存储)]
    end

    Model[外部模型服务<br/>OpenAI兼容并支持工具调用]
    Embedding[Embedding/Rerank服务<br/>由RAGFlow原生模型配置接入]

    User --> Nginx --> Site
    Nginx --> Auth
    Auth --> Presets --> MCPClient
    Presets -->|生成与工具调用| Model
    MCPClient -->|Streamable HTTP + 组级Bearer Key| MCPServer
    MCPServer --> Retrieval --> Datasets
    MCPServer --> AgentMCP --> Workflows --> Datasets
    Accounts --> MCPServer
    Datasets --> RFData
    Datasets -->|索引/检索| Embedding
    External -->|Open WebUI原生API Key| Auth
    Admin --> Auth
    Admin --> Accounts
    Nginx --> Archive
```

### 2.1 组件职责

| 组件 | 负责 | 不负责 |
|---|---|---|
| 静态门户 | 产品说明、登录链接、原生控制台和 API 使用说明 | 登录鉴权、用户组计算、权限判断、知识过滤 |
| Open WebUI | 登录、用户组、模型预设、MCP Access、会话、文件、外部 API Key、答案生成 | RAGFlow 知识库内部管理、组级服务账号资源授权 |
| RAGFlow | 知识库、文档解析、索引、检索、Agent Workflow、服务账号与资源权限；内部 Agent MCP 扩展由 AI 开发者负责 | Open WebUI 用户管理和最终页面呈现 |
| 模型服务 | 文本生成、工具调用；Embedding/Rerank 按原生配置提供 | 业务用户与知识权限 |
| Nginx | 静态门户与 Open WebUI 反向代理 | 身份内省、权限映射、聊天或 MCP 协议适配 |

## 3. 权限设计

### 3.1 四组配置

| 用户组 | 模型预设 | MCP Connection ID | RAGFlow 服务账号 | 知识范围 |
|---|---|---|---|---|
| `super` | `aqua-super` | `aqua_super_kb` | `svc_owui_super` | 通用、业务、内部 |
| `management` | `aqua-management` | `aqua_management_kb` | `svc_owui_management` | 通用、业务、内部 |
| `business` | `aqua-business` | `aqua_business_kb` | `svc_owui_business` | 通用、业务 |
| `guest` | `aqua-guest` | `aqua_guest_kb` | `svc_owui_guest` | 通用 |

每个普通用户只属于一个业务用户组。Open WebUI 权限会增量叠加，多组成员会获得多个模型和连接的并集，不按“最高”或“最低”权限自动取舍。

### 3.2 双层 enforcement

1. **Open WebUI 层**：模型预设 Access 和 MCP 连接 Access 只授予对应组，限制用户可见能力和可调工具；Function Name Filter List 按组开放 `ragflow_retrieval` 和允许的 Agent MCP 工具。
2. **RAGFlow 层**：每个 MCP 连接使用不同服务账号 API Key，服务账号只获得目标知识库和 Agent/Workflow 资源，检索或执行时在服务端执行权限约束。

两层都必须配置。只做界面隐藏不能构成数据安全；只做 RAGFlow 授权而把所有组暴露在同一个高权限 MCP 连接上，也不符合最小权限。

System Prompt 中的“你只能访问某类知识或执行某个工作流”只是行为说明，不是安全控制。即使用户要求模型忽略提示词、指定其他 `dataset_ids` 或 `agent_id`，RAGFlow 服务账号权限仍必须阻止越权检索和执行。

若每个 Workflow 暴露为独立 MCP 工具，Open WebUI 可按工具名做组级过滤；若扩展只提供一个通用 Agent 执行工具，函数过滤无法区分其参数中的不同工作流，必须由 RAGFlow 服务端资源授权控制。不得把 Prompt 中的 ID 白名单当成安全边界。

### 3.3 凭据与网络安全

- 四个 RAGFlow API Key 只录入 Open WebUI 管理员 MCP 连接，不进入门户、浏览器代码或 Git。
- 固定 `WEBUI_SECRET_KEY`，避免重启后已保存连接凭据失效。
- MCP 使用内部服务地址 `http://ragflow-cpu:9380/api/v1/mcp`，不经过公网 Nginx。
- 基线关闭 RAGFlow 公开注册；控制台和数据库主机端口默认仅绑定 `127.0.0.1`。
- 生产控制台仅通过内网/VPN/SSH 隧道访问，公网只开放经过评审的门户和 Open WebUI HTTPS 入口。
- 服务账号 Key 若泄露，可能拥有该账号的 RAGFlow API 能力，因此必须支持轮换、撤销并限制网络访问。

## 4. 核心流程

### 4.1 登录与能力加载

1. 用户通过 Open WebUI 原生登录；新用户默认 `pending`，由超管批准并加入一个业务组。
2. 组 Access 使用户只看到对应模型预设和 MCP 连接。
3. 模型预设绑定同一底层生成模型、公共 System Prompt、组补充 Prompt 和对应 MCP 工具。
4. 用户无需每次手动选择工具；模型预设的 Tools 配置在新会话默认启用对应检索能力。
5. 底层原始模型不对普通用户开放，避免绕过组级提示词和默认工具配置。

### 4.2 检索问答

```mermaid
sequenceDiagram
    autonumber
    participant U as 用户
    participant O as Open WebUI
    participant M as 生成模型
    participant R as RAGFlow MCP
    participant D as 授权知识库

    U->>O: 在组级模型预设中提问
    O->>M: System Prompt + 对话 + 已绑定MCP工具定义
    M->>O: 请求调用 ragflow_retrieval
    O->>R: MCP tools/call + 对应组API Key
    R->>R: 认证组服务账号并计算可访问数据集
    R->>D: 在授权范围内检索
    D-->>R: 文档/片段/相关度
    R-->>O: MCP文本内容（JSON检索结果）
    O->>M: 工具结果
    M-->>O: 最终答案与来源说明
    O-->>U: 流式展示回答
```

- 模型负责决定是否调用工具和如何组织答案；System Prompt 要求知识问题先检索，但模型遵循程度需要实测。
- RAGFlow 检索结果以 MCP 文本内容返回，包含 chunks、文档名称及元数据。
- 本期要求答案列出实际使用的文档和命中片段，不保证页码，也不承诺所有 MCP 结果都自动映射为 Open WebUI 特定引用 UI。
- 无可靠命中、工具失败和一般性建议必须在回答中明确区分。

### 4.3 Agent/Workflow 执行

1. Open WebUI 模型根据 System Prompt 和用户意图，选择当前模型预设绑定的 Agent MCP 工具。
2. Open WebUI 通过原连接发送 `tools/call` 和组级 RAGFlow API Key，不直接调用 Agent HTTP API。
3. RAGFlow 内部扩展认证服务账号，校验目标 Agent/Workflow 资源权限，再按 input schema 转换为 Agent HTTP 请求。
4. Workflow 在 RAGFlow 内执行，并按其原生配置访问知识库、模型、工具和内容安全节点。
5. 扩展返回执行结果、真实来源及约定的执行/会话 ID；Open WebUI 模型负责最终呈现，不伪造检索或执行成功。

工具名、参数、同步/流式行为、超时、取消和错误格式以扩展实际 `tools/list` schema 和联调契约为准。不得由浏览器或外部调用方自行声明组级权限，也不得用通用 `agent_id` 绕过 RAGFlow 资源授权。

### 4.4 会话文件问答

1. 用户在 Open WebUI 当前会话上传文件。
2. Open WebUI 使用原生文件处理/RAG/Files 工具向生成模型提供内容。
3. RAGFlow MCP 不会自动收到 Open WebUI 附件，本期不开发文件转发器。
4. 会话文件不进入 RAGFlow 共享知识库，也不进入原始档案目录。
5. 文件格式、大小、解析效果和清理由 Open WebUI 原生能力决定，需用真实样本验收。

### 4.5 外部 API

1. 每个外部系统使用独立非 Admin Open WebUI 服务账号。
2. 服务账号加入相应业务组，在原生 Profile 中创建 API Key。
3. 调用 `/api/models` 获取其可见模型，调用 `/api/v1/chat/completions` 时使用对应模型预设 ID。
4. Open WebUI 以同一组权限加载 MCP 工具，网站与 API 使用相同 RAGFlow 组级服务账号。
5. 只开放实际需要的原生端点；不新增自研问答或 Key 服务。

## 5. 数据、日志与备份

| 数据 | 权威来源 | 说明 |
|---|---|---|
| 用户、用户组、模型预设、MCP Access | Open WebUI | 管理员在原生界面维护并备份。 |
| 会话、会话文件、Open WebUI API Key | Open WebUI | 不复制到 RAGFlow 或静态门户。 |
| 知识库、文档、切片、Agent/Workflow、资源授权 | RAGFlow | 由 RAGFlow 管理员维护，Agent MCP 扩展由 AI 开发者维护。 |
| 组级 RAGFlow API Key | RAGFlow 创建，Open WebUI 加密保存连接配置 | 不保存到前端或仓库。 |
| 原始档案 | `data/raw-archive` | 与 RAGFlow 文件分离，只读 Nginx 入口。 |
| 生成对话与模型用量 | Open WebUI/模型服务 | 以所选版本原生字段为准。 |
| 检索与 Agent/Workflow 执行 | RAGFlow | 默认归因到组服务账号，不承诺逐终端用户归因；执行 ID 和用量字段以扩展契约为准。 |

不开发统一审计、跨组件 ID 关联、自研用量数据库、汇总、定时推送或对账。排障时分别检查 Open WebUI 对话/模型日志与 RAGFlow MCP/检索/Agent 执行日志。

备份至少覆盖 Open WebUI 数据卷、RAGFlow 官方数据卷与配置、Agent/Workflow 定义与扩展镜像信息、原始档案目录。恢复时先恢复 RAGFlow 及其知识库/工作流，再恢复 Open WebUI，最后重建或核对四个组级 MCP 连接和模型预设。

## 6. 部署与资源复用

### 6.1 目录与版本隔离

- 1.0：`D:\Dev projects\aqua-ai-business`，`master` 保持不变。
- 2.0：`D:\Dev projects\aqua-ai-business-2.0`，分支 `v2.0-ragflow-mcp`。
- 2.0 Compose 项目名为 `aqua-ai-2`，使用独立 Open WebUI 和 RAGFlow 数据卷，启动测试不会修改 1.0 数据。

### 6.2 复用策略

- 保留前端 React/Vite、Nginx、原始档案、WSL2 验证脚本和 Docker Compose 工程基础。
- 复用 Docker 本地镜像层和构建缓存；Open WebUI 必须升级到支持原生 MCP 的固定版本，不能为了复用而保留旧镜像。
- RAGFlow 使用官方 `v1.1.0` 部署文件及其依赖镜像，不重写部署编排。当前上游镜像不含 Agent MCP 扩展；另一位开发者交付后，必须在部署环境固定其扩展镜像版本/digest并记录配置，不能使用未追踪的 `latest`。
- 旧 `postgres:16-alpine` 用户业务数据库随自研后端一起删除；RAGFlow 使用其官方 MySQL/索引/对象存储组件。
- 旧 Open WebUI 数据不默认挂载。若需迁移，先备份并在独立环境验证跨版本升级，不能直接把复用数据卷当作测试快捷方式。

### 6.3 环境边界

Windows + WSL2 为开发环境，Linux/ARM64 为目标兼容环境。模型服务通过原生 Open WebUI 和 RAGFlow 模型配置接入，本仓库不实现模型服务。RAGFlow 资源需求较高，部署前按官方要求核对 CPU、内存、磁盘和 ARM64 镜像。

## 7. 扩展策略

| 新需求 | 2.0 推荐路径 |
|---|---|
| 新增文档/知识库 | RAGFlow 原生控制台和组服务账号资源授权。 |
| 新增业务角色 | 新 Open WebUI 用户组、模型预设、MCP 连接、RAGFlow 服务账号及权限矩阵，无应用代码。 |
| 调整检索行为/回答格式 | 修改对应模型预设 System Prompt 和工具参数，执行回归。 |
| 新增原生 MCP 工具 | 管理员添加连接，设置组 Access 和 Function Name Filter List。 |
| 替换生成模型 | 修改 Open WebUI 原生模型连接和预设底层模型，验证工具调用。 |
| 执行 RAGFlow Workflow/Agent | 使用 RAGFlow 内部 Agent HTTP→MCP 扩展；配置组级工具过滤和 Agent 资源权限，验证执行、来源、错误和越权场景。 |
| 逐用户 RAGFlow 归因或个人例外授权 | 需要新的身份/授权设计，当前组级账号方案不承诺。 |
| 独立配额、统一用量、审批 | 属于新业务系统需求，不塞入 MCP 或静态门户。 |

平台扩展顺序为：原生配置 → RAGFlow/Open WebUI 原生能力 → 重新评审系统边界。只有新增非 AI 业务需求时才考虑独立业务服务，不恢复通用 HarnessAdapter。

## 8. 验证与完成标准

1. Compose 配置有效，门户、Open WebUI、RAGFlow 和内部网络可启动。
2. 无 Key 的 MCP 请求被拒绝；有效组 Key 可完成 initialize、tools/list、`ragflow_retrieval`，并能发现并调用本组授权的 Agent MCP 工具。
3. 四组只能看到各自模型预设和 MCP 连接，直接 API 也不能绕过。
4. 四组分别对通用、业务、内部 canary 问题进行网站和 API 测试，回答、工具结果和来源均无越权。
5. Agent Workflow 的正常执行、超时/取消、错误、来源和跨组/跨工作流越权测试通过，RAGFlow 日志可定位组级执行记录。
6. System Prompt 能引导目标模型选择检索或 Agent 工具、说明无命中并标注来源；若模型不稳定，应更换或调整模型，而不是增加权限中间层。
7. 会话文件不进入共享知识库，原始档案保持隔离。
8. Open WebUI 原生 API Key 创建、轮换、撤销和组权限继承通过。
9. 前端构建与测试、MCP smoke、目标架构镜像检查通过。
10. 所有真实用户、真实模型和越权结果均保存验证证据；未执行的项目明确标记为未完成。

详细矩阵见 `docs/test-matrix.md`，当前执行状态见 `docs/HANDOFF.md`。
