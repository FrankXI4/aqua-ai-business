# 水产 AI MVP 软件架构设计（定稿）

## 0. 文档状态

- 状态：架构定稿，作为项目骨架搭建和两人并行开发的基线。
- 需求基线：《水产 AI MVP 产品功能清单（M1.1–M4.1，六周原生能力优先版）》。
- 研发团队：用户业务侧全栈 1 人（你），AI 集成侧 1 人（另一位开发者）。
- 主代理执行边界：只协助你全自动化完成用户业务侧开发，不实现另一位开发者的 AI 后端。
- 目标：两人可以基于稳定契约并行开发，最终通过协议、权限和端到端测试顺利完成集成。

## 1. 架构目标与约束

### 1.1 架构目标

1. 支撑 Open WebUI 对话、管理入口、Harness AI 问答、文件问答和三级知识权限。
2. 明确前端与 AI 后端的模块所有权和通信契约，减少联调阶段的返工。
3. 将 RAGFlow/Dify 的差异限制在服务端适配层，避免前端绑定具体 Harness。
4. 优先使用 Open WebUI、Harness 和原生插件，不重复开发 AI 能力。
5. 为未来扩展保留合理边界，但不提前建设通用 AI 中台、微服务集群或复杂插件体系。

### 1.2 本期约束

- 内部 5–10 人，无硬性 SLA，允许排队。
- 单模型、单 Harness、四类业务用户组、三级知识可见范围。
- 文件解析、知识库、AI 编排、内容安全和维护优先使用 Harness 原生能力或原生插件。
- 外部正常调用使用 Open WebUI 原生 API Key 和 API，用量由外部平台直接拉取 Harness 原生数据，不建设自研 API 或用量统计。
- 轻前端：浏览器只负责展示和交互，不承担权限、检索、文件解析、引用加工或业务统计。
- 管理界面整合原生控制台，不重复开发控制台页面。

### 1.3 核心架构决策

| 决策 | 结论 |
|---|---|
| 前端基础 | Open WebUI 前端及少量官网、管理入口和专有页面整合。 |
| 账号与权限入口 | Open WebUI Authentication、Admin/User/Pending、Groups/RBAC。 |
| AI 能力平台 | Harness 抽象，RAGFlow 或 Dify 选择一种实现。 |
| 前后端通信 | Open WebUI 原生 API + 用户业务 REST API + OpenAI 兼容聊天协议/SSE。 |
| 外部 API | Open WebUI 原生 API Key 和 OpenAI 兼容 API，继承用户和用户组权限。 |
| 用量获取 | 外部平台通过 VPN/IP 白名单直接拉取 Harness 原生用量/日志 API，不经过自研统计层。 |
| 权限映射 | AI 中间层调用用户业务侧身份内省接口，不接受浏览器或外部调用方声明的角色。 |
| Harness 隔离 | 薄 `HarnessAdapter`，只适配本期所需能力，不抽象所有平台功能。 |
| 数据逻辑 | 用户业务逻辑由 Open WebUI 后端和用户业务 API 处理，AI 逻辑由权限映射中间层和 Harness 处理。 |
| 部署 | 业务端在 Windows + WSL2 + Docker 开发，最终与 AI 服务部署到两台 Mac Studio Ultra 512GB；业务代码保持同一份，仅调整环境配置。模型服务是 AI 后端负责的黑盒依赖。 |
| 扩展策略 | 原生配置/插件优先，其次 Harness 规范内插件，再次适配器扩展，最后才新增独立服务。 |

## 2. 总体架构与分工图

```mermaid
flowchart TB
    Browser[内部用户浏览器]
    External[外部系统/API调用方]
    UsagePlatform[外部用量平台<br/>VPN或IP白名单]

    subgraph UB[你负责：全部用户业务侧]
        Portal[官网主界面<br/>用户登录/开发者登录]
        OWUI[Open WebUI 前端<br/>对话/历史/文件/引用/反馈]
        Admin[业务管理首页<br/>原生控制台与API文档入口]
        OWB[Open WebUI 后端<br/>认证/用户组/会话归属/原生API Key]
        UserAPI[用户业务API<br/>bootstrap/身份内省]
        UserDB[(用户业务数据库<br/>用户业务配置)]
        RawFiles[(原始档案Bucket<br/>线下台账对应文件)]
        UserOps[用户业务日志与备份]
    end

    subgraph Contract[双方共享：三类契约与联调资产]
        IdentityContract[身份契约<br/>UserContext/身份内省/OpenAPI]
        ChatContract[聊天契约<br/>OpenAI兼容SSE/引用/错误]
        IDContract[ID关联契约<br/>requestId/会话ID/执行ID]
        Mock[Mock Server与样例数据<br/>契约测试]
    end

    subgraph BE[另一位开发负责：AI集成侧]
        MW[权限映射中间层<br/>身份内省客户端/权限映射/协议适配]
        Adapter[HarnessAdapter<br/>DifyAdapter 或 RagflowAdapter]
        Harness[Harness<br/>RAGFlow 或 Dify<br/>原生用量/日志API]
        ModelService[模型服务<br/>AI后端内部实现<br/>对内提供模型API]
        AIFiles[(Harness内部文件存储<br/>会话文件/知识文档)]
        AIOps[AI日志/中间层与模型备份]
    end

    Browser --> Portal
    Portal --> OWUI
    Portal --> Admin
    OWUI -->|Open WebUI原生API| OWB
    Admin -->|REST JSON /api/v1| UserAPI
    UserAPI -->|用户会话与开发者权限| OWB
    UserAPI --> UserDB
    UserAPI --> RawFiles
    External -->|原生API Key + OpenAI兼容API| OWB
    OWB -->|OpenAI兼容请求| MW
    MW -->|调用内部身份内省接口| OWB
    MW --> Adapter
    Adapter -->|Harness原生API| Harness
    Harness -->|内网模型API| ModelService
    Harness --> AIFiles
    UsagePlatform -->|原生用量/日志API| Harness
    OWB --> UserOps
    UserAPI --> UserOps
    MW --> AIOps
    Harness --> AIOps
    UserAPI -.实现身份真实接口.- IdentityContract
    MW -.维护身份契约与Mock.- IdentityContract
    OWB -.消费聊天契约.- ChatContract
    MW -.提供聊天契约.- ChatContract
    OWB -.遵循.- IDContract
    MW -.遵循.- IDContract
    UserAPI -.按统一Mock联调.- Mock
    MW -.统一维护参考Mock.- Mock

    classDef front fill:#dbeafe,stroke:#2563eb,color:#1e3a8a;
    classDef back fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef shared fill:#fef3c7,stroke:#d97706,color:#78350f;
    class Portal,OWUI,Admin,OWB,UserAPI,UserDB,RawFiles,UserOps front;
    class MW,Adapter,Harness,ModelService,AIFiles,AIOps back;
    class IdentityContract,ChatContract,IDContract,Mock shared;
```

### 2.1 架构分层

| 层级 | 模块 | 主要职责 | 不负责 |
|---|---|---|---|
| 展示层 | 官网、Open WebUI 前端、管理首页 | 展示、输入、交互状态、调用后端 | 权限计算、知识过滤、文件解析、引用推理、服务端密钥 |
| 用户业务层 | Open WebUI 后端、用户业务 API、用户业务数据库 | 登录、用户组、会话归属、开发者权限、身份内省、bootstrap、原生 API Key 和 API 使用入口 | Harness 内部权限、AI 编排和知识检索 |
| AI 集成层 | 权限映射中间层、HarnessAdapter | 调用身份内省、计算 KnowledgeScope、请求关联、聊天协议和引用适配 | 用户账号管理、API Key 签发、用量统计和原始档案管理 |
| AI 编排层 | Harness | RAG、文件、提示词、流程、内容安全、引用、AI 日志和原生用量数据 | 官网、用户业务 API 和自研用量统计 |
| 模型层 | 模型服务与 Embedding（AI 后端内部实现） | 通过内网模型 API 提供文本生成、向量化和必要重排 | 用户和业务权限；业务端不关注模型格式或推理运行时 |
| 数据层 | 用户业务数据库、原始档案 Bucket、Harness 内部存储 | 分侧持久化，原始档案与 Harness 文件隔离 | 跨侧随意访问、浏览器直接访问 |
| 运营层 | 两侧日志、Uptime Kuma、分侧备份 | 故障发现、人工追溯和共同恢复 | 自研监控大屏和自动审计平台 |

### 2.2 开发所有权

| 范围 | 你：用户业务侧 | 另一位开发：AI 集成侧 |
|---|---|---|
| 官网、管理首页 | 负责 | 提供联调支持 |
| Open WebUI 前端与后端 | 全权负责部署配置、整合、用户和会话 | 消费聊天与身份契约 |
| 用户、用户组、会话归属 | 全权负责 | 通过身份内省获取可信结果 |
| 开发者权限 | 全权负责 | 不负责 |
| 身份内省接口 | 按 AI 后端统一身份契约实现真实接口并验证 | 维护身份契约和参考 Mock，调用真实接口并计算 KnowledgeScope |
| `/api/v1/bootstrap`、`/api/v1/admin/bootstrap` | 负责全栈 | 不负责 |
| Open WebUI 原生 API Key 与外部 API | 负责原生配置、服务账号、使用文档和权限验证 | 提供 Harness 聊天及用量数据，不自研外部 API |
| 用户业务 API 与用户业务数据库 | 全权负责，不保存自研 API Key 或用量副本 | 按契约联调 |
| 权限映射中间层 | 提供身份契约和测试支持 | 全权负责 |
| HarnessAdapter、Harness、模型、RAG | 不参与内部实现 | 全权负责 |
| 文件处理、引用、内容安全、AI 日志 | 验证用户侧展示 | 全权负责 |
| Harness 原生用量接口 | 配合外部平台接入和账号验证 | 负责原生接口、用量字段、VPN/IP 路径限制和测试 |
| 原始档案 Bucket 和线下台账 | 负责 | 不负责，Harness 文件另侧管理 |
| 备份 | Open WebUI、原生 Key 哈希、用户业务数据和原始档案 | Harness、用量日志、中间层、模型服务相关数据和 Harness 内部文件 |
| 整体恢复测试 | 共同参与 | 共同参与 |
| 三类契约 | 评审并消费统一契约，实现身份内省真实接口 | 统一维护身份、聊天、ID 关联契约和参考 Mock，实现聊天真实接口 |

**职责边界：你提供“可信用户是谁”，AI 后端决定“该用户可以检索什么知识”。** AI 中间层不直接修改用户数据，用户业务侧也不计算 Harness 权限。

## 3. 数据所有权与一致性

| 数据 | 权威来源与责任方 | AI 中间层是否复制 | 说明 |
|---|---|---|---|
| 用户、状态、用户组 | Open WebUI，由你负责 | 否，必要时按契约短时缓存 | 角色变更以 Open WebUI 为准。 |
| 用户会话列表、归属与展示历史 | Open WebUI，由你负责 | 只保存契约要求的 ID 关联 | 前端和用户业务侧不另建重复会话库。 |
| 开发者权限与用户业务配置 | 用户业务服务，由你负责 | 否 | AI 中间层只使用身份内省结果。 |
| Open WebUI 原生 API Key 哈希与掩码 | Open WebUI，由你负责配置和备份 | 否 | 真实 Key 只在原生创建时展示，外部调用继承账号权限。 |
| AI 执行、检索、Token 和模型日志 | Harness，由 AI 后端负责 | 保存关联 ID 和必要摘要 | 外部平台直接拉取原生用量，用户业务侧不保存汇总副本。 |
| 知识库、文档、切片和可见范围 | Harness，由 AI 后端负责 | 否 | 超管在 Harness 控制台维护。 |
| 会话上传文件及 Harness 知识文件 | Harness 内部文件存储，由 AI 后端负责 | 只保存必要关联 | 不在浏览器解析，不进入原始档案 Bucket。 |
| 原始资料档案和线下台账 | 原始档案 Bucket 与表格，由你负责 | 否 | 与 Harness 文件使用不同 Bucket、凭据和备份责任。 |
| 请求与会话关联 ID | 双方日志，按 ID 关联契约保存 | 是 | 用于跨组件排查，不复制完整问答。 |

### 3.1 避免双会话源

- 用户看到的会话及其归属以你负责的 Open WebUI 为准。
- Harness 中的会话或执行记录只用于 AI 上下文和运行日志，由 AI 后端负责。
- 双方按 ID 关联契约保存 `request_id`、`openwebui_user_id`、`openwebui_chat_id`、`harness_conversation_id` 和可用的 `harness_execution_id`。
- AI 中间层保存 AI 侧必要的 ID 映射，不复制完整问答；用户业务侧不保存 Harness 全量执行数据。
- 会话展示、用户删除和归属检查以 Open WebUI 为主，Harness 清理由 AI 后端按原生能力处理。

## 4. 核心数据流

### 4.1 登录与启动

1. 用户从官网选择“用户登录”或“开发者登录”。
2. 两种入口共用 Open WebUI 认证，开发者不是独立账号体系。
3. 你负责的 Open WebUI 后端返回会话状态。
4. 前端调用你负责的 `/api/v1/bootstrap`，用户业务 API 根据 Open WebUI 服务端身份返回用户组、可用功能和首页配置。
5. 只有 Open WebUI Admin 且属于超管用户组时，用户业务 API 返回 `developerAccess=true`，允许进入管理首页。
6. 普通用户只看到问答和原生 API 使用说明；管理控制台链接不返回、不展示，用户业务 API 同时拒绝直接访问。

### 4.2 AI 问答与权限检索

```mermaid
sequenceDiagram
    autonumber
    participant U as 浏览器/Open WebUI前端（你）
    participant OW as Open WebUI后端/身份内省（你）
    participant MW as 权限映射中间层（AI后端）
    participant HA as HarnessAdapter（AI后端）
    participant H as Harness（AI后端）
    participant M as 模型服务（AI后端）

    U->>OW: 发送问题（会话凭据）
    OW->>MW: OpenAI兼容聊天请求 + 服务端用户标识
    MW->>OW: 调用内部身份内省接口（用户状态/用户组）
    OW-->>MW: 返回已认证UserContext
    MW->>MW: 计算KnowledgeScope并生成requestId
    MW->>HA: 标准聊天请求 + UserContext + KnowledgeScope
    HA->>H: 转换为Harness原生请求和权限配置
    H->>H: 原生内容安全、权限内检索、提示词和流程编排
    H->>M: 模型推理
    M-->>H: 流式回答
    H-->>HA: 原生流式结果、引用和执行ID
    HA-->>MW: 标准化流式结果和引用
    MW-->>OW: OpenAI兼容SSE/必要引用扩展
    OW-->>U: 原生聊天与引用展示
    MW->>MW: 保存requestId、用户、Harness执行ID和结果摘要
```

权限要求：

- 浏览器传入的角色、知识范围或可见级别一律不可信。
- 你提供内部身份内省接口，返回实时、已认证的用户状态和用户组；AI 中间层只信任该接口，不接受调用方自报身份。
- AI 中间层根据身份契约计算 KnowledgeScope，用户业务 API 不计算该值。
- 权限必须在 Harness 检索前生效，不允许先检索全部再在中间层过滤答案。
- 无权限文档不得进入模型上下文，也不得出现在引用中。
- 内容安全和未命中处理均在 Harness 流程内完成。

### 4.3 文件问答

1. 用户在 Open WebUI 当前会话选择文件。
2. 前端将文件交给后端，不解析内容。
3. 你负责的 Open WebUI 侧校验用户和会话归属，AI 中间层及 Harness 校验 AI 侧文件格式、大小和处理权限。
4. Harness 使用原生文件处理与对话流程生成回答，文件由 AI 后端在 Harness 内部存储中管理。
5. AI 中间层只传递用户/会话关联并适配引用，不实现独立解析器。
6. 文件不自动进入共享知识库，不允许被其他会话通过文件 ID 引用，也不进入你负责的原始档案 Bucket。
7. 会话删除时，你负责 Open WebUI 会话清理，AI 后端按所选 Harness 原生能力验证 Harness 文件清理；无法自动清理的部分记录为 AI 侧运维处理项。

### 4.4 Open WebUI 原生外部 API

1. 你为每个外部集成创建独立的非 Admin Open WebUI 服务账号，并分配对应业务用户组。
2. 超管开启 Open WebUI API Keys 和所需功能权限，外部集成账号在原生 Profile 中创建真实 API Key。
3. 外部系统使用 `Authorization: Bearer sk-...` 调用 `/api/models` 或 `/api/v1/chat/completions` 等原生接口。
4. Open WebUI 按 API Key 所属账号重新校验用户组、知识、文件和端点权限，再通过 AI 中间层完成 Harness 问答。
5. 每个账号只有一个原生 Key，替换后旧 Key 立即失效；删除账号或 Key 可撤销外部访问。
6. 通过原生 API Key Endpoint Restrictions 和 Nginx 限制可调用路径，不开放账号安全和管理端点。
7. 用户业务服务不生成、不保存明文 Key，也不开发第二套外部问答 API。

### 4.5 Harness 原生用量直拉

1. Harness 在原生会话、执行或工作流日志中记录 Token、执行时间和相关执行 ID。
2. 外部平台通过 VPN 或 IP 白名单访问 Nginx 限定的 Harness 原生用量/日志路径。
3. Nginx 仅转发所需原生路径，Harness 使用最小可用原生凭据，其他聊天、知识库和管理接口保持内网隔离。
4. 外部平台直接适配所选 Harness 的原生数据格式；中间层不复制、汇总或转换用量数据。
5. 若原生接口无法满足外部格式，由外部平台适配或管理员手动导出，不新增自研统计、推送和补报服务。

### 4.6 管理入口

1. 开发者登录后，管理首页根据 Admin 权限显示入口。
2. Open WebUI 用户组、Harness 知识库和原始档案 Bucket 均进入各自原生控制台；你负责 Open WebUI 与原始档案入口，AI 后端负责 Harness 入口。
3. 原生控制台可以拥有各自管理凭据，本期不承诺统一 SSO。
4. 控制台仅允许内网、VPN或受控地址访问，不通过公网直接暴露。

## 5. 通信与接口规范

### 5.1 契约文件

双方在开发前共同维护以下文件：

```text
docs/
├── api/
│   ├── user-business-openapi.yaml  # 你提供：bootstrap与开发者权限
│   ├── identity-openapi.yaml       # AI后端统一维护，你实现身份内省真实接口
│   ├── chat-contract.md            # AI后端提供：OpenAI兼容聊天和SSE
│   ├── id-correlation.yaml         # AI后端统一维护，双方消费并落日志
│   ├── errors.yaml                 # 双方共享：统一错误码
│   └── examples/                   # 请求、响应、错误和文件样例
├── architecture/
│   └── system-architecture.md
└── contracts/
    └── fixtures/                   # 双方共享：契约测试固定数据
```

- AI 后端统一维护身份、聊天和 ID 关联三类契约及参考 Mock，分别明确真实接口提供方、消费方和兼容规则。
- REST 使用 OpenAPI 3.1；你实现身份内省和用户业务真实接口，AI 后端实现聊天真实接口，双方按 ID 关联契约记录日志。
- 聊天优先使用 OpenAI 兼容 `/v1/chat/completions`，减少 Open WebUI 定制。
- SSE 样例、引用扩展和错误样例必须纳入 `chat-contract.md`。
- 前端根据用户业务 OpenAPI 生成类型或客户端；AI 中间层根据身份 OpenAPI 生成身份客户端。
- AI 后端统一提供三类契约的参考 Mock Server 和样例，双方各自实现真实接口；Mock 与真实接口使用同一份契约，禁止手工维护另一套字段。

### 5.2 接口归属

#### 你提供：用户业务与身份接口

| 方法与路径 | 用途 | 权限 | 消费方 |
|---|---|---|---|
| `GET /api/v1/bootstrap` | 当前用户、用户组、可用功能、单模型和页面配置 | 已登录 | 前端 |
| `GET /api/v1/admin/bootstrap` | 管理入口、控制台链接和管理功能 | 超管 Admin | 管理首页 |
| `POST /internal/v1/identity/introspect` | 根据服务端用户标识或会话凭据返回可信 UserContext | 内部服务认证 | AI 中间层 |
| `GET /internal/health` | 用户业务服务健康检查 | 内部网络 | 部署监控 |

身份内省接口只允许 AI 中间层通过内网和服务凭据调用，不能暴露到公网，也不能接受浏览器直接指定任意用户进行查询。

#### AI 后端提供：聊天与 AI 集成接口

| 方法与路径 | 用途 | 权限 | 消费方 |
|---|---|---|---|
| `POST /v1/chat/completions` | OpenAI 兼容流式/非流式问答 | Open WebUI 服务端身份 + 内部身份内省 | Open WebUI 后端 |
| Harness 文件、停止和引用适配 | 按聊天契约调用选定 Harness 原生能力 | 可信 UserContext + KnowledgeScope | Open WebUI/AI 中间层 |
| `GET /internal/health` | 中间层健康检查 | 内部网络 | 部署监控 |
| `GET /internal/ready` | 检查 Harness 和 AI 侧必要依赖 | 内部网络 | 部署监控 |

#### 原生外部接口，不新增自研实现

| 接口 | 提供方 | 消费方 | 网络与凭据 |
|---|---|---|---|
| `/api/models`、`/api/v1/chat/completions` | Open WebUI | 外部系统 | HTTPS + Open WebUI 原生 API Key |
| Open WebUI 原生文件/RAG API | Open WebUI | 经授权的外部系统 | HTTPS + 原生 Key + 端点白名单 |
| Harness 原生用量/日志 API | Harness | 外部用量平台 | VPN/IP 白名单 + Nginx 路径限制 + 最小原生凭据 |

Open WebUI 原生会话、用户和聊天 API 不在用户业务 OpenAPI 中重复定义，但必须记录所用版本和关键请求样例。Harness 用量接口不属于双方自研契约，AI 后端需保存所选版本的原生接口文档和请求样例。

### 5.3 标准数据结构

#### UserContext

| 字段 | 说明 |
|---|---|
| `userId` | Open WebUI 稳定用户 ID。 |
| `systemRole` | `admin`、`user`、`pending`。 |
| `businessGroup` | `super`、`management`、`business`、`guest`。 |
| `active` | 账号是否有效。 |
| `requestId` | 本次请求关联 ID。 |

#### KnowledgeScope

| 值 | 含义 |
|---|---|
| `general` | 仅通用知识。 |
| `general_business` | 通用和业务知识。 |
| `all` | 全部知识。 |

#### IdCorrelation

| 字段 | 提供方 | 说明 |
|---|---|---|
| `requestId` | 首接服务生成，双方透传 | 跨 Open WebUI、中间层和 Harness 日志的请求关联 ID。 |
| `openwebuiUserId` | 你 | Open WebUI 稳定用户 ID。 |
| `openwebuiChatId` | 你 | 用户可见会话 ID。 |
| `harnessConversationId` | AI 后端 | Harness 原生会话 ID，可为空。 |
| `harnessExecutionId` | AI 后端 | Harness 原生执行或工作流 ID，可为空。 |

双方日志必须至少记录 `requestId` 和 `openwebuiUserId`；AI 侧生成 Harness ID 后按契约补充，用户业务侧不复制 Harness 完整执行记录。

#### Citation

| 字段 | 必填 | 说明 |
|---|---|---|
| `documentId` | 是 | Harness 文档 ID。 |
| `documentName` | 是 | 展示用文档名称。 |
| `snippet` | 是 | 命中片段。 |
| `position` | 否 | Harness 原生定位，不保证页码。 |
| `score` | 否 | 原生相关度，不跨 Harness 比较。 |

#### ErrorEnvelope

```json
{
  "error": {
    "code": "KNOWLEDGE_FORBIDDEN",
    "message": "当前账号无权访问该知识范围",
    "requestId": "01J...",
    "retryable": false
  }
}
```

### 5.4 协议规则

- 接口前缀使用 `/api/v1`，内部接口只监听内网。
- JSON 使用 UTF-8；时间使用 ISO 8601 UTC；ID 使用字符串。
- 所有请求生成或透传 `X-Request-Id`，日志中保留该值。
- 原生 API Key 创建、替换和删除遵循 Open WebUI 原生语义，不设计自研幂等或生命周期规则。
- 列表采用游标分页，不在本期开发复杂查询语言。
- 新增可选字段属于兼容变更；删除、改名、语义改变必须升级版本或经双方评审。
- 流式回答使用 SSE，定期发送心跳；结束、取消和错误必须有明确终态。
- 前端和外部调用方不得在收到错误后无限自动重试；文件上传必须保持幂等或先查询处理状态。
- 超时属于运行配置，不构成 SLA；长任务优先使用心跳和异步状态，而不是无限保持阻塞请求。

### 5.5 推荐错误码

| 错误码 | 含义 | 前端处理 |
|---|---|---|
| `UNAUTHENTICATED` | 未登录或会话失效 | 跳转登录 |
| `ACCOUNT_DISABLED` | 账号停用 | 提示联系管理员 |
| `DEVELOPER_ACCESS_REQUIRED` | 非超管访问管理入口 | 返回问答首页 |
| `KNOWLEDGE_FORBIDDEN` | 知识权限不足 | 展示无权限提示 |
| `FILE_UNSUPPORTED` | 文件格式不支持 | 提示支持的格式 |
| `FILE_TOO_LARGE` | 文件超限 | 提示调整文件 |
| `HARNESS_UNAVAILABLE` | Harness 暂不可用 | 稍后重试 |
| `MODEL_UNAVAILABLE` | 模型暂不可用 | 稍后重试 |
| `UPSTREAM_TIMEOUT` | 上游超时 | 保留会话并允许重试 |
| `INTERNAL_ERROR` | 未分类错误 | 展示 requestId 供排查 |

## 6. 权限与安全设计

### 6.1 角色映射

| Open WebUI 条件 | KnowledgeScope | Harness 权限目标 |
|---|---|---|
| Admin + super 用户组 | `all` | 全部知识和管理入口 |
| management 用户组 | `all` | 全部知识，无开发者管理入口 |
| business 用户组 | `general_business` | 通用和业务知识 |
| guest 用户组 | `general` | 通用知识 |
| Pending、停用或无有效会话 | 无 | 拒绝访问 |

- 每个普通用户只配置一个业务用户组。
- 如果发现多个业务用户组，中间层默认拒绝并记录配置错误，不自动选择最高权限。
- 新批准用户默认进入游客组，由超管调整。
- Harness 管理 Key 只保存在服务端密钥配置中，不返回前端。

### 6.2 Harness 权限适配

| Harness | 可选原生映射方式 | 选型检查 |
|---|---|---|
| Dify | 应用/知识库范围、文档元数据过滤、原生工作流权限上下文 | 必须证明过滤发生在检索前，API 不能绕过 |
| RAGFlow | 团队/资源权限、知识库或文档资源范围、原生权限插件 | 必须证明终端用户映射可落地，且引用不泄露 |

中间层只输出权限范围，不自行实现向量检索过滤。如果所选 Harness 无法在原生流程中可靠执行权限，则该方案不能通过选型。

### 6.3 安全边界

- 公网只开放 Nginx HTTPS 入口。
- 公网只开放 Open WebUI 所需原生 API 和网站入口；Harness、模型服务、数据库、原始档案目录和管理 API 不直接暴露公网。
- 外部用量平台仅能通过 VPN/IP 白名单访问 Nginx 放行的 Harness 原生用量/日志路径。
- 原生管理控制台仅内网/VPN或受控 IP 可访问。
- 浏览器不能访问 Harness 管理 API、模型管理 API 或内部健康详情。
- 外部 API 使用独立非 Admin 服务账号和 Open WebUI 原生 Key，禁止将 Harness 或模型管理 Key 交给外部调用方。
- Open WebUI 原生端点白名单只开放所需模型、聊天、文件和 RAG 路径，不开放账号安全和管理路径。
- 文件只通过后端授权下载或处理，不使用永久公开 URL。
- 日志不得记录真实 API Key、完整认证头或不必要的敏感文件内容。
- Harness 用量凭据使用最小可用权限；若平台不能提供只读凭据，必须依靠 VPN/IP 白名单和精确路径限制降低风险。

## 7. Harness 适配层设计

### 7.1 薄适配器职责

```text
用户业务侧（你负责）
├── OpenWebUIBackend         # 用户、用户组、会话归属和开发者权限
├── IdentityIntrospectionAPI # 提供可信UserContext
├── UserBusinessAPI          # bootstrap/admin bootstrap
└── NativeAPIAdmin           # Open WebUI原生API Key、服务账号和端点限制配置

AI集成侧（另一位开发负责）
IntegrationMiddleware
├── IdentityIntrospectionClient # 调用你提供的身份内省接口
├── PermissionMapper            # UserContext -> KnowledgeScope
├── ChatController              # OpenAI兼容聊天入口
├── RequestContext              # requestId、ID关联、AI日志和错误
└── HarnessAdapter              # 本期唯一Harness实现
    ├── streamChat()
    ├── stopChat()
    ├── uploadConversationFile()
    ├── normalizeCitations()
    ├── healthCheck()
    └── mapNativeError()
```

### 7.2 明确不抽象的能力

- 不抽象 Harness 全部知识库 CRUD。
- 不抽象提示词编辑器和流程设计器。
- 不抽象 Harness 管理控制台。
- 不开发独立工作流引擎、内容审核引擎或文件解析引擎。
- 不为了未来可能的第二个 Harness 预先实现全部适配器。

这些能力继续由所选 Harness 原生控制台和插件承担。

### 7.3 替换 Harness 时需要保留的契约

- `UserContext` 和 `KnowledgeScope` 不变。
- 前端 `bootstrap` 和 Open WebUI 原生外部 API 契约不变。
- Open WebUI 使用的聊天协议不变。
- `Citation` 的最小字段不变。
- 统一错误码不变。
- 权限必须在检索前生效的安全约束不变。

## 8. 部署架构

```mermaid
flowchart LR
    User[内部用户] -->|HTTPS 443| Nginx
    External[外部API调用方] -->|HTTPS + Open WebUI Key| Nginx
    UsagePlatform[外部用量平台] -->|VPN/IP白名单<br/>仅原生用量路径| Nginx

    subgraph MacA[Mac Studio Ultra 512GB A：应用节点]
        Nginx[Nginx<br/>入口/反向代理/路径限制]
        UM[Uptime Kuma]

        subgraph UserSide[你负责的用户业务侧：Docker Compose]
            OW[Open WebUI<br/>前端/后端/原生API Key]
            UserAPI[用户业务API<br/>bootstrap/身份内省]
            UDB[(用户业务数据库)]
            RawBucket[(原始档案Bucket)]
            UserBackup[Open WebUI/用户数据<br/>原生Key哈希与原始档案备份]
            OW --> UDB
            UserAPI --> UDB
            UserAPI --> RawBucket
        end

        subgraph AISide[AI后端负责的AI集成侧：Docker Compose]
            MW[权限映射中间层]
            H[Harness<br/>RAGFlow 或 Dify<br/>原生用量API]
            HDB[(Harness数据库)]
            AIFiles[(Harness内部文件存储)]
            AIBackup[Harness/中间层/用量日志<br/>内部文件与配置备份]
            MW --> H
            H --> HDB
            H --> AIFiles
        end

        Nginx --> OW
        Nginx --> UserAPI
        Nginx -->|仅用量路径| H
        OW -->|聊天请求| MW
        MW -->|身份内省| OW
        UserAPI -->|用户会话与开发者权限| OW
    end

    subgraph MacB[Mac Studio Ultra 512GB B：模型服务节点]
        ModelService[模型服务<br/>AI后端独立部署与验证<br/>仅暴露内网模型API]
        Emb[Embedding/必要重排服务<br/>AI后端负责]
    end

    H -->|内网模型API| ModelService
    H -->|内网向量API| Emb
    Admin[开发者/超管] -->|VPN或内网| Nginx
    UserBackup -->|你执行分侧手动备份| BackupA[用户业务备份目录/NAS]
    AIBackup -->|AI后端执行分侧手动备份| BackupB[AI侧备份目录/NAS]
```

### 8.1 部署原则

- 你在 Windows 本地使用 WSL2 + Docker 开发和运行 Linux 风格测试，主代理可直接修改同一份业务代码并执行构建、单元测试和契约测试。
- 业务仓库、Dockerfile、Compose 模板和测试在 Windows/WSL2 与 Mac 间共用，不维护两套实现；仅 `.env`、接口地址、凭据和平台镜像配置不同。
- 最终 Mac A 运行 Open WebUI、用户业务服务、权限映射中间层、Harness 和数据组件；Mac B 的模型服务由 AI 后端独立部署和验证。
- 业务端只验证业务容器、环境配置、接口地址、ARM64 兼容性及与模型服务契约，不参与模型格式、推理运行时或模型效果验证。
- RAGFlow 使用支持 ARM64 的 Docker 镜像和 Linux VM，不按 macOS 原生后端部署；Dify 同样需验证 ARM64 容器与插件。
- AI 后端统一提供三类契约和参考 Mock；本地开发通过环境变量在 Mock 与真实接口之间切换，共享集成环境复用兼容的 Compose 配置。
- 配置通过环境变量和密钥文件注入，仓库只保存 `.env.example`；Open WebUI、Harness 和模型服务密钥由两侧分别管理。
- 限制 Docker VM、Harness 和文档解析内存，预留 macOS 与模型服务资源，避免应用节点资源争用。
- 原始档案 Bucket 与 Harness 内部文件存储使用不同 Bucket、访问凭据和备份任务，禁止互相作为默认存储。
- 你负责 Open WebUI、原生 API Key 哈希、用户业务数据库、原始档案和用户业务配置的手动备份。
- AI 后端负责 Harness、原生用量日志、中间层、模型服务相关数据、Harness 内部文件及 AI 侧部署配置的手动备份。
- 第 5～6 周由双方共同完成一次独立目录或独立环境的整体恢复测试，验证两侧备份版本、ID 映射和启动顺序兼容。

## 9. 测试架构

### 9.1 测试分层

| 层级 | 主要内容 | 责任 |
|---|---|---|
| 前端与用户业务测试 | 页面状态、Open WebUI 用户组、会话归属、开发者权限、bootstrap、原生 API Key 和身份内省接口 | 你 |
| 中间层单元测试 | 身份内省客户端、KnowledgeScope 映射、错误映射、请求与 ID 关联 | AI 后端 |
| Adapter 契约测试 | 同一输入在选定 Harness 下的聊天、文件、引用和错误行为 | AI 后端 |
| 身份契约测试 | AI 后端统一身份 Mock/你的真实接口与 AI 中间层客户端一致，覆盖停用、Pending 和多用户组 | 双方 |
| 聊天契约测试 | Open WebUI 请求与 AI 中间层 SSE、引用和错误行为一致 | 双方 |
| ID 关联契约测试 | requestId、Open WebUI 会话 ID、Harness 会话/执行 ID 在两侧日志可关联 | 双方 |
| 权限矩阵测试 | 四角色 × 三级知识 × 网站/API 入口 | AI 后端主导知识结果，你负责身份数据和管理展示 |
| 文件兼容与隔离测试 | 各目标格式、文件归属、原始档案 Bucket 与 Harness 文件隔离 | AI 后端主导，你验证用户侧和原始档案 |
| 原生外部 API 测试 | 真实 Key 创建/轮换/撤销、模型与聊天调用、权限继承、端点限制 | 你主导，双方联调 |
| 原生用量直拉测试 | Token/执行字段、外部平台原生格式、VPN/IP 白名单和未开放路径拒绝 | AI 后端主导 |
| Mac 业务部署测试 | 同一业务镜像的 ARM64 兼容性、环境地址、业务容器和接口联通 | 你负责业务侧，AI 后端配合 |
| 模型服务验证 | 模型格式、推理运行时、内存和模型效果 | AI 后端独立负责，不属于你的验证范围 |
| 端到端测试 | 登录、聊天、历史、文件、引用、反馈、真实 API、用量直拉和管理入口 | 双方 |
| 分侧备份测试 | 各自负责的数据、配置和文件可以备份及单独恢复 | 两侧各自负责 |
| 整体恢复测试 | 启动顺序、版本兼容、ID 关联和完整问答场景恢复 | 双方共同负责 |

### 9.2 必过权限矩阵

| 角色 | 通用 | 业务 | 内部 | 管理首页 |
|---|---|---|---|---|
| 超管 | 可见 | 可见 | 可见 | 可访问 |
| 管理层 | 可见 | 可见 | 可见 | 不可访问 |
| 业务 | 可见 | 可见 | 不可见 | 不可访问 |
| 游客 | 可见 | 不可见 | 不可见 | 不可访问 |
| Pending/停用 | 拒绝 | 拒绝 | 拒绝 | 拒绝 |

每种情况同时验证：召回结果、回答内容、引用、文件/会话归属和直接 API 访问。

### 9.3 Harness 选型 PoC 通过条件

1. Open WebUI 能完成真实流式问答。
2. 用户身份和用户组能传递到 Harness 原生权限流程。
3. 无权限内容不会进入召回和引用。
4. 文件问答及引用可以按最小契约展示。
5. 未命中和内容安全可以通过原生流程或插件完成。
6. 日志能够通过 requestId 或执行 ID 关联。
7. Open WebUI 原生 API Key 能完成真实外部调用且权限与网站一致。
8. 外部平台能通过受控网络直接拉取 Harness 原生 Token/执行用量，未开放管理路径不可访问。
9. AI 后端提供的模型服务能通过约定模型 API 完成目标问答；你只需验证业务容器、环境地址和 ARM64 兼容性。

任一核心条件不满足，应在第 2 周更换 Harness 或调整实现，不得留到第 5 周。

## 10. 两人并行开发规范

### 10.1 建议目录所有权

```text
project-root/
├── frontend/                 # 你负责：官网、管理首页、Open WebUI前端整合
├── openwebui/                # 你负责：Open WebUI后端配置、用户组和会话归属
├── user-service/             # 你负责：用户业务API、身份内省和用户业务数据库
├── integration/              # AI后端负责：权限映射中间层与HarnessAdapter
├── harness/                  # AI后端负责：Harness、RAG、文件、引用和AI日志
├── deploy/
│   ├── user-side/            # 你负责：Open WebUI、用户服务、原始档案和分侧备份
│   ├── ai-side/              # AI后端负责：Harness、中间层、模型和分侧备份
│   └── shared/               # 双方共同：Nginx、共享网络、整体恢复和联调
├── docs/
│   ├── requirements/         # 共享，按评审修改
│   ├── architecture/         # 共享，按评审修改
│   ├── api/                  # 三类契约，按提供方维护初版
│   └── contracts/            # 共享样例与契约测试
├── tests/
│   ├── user-side/            # 你负责
│   ├── integration/          # AI后端负责
│   ├── contract/             # 双方共同负责
│   └── e2e/                  # 双方按场景补充
└── AGENTS.md                 # 共享开发命令和边界
```

### 10.2 契约先行流程

1. AI 后端统一提供身份、聊天、ID 关联三类契约、SSE、错误模型、参考 Mock 和接口示例。
2. 双方评审契约是否满足调用需要，不直接修改对方真实实现；你实现身份内省和用户业务真实接口，AI 后端实现聊天真实接口。
3. 前端和用户业务侧基于统一 Mock 开发，AI 中间层也可基于统一身份 Mock 开发，双方不要求等待对方真实代码完成。
4. 契约变化先由 AI 后端更新文档、样例和参考 Mock，再由真实接口提供方修改代码，消费方同步更新契约测试。
5. 任一侧真实接口完成后必须通过同一契约测试，才能通过环境配置替换对应 Mock。
6. 每周至少进行一次真实环境联调，第 2 周后增加到每个核心场景一次。

### 10.3 兼容变更规则

- 优先增加可选字段或新端点，不修改已有字段语义。
- 前端必须忽略未知字段，后端不得依赖前端发送未定义字段。
- 破坏性变更需要双方评审、更新版本和迁移说明。
- 紧急修复也必须在合并前更新契约，不允许“先改后端，前端联调时再看”。

### 10.4 完成定义

一个功能只有同时满足以下条件才算完成：

- 代码、配置和文档已更新。
- 对应构建和测试通过。
- Mock 与真实接口行为一致。
- 权限、异常和空状态已验证。
- 没有将服务端密钥或业务数据逻辑放入前端。
- 另一方已完成基本联调，或明确记录阻塞原因。

### 10.5 Windows 与 AI 后端通信联调

#### 统一环境配置

业务端只通过环境变量切换依赖，不在代码中写死地址：

```dotenv
OPENWEBUI_BASE_URL=http://localhost:8080
AI_CHAT_BASE_URL=http://localhost:9000
USER_IDENTITY_BASE_URL=http://localhost:9100
AI_INTERNAL_SERVICE_TOKEN=replace-with-development-secret
REQUEST_ID_HEADER=X-Request-Id
```

- `AI_CHAT_BASE_URL`：你调用 AI 后端聊天 Mock 或真实接口的地址。
- `USER_IDENTITY_BASE_URL`：AI 后端调用你身份内省 Mock 或真实接口的地址，由双方在部署时配置。
- `AI_INTERNAL_SERVICE_TOKEN`：仅用于内部服务认证，不与 Open WebUI 原生外部 API Key 混用。
- 生产密钥只保存在部署环境，不写入仓库或前端。

#### 联调顺序

1. 从 AI 后端取得三类契约版本、参考 Mock、样例和开发环境地址。
2. 在 Windows + WSL2 + Docker 启动用户业务服务和统一 Mock，先完成页面、身份内省及契约测试。
3. 使用 Mock 服务账号验证模型列表、聊天 SSE、引用、错误和 requestId，不关注底层模型实现。
4. 你的身份内省真实接口通过后，将 AI 后端的 `USER_IDENTITY_BASE_URL` 指向该接口；AI 后端的聊天真实接口通过后，将你的 `AI_CHAT_BASE_URL` 切换为真实地址。
5. 两台开发机联调时优先使用共享集成环境或 VPN/Tailscale 等受控网络，不将开发接口直接暴露公网。
6. 双方用同一个 `requestId` 对照 Open WebUI、用户业务和 AI 中间层日志，定位身份、聊天或 ID 关联问题。
7. 切换真实接口后重新执行身份、聊天、权限和外部 API 契约测试，不能只做页面点击验证。
8. 部署 Mac 时保持代码和镜像内容不变，仅替换环境配置并验证 ARM64 镜像、业务容器和接口联通。

#### 本地开发建议

- 在 WSL2 中执行依赖安装、Git、测试和 Docker 命令，Windows 编辑器可通过 `\\wsl$` 访问源码。
- 统一使用容器化测试命令，避免 Windows 本机 Python/Node 与 Mac 容器产生两套依赖。
- 需要发布 Mac 镜像时，使用同一 Dockerfile 构建或验证 `linux/arm64`；不要复制一份 Mac 专用业务实现。

## 11. 扩展方式与成本分级

### 11.1 推荐的扩展顺序

```text
原生配置
  ↓ 无法满足
Harness原生插件
  ↓ 无法满足
按照Harness规范开发平台内插件/工作流
  ↓ 仍需改变外部契约
扩展HarnessAdapter和OpenAPI（向后兼容）
  ↓ 已不属于AI平台能力
新增独立业务模块或服务
```

你的观点与该架构一致：**AI 后台需要定制时，优先直接按照 Harness 平台规范扩展，不在外围重新实现一套 AI 引擎。**

### 11.2 不同扩展程度的额外代价

| 级别 | 扩展方式 | 例子 | 额外工作量参考 | 架构影响 |
|---|---|---|---:|---|
| L0 | 原生配置 | 新知识库、提示词调整、检索参数、日志查看 | 0.5–2 人日 | 无代码变化 |
| L1 | 原生插件 | 新解析器、审核插件、模型供应商、检索增强 | 1–4 人日 | 通常只改 Harness 配置 |
| L2 | Harness 规范内定制 | 自定义工作流节点、工具、知识处理插件 | 3–10 人日/项 | AI 后端为主，外部契约尽量不变 |
| L3 | 适配器扩展 | 新引用字段、新文件状态、新会话能力 | 4–10 人日/项 | 双方修改，需契约测试 |
| L4 | 新业务模块 | API 独立配额、定时用量上报、审批流程 | 10–25 人日/模块 | 新增业务后端模块和页面 |
| L5 | 替换 Harness | Dify ↔ RAGFlow | 15–30 人日 | 新 Adapter、权限 PoC、全量回归 |
| L6 | 平台化扩展 | 多 Harness 同时运行、多租户、高可用 | 25–60+ 人日 | 超出本期架构目标，需要重新设计 |

### 11.3 常见扩展估算

| 未来需求 | 推荐路径 | 预计额外工作 |
|---|---|---:|
| 增加文档或知识库 | Harness 原生配置和权限配置 | 0.5–2 人日 |
| 增加第二个模型并允许选择 | Harness 配置 + bootstrap/前端选择 + 组合测试 | 5–10 人日 |
| 增加自定义 AI 工具 | Harness 原生插件/工作流 | 3–10 人日 |
| 增加一种文件格式 | 优先原生解析器/插件，验证引用 | 1–5 人日 |
| 增加业务角色 | Open WebUI 用户组 + 映射表 + 权限矩阵 | 2–5 人日 |
| 增加按 API Key 独立配额或自动过期 | 新凭据策略、配额校验、配置和测试；本期不实现 | 5–12 人日 |
| 增加定时用量推送或自研汇总 | 用量汇总、任务、外部适配和对账；本期仅原生直拉 | 10–20 人日，外部接口另计 |
| 替换 Harness | 新 Adapter + 权限/文件/引用验证 + 回归 | 15–30 人日 |
| 扩展到 20–50 名内部用户 | 配置和资源优化、限流及回归，无 SLA | 5–10 人日 |
| 引入 Kubernetes 和高可用 | 部署、存储、运维和故障设计重做 | 15–30+ 人日 |

估算均不包含模型效果调优、外部平台等待和大规模数据治理。

## 12. 三种扩展架构选择

| 方案 | 当前投入 | 后续扩展代价 | 评价 |
|---|---|---|---|
| A. Open WebUI 直接绑定某个 Harness | 最低，可省约 2–4 人日 | 权限、引用、文件和替换平台高度耦合 | 不推荐，当前 Harness 尚未选定且权限需要映射 |
| B. 薄适配层 + 稳定契约（推荐） | 基线已包含约 2–4 人日适配工作 | 原生扩展便宜，平台内定制可控，替换 Harness 成本中等 | 最适合本期和两人团队 |
| C. 完整通用 AI 中台 | 本期增加约 15–30 人日 | 多平台扩展更统一，但自身维护成本高 | 超出 MVP，不建议 |

### 12.1 已确认结论

已选择 **B：薄适配层 + 稳定契约**：

- 本期只实现一个 HarnessAdapter。
- 保留身份、权限、聊天、文件、引用和错误六个稳定边界。
- 未来 AI 定制优先进入 Harness 原生插件或工作流。
- 只有外部输出发生变化时才修改 Adapter 和 OpenAPI。
- 真实外部 API 使用 Open WebUI 原生能力，用量使用 Harness 原生数据；只有独立配额、定时汇总和外部推送等增强才进入用户业务模块，不塞进 HarnessAdapter。
- 不提前支持多 Harness、多租户和高可用。

## 13. 主要架构风险

| 风险 | 影响 | 应对 |
|---|---|---|
| 你提供的身份内省接口不可用或返回过期身份 | AI 中间层无法计算权限，或可能沿用错误用户组 | 第 2 周完成身份契约 PoC；失败默认拒绝，不缓存长期身份；覆盖停用和角色变更测试 |
| Open WebUI 原生连接无法传递稳定用户标识 | AI 中间层无法调用正确的身份内省 | 你负责 Open WebUI 服务端标识，AI 后端负责调用方解析，双方通过身份和 ID 关联契约验证 |
| Harness 权限与 Open WebUI 用户组语义不同 | 越权或功能缩减 | 你保证用户组准确，AI 后端以 KnowledgeScope 为唯一中间语义并完成权限矩阵 PoC |
| 引用无法直接兼容 | 前端需要额外适配 | AI 中间层只规范文档名和片段，你按聊天契约展示，不在浏览器补引用逻辑 |
| Open WebUI 与 Harness 双会话不一致 | 历史、删除和上下文异常 | 你以 Open WebUI 为会话权威来源，AI 后端管理 Harness 会话；双方按 ID 关联契约排查 |
| 原始档案与 Harness 文件混用 | 备份遗漏、越权访问或归档边界失效 | 使用不同 Bucket、凭据和备份任务；你管理原始档案，AI 后端管理 Harness 内部文件 |
| 两侧备份版本或恢复顺序不一致 | 单侧恢复成功但整体问答、权限或 ID 关联失败 | 记录备份时间和版本，双方共同执行整体恢复测试并验证核心场景 |
| 原生控制台权限绕过 | 用户直接访问管理功能 | 控制台内网/VPN限制，你的用户业务管理接口再次鉴权，AI 后端限制 Harness 管理入口 |
| 两台开发机或本地与集成环境网络不可达 | 身份内省回调、聊天或用量接口联调失败 | 优先使用共享集成环境或受控 VPN，启动联调前检查地址、端口、服务凭据和 requestId |
| 只有一名 AI 后端 | Harness、中间层、模型服务和 AI 侧部署工作集中 | 第 1 周并行环境准备，优先 PoC，冻结非核心扩展 |
| Open WebUI 原生 API Key 权限过大或泄露 | 外部系统可访问该账号全部知识、会话或文件 | 每个集成使用独立非 Admin 服务账号，启用端点限制并支持轮换/撤销 |
| Harness 用量凭据或路径暴露过大 | 外部用量平台可能调用非用量管理接口 | VPN/IP 白名单 + Nginx 精确路径 + 最小原生凭据，禁止直接公网暴露 Harness |
| Windows/WSL2 与 Mac 环境不一致 | 本地测试通过但 Mac 容器无法运行 | 共用 Dockerfile、Compose 模板和测试；提前验证 ARM64，不维护 Mac 专用代码 |
| 模型实现细节渗入业务代码 | 业务端与特定推理运行时耦合，后续无法独立替换 | 业务端只依赖 AI 后端聊天契约和模型 API，禁止在业务代码中处理模型格式或推理参数 |
| 统一 Mock 与真实接口不一致 | 并行开发期间看似完成，联调时集中返工 | AI 后端统一维护契约和 Mock，双方运行契约测试后才替换真实接口 |
| 过度抽象 | 开发量膨胀，延误 MVP | 不实现完整通用中台，不预先支持第二 Harness |
| 过度使用原生能力导致平台锁定 | 替换 Harness 成本增加 | 保留最小 Adapter 和稳定契约，接受 L5 替换成本而非提前消除 |

## 14. 已确认架构决策与扩展优先级

### 14.1 已确认决策

1. 你负责全部用户业务侧：官网、管理首页、Open WebUI 前后端、用户与用户组、会话归属、开发者权限、身份内省接口、用户业务 API、原生 API Key 配置和用户业务数据库。
2. AI 后端负责 AI 集成侧：权限映射中间层、HarnessAdapter、Harness、模型服务、RAG、文件处理、引用、内容安全、AI 日志和原生用量接口；模型实现对业务端透明。
3. 你提供内部身份内省接口，AI 中间层调用后计算 KnowledgeScope；bootstrap 和 admin bootstrap 归属用户业务侧。
4. 真实外部 API 统一使用 Open WebUI 原生 API Key 和 API，外部用量平台通过 VPN/IP 白名单直接拉取 Harness 原生用量，不开发独立 API 或统计服务。
5. 采用“薄适配层 + 稳定契约”，本期相比直接绑定增加约 2–4 人日，用于标准模型、适配器边界、协议与引用适配及契约测试。
6. 本期只实现所选 Harness 的一个 Adapter，不同时实现 Dify 和 RAGFlow，不支持运行时动态切换。
7. 你在 Windows + WSL2 + Docker 开发，最终与 AI 服务部署到两台 Mac Studio Ultra 512GB；业务代码保持同一份，Mac 上只验证业务容器、环境配置、接口地址和 ARM64 兼容性。
8. AI 定制优先使用 Harness 原生配置、原生插件或平台规范内插件，只有外部契约变化时才修改 Adapter。
9. 原始档案 Bucket 与 Harness 内部文件存储隔离；两侧分别备份，整体恢复测试共同完成。
10. AI 后端统一维护身份、聊天和 ID 关联三类契约及参考 Mock；你实现身份内省真实接口，AI 后端实现聊天真实接口。API 独立配额、定时用量推送和自研统计属于后续增强，不放入 HarnessAdapter。

### 14.2 未来扩展优先级

| 优先级方向 | 本期预留的边界 | 未来实施方式 |
|---|---|---|
| API 高级治理与用量自动化 | 已具备 Open WebUI 原生真实 API、Harness 原生用量和请求关联 | 本期不建设独立配额、定时汇总或推送；未来如需增强，你负责业务模块，AI 后端提供原生调用和 Token 事件。 |
| 更多模型与 AI 工具 | 单模型 bootstrap、稳定聊天和引用契约 | 优先在 Harness 内配置模型、工具和流程；需要模型选择时再扩展前端和契约。 |
| 多平台或更大规模 | HarnessAdapter 和部署分层 | 更换平台时新增 Adapter 并全量回归；同时多平台、高可用或 Kubernetes 属于后续重新设计，不在本期承诺内。 |

### 14.3 薄适配层本期增量工作

| 工作 | 参考人日 |
|---|---:|
| 标准聊天、权限、引用和错误结构 | 0.5–1 |
| 适配器边界与配置方式 | 0.5–1 |
| Harness 请求、响应和引用集中适配 | 0.5–1 |
| 基础契约测试 | 0.5–1 |
| **合计** | **2–4** |

身份内省、权限映射、Open WebUI 原生 API 和 Harness 原生用量是各方案都需要的基线工作，不重复计入上述增量。
