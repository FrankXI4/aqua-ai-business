# AquaAI 2.0 MVP 功能需求与边界

## 1. 本期目标

面向内部 5–10 人，以 Open WebUI + RAGFlow MCP 提供水产知识问答、授权 Agent/Workflow 执行、会话文件问答、四组资源权限和原生外部 API。2.0 优先减少定制，所有账号、权限、模型、知识库和对话能力优先使用原生控制台；Workflow 执行由另一位开发者在 RAGFlow 内部提供 Agent HTTP→MCP 扩展。

本期不再开发用户业务后端、身份内省、权限映射、HarnessAdapter、聊天契约 Mock、统一用量或统一审计。

## 2. 角色与权限

| 角色 | Open WebUI 表达 | 模型预设 | 可检索知识 | 管理能力 |
|---|---|---|---|---|
| 超管 | Admin + `super` | `aqua-super` | 通用、业务、内部 | Open WebUI 与 RAGFlow 原生管理 |
| 管理层 | User + `management` | `aqua-management` | 通用、业务、内部 | 无开发者管理权限 |
| 业务 | User + `business` | `aqua-business` | 通用、业务 | 无 |
| 游客 | User + `guest` | `aqua-guest` | 通用 | 无 |
| 外部集成 | 独立非 Admin 服务账号 + 对应组 | 对应组预设 | 对应组范围 | 仅授权原生 API |

- 所有用户登录后使用，不开放匿名问答。
- 每个普通用户只加入一个业务组，避免权限并集造成意外扩大。
- 每组使用独立 RAGFlow 服务账号/API Key，以其可见知识库作为最终数据边界。
- 不承诺个人例外授权或 RAGFlow 逐终端用户日志归因。

## 3. 功能清单

### A. 官网与原生入口

| 编号 | 功能 | 实现方式 | 定制程度 |
|---|---|---|---|
| A-01 | 产品主页、用户登录入口 | 保留静态 React 门户 | 低 |
| A-02 | Open WebUI/RAGFlow/原始档案入口 | 原生控制台链接，各控制台独立鉴权 | 低 |
| A-03 | 原生 API 使用说明 | 静态说明和模型预设调用示例 | 低 |
| A-04 | 响应式页面 | 现有 CSS | 低 |

管理链接是否展示不再作为安全边界，非授权用户进入控制台后必须被原生鉴权拒绝。

### B. 用户组与资源权限

| 编号 | 功能 | 实现方式 | 定制程度 |
|---|---|---|---|
| B-01 | 用户与服务账号管理 | Open WebUI Admin | 无 |
| B-02 | 四个业务用户组 | Open WebUI Groups | 无 |
| B-03 | 组可见 MCP 连接 | MCP Connection Access | 无 |
| B-04 | 组可见模型预设 | Workspace Models Access | 无 |
| B-05 | 检索前数据隔离 | 组级 RAGFlow 服务账号及知识库资源权限 | 无 |
| B-06 | Agent/Workflow 执行权限 | 组级工具过滤 + RAGFlow 服务账号 Agent 资源权限；通用 agent_id 不作为授权依据 | 配置与平台内扩展 |
| B-07 | 会话与文件归属 | Open WebUI 原生能力 | 无 |

明确删除：身份内省 API、UserContext、KnowledgeScope、权限映射服务、多业务组异常处理和自研权限日志。

### C. 模型预设与对话

| 编号 | 功能 | 实现方式 | 定制程度 |
|---|---|---|---|
| C-01 | 多轮对话、历史、重命名、删除 | Open WebUI Chat | 无 |
| C-02 | 流式回答、停止、重新生成 | Open WebUI 与生成模型原生能力 | 无 |
| C-03 | 每组固定 System Prompt | 模型预设，公共规则 + 组补充说明 | 低（配置） |
| C-04 | 默认加载对应 MCP 工具 | 模型预设 Tools 绑定 | 无 |
| C-05 | 知识问题先检索 | System Prompt 引导 + 支持工具调用的模型 | 配置与验证 |
| C-06 | Markdown、反馈和状态展示 | Open WebUI 原生能力 | 无 |

四个模型预设是同一底层模型的四种受控配置，不是提供四种自由模型切换。普通用户只能看到自己组别的预设。

### D. RAGFlow 知识检索与 Agent Workflow

| 编号 | 功能 | 实现方式 | 定制程度 |
|---|---|---|---|
| D-01 | 知识库与文档维护 | RAGFlow Console | 无 |
| D-02 | 文档解析、索引和检索 | RAGFlow 原生能力 | 无 |
| D-03 | MCP 工具发现与检索 | `/api/v1/mcp`、`ragflow_retrieval` | 无 |
| D-04 | Agent/Workflow MCP 执行 | RAGFlow 内部 Agent HTTP→MCP 扩展，由另一位开发者交付 | 平台内扩展 |
| D-05 | 自动检索授权知识 | 省略 dataset_ids，由服务账号范围决定 | 无 |
| D-06 | 未命中处理 | System Prompt 和生成模型 | 配置与验证 |
| D-07 | 文档更新生效 | RAGFlow 原生文档管理 | 无 |

不得把 `ragflow_list_chats` 误解为执行 Chat Assistant 或 Workflow 的工具。实际 Agent 工具名和 input schema 以扩展后的 `tools/list` 为准；组级服务账号必须同时限制可执行 Agent/Workflow 及其可访问知识库。

### E. 来源、文件与内容边界

| 编号 | 功能 | 实现方式 | 边界 |
|---|---|---|---|
| E-01 | 来源说明 | 模型根据 MCP chunks 或 Agent Workflow 返回结果列出真实来源 | 不保证页码或专用引用 UI |
| E-02 | 当前会话文件问答 | Open WebUI 原生文件处理 | 不经过 RAGFlow MCP |
| E-03 | 文件隔离 | Open WebUI 会话归属 | 不自动进入共享知识库或原始档案 |
| E-04 | 内容安全 | 生成模型/模型服务原生能力、System Prompt 和已配置 Agent Workflow 节点 | 以实际 Workflow 配置为准，不另建审核服务 |

目标文件格式以 Open WebUI 当前原生支持为准，复杂 Excel、PDF、扫描件和 OCR 不作额外保证。

### F. 原生外部 API

| 编号 | 功能 | 实现方式 |
|---|---|---|
| F-01 | API Key 创建、轮换和撤销 | Open WebUI 原生 API Key |
| F-02 | 模型列表和聊天调用 | `/api/models`、`/api/v1/chat/completions` |
| F-03 | 组权限继承 | 服务账号加入对应组，使用对应模型预设 |
| F-04 | 端点限制 | Open WebUI 原生限制与 Nginx 网络控制 |

### G. 日志、用量与运营

| 编号 | 功能 | 实现方式 | 边界 |
|---|---|---|---|
| G-01 | 对话与生成用量 | Open WebUI/模型服务原生日志 | 字段以版本为准 |
| G-02 | 检索与 Agent 执行日志 | RAGFlow 原生及扩展日志 | 默认组服务账号归因，字段以扩展契约为准 |
| G-03 | 服务健康检查 | 原生健康端点与 Compose | 不自研监控大屏 |
| G-04 | 分侧备份 | Open WebUI、RAGFlow、原始档案分别备份 | 共同执行恢复验证 |
| G-05 | 原始档案 | 本地目录 + Nginx 只读访问 | 不自动进入 RAGFlow |

明确不做跨组件 ID 关联契约、自研用量汇总、定时推送、补报、对账、计费或统一审计页面。

## 4. 明确删除或延后的能力

- FastAPI 用户业务服务、PostgreSQL 用户业务数据库、bootstrap/admin bootstrap。
- 身份内省、权限映射、HarnessAdapter、OpenAI 兼容聊天代理。
- 三类自研 AI 契约、参考聊天/身份 Mock 及对应契约测试。
- Open WebUI—RAGFlow 之间的独立 Agent/Workflow 执行代理；RAGFlow 内部 Agent MCP 扩展属于本期交付依赖。
- RAGFlow 单侧完整记录生成对话 Token 的假设。
- 多 Harness、多模型自由选择、多租户、高可用和 Kubernetes。
- 自研权限、知识库、文件解析、引用、内容审核或用量后台。

## 5. 验收标准

1. 四组用户只能看到对应模型预设和 MCP 连接，底层模型及其他组预设不可见。
2. 四组 RAGFlow API Key 的知识库与 Agent/Workflow 资源权限符合矩阵，网站和 API 均不能召回、引用或执行越权内容。
3. 知识问题能按 System Prompt 引导完成 MCP 检索，回答包含真实来源；无命中时明确说明。
4. 授权 Agent/Workflow 可通过 MCP 正常执行，来源、执行 ID、超时、取消、错误和越权行为符合扩展契约。
5. 会话文件问答可用且文件不进入 RAGFlow 共享知识库。
6. 外部服务账号可用原生 API Key 调用对应模型预设，Key 轮换和撤销生效。
7. 无身份内省、权限映射、外部聊天/Agent Adapter、自研业务 API 或独立 MCP 代理服务。
8. 门户与 Open WebUI/RAGFlow 原生入口可用，原始档案与知识文件隔离。
9. Compose、前端、MCP、Agent Workflow、权限矩阵和目标架构验证完成，未执行项不得写成已通过。
