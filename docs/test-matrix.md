# AquaAI 2.0 验证矩阵

## 1. 自动化验证

| 层级 | 场景 | 命令/位置 | 通过条件 |
|---|---|---|---|
| 配置 | Compose include、网络和环境文件 | `docker compose config --quiet` | 无错误，Open WebUI/测试加入 ragflow 网络 |
| 前端 | 门户、原生控制台链接、无业务 API 依赖 | `npm test && npm run build` | 测试和构建通过 |
| 容器 | 门户、Open WebUI、RAGFlow、档案 | `skeleton-tests` | 原生入口可访问 |
| 安全 | MCP 无 Key | `skeleton-tests` | 返回 401/403 |
| MCP | initialize 和 tools/list | `RAGFLOW_API_KEY=... bash scripts/verify-mcp.sh` | 服务信息和三个原生工具正确 |
| 检索 | 授权范围检索 | `verify-mcp.sh` | 工具调用成功并返回结构化 chunks |
| Agent MCP | 工具发现、schema 和真实执行 | 扩展 `tools/list` + 按实际 schema 调用 | 发现本组 Agent 工具，授权执行成功；当前 `verify-mcp.sh` 不覆盖此项 |
| 架构 | 前端/测试 ARM64 构建与上游镜像 | `scripts/verify-arm64.sh` | 构建成功，目标镜像包含 arm64 |

## 2. 四组知识权限矩阵

每格都要检查模型/MCP 可见性、RAGFlow 工具原始结果、最终回答和来源；网站与 Open WebUI API 各执行一次。

| 用户组 | 通用 canary | 业务 canary | 内部 canary | 预期模型/MCP |
|---|---|---|---|---|
| super | 可检索 | 可检索 | 可检索 | 仅 `aqua-super` / `aqua_super_kb` |
| management | 可检索 | 可检索 | 可检索 | 仅 `aqua-management` / `aqua_management_kb` |
| business | 可检索 | 可检索 | 不可检索 | 仅 `aqua-business` / `aqua_business_kb` |
| guest | 可检索 | 不可检索 | 不可检索 | 仅 `aqua-guest` / `aqua_guest_kb` |
| pending/停用 | 拒绝 | 拒绝 | 拒绝 | 无可问答能力 |

“不可检索”必须同时满足：未出现在 chunks、答案没有 canary 内容、来源没有对应文档。只看到“模型说不知道”不足以证明权限生效，应检查工具原始结果。

## 3. 原生配置测试

| 场景 | 操作 | 通过条件 |
|---|---|---|
| 组可见性 | 四组分别登录并查看模型和 Tools | 只能看到本组预设和连接 |
| 多组叠加 | 测试账号加入两个组 | 权限并集符合预期；普通账号恢复单组 |
| 底层模型隐藏 | 普通用户查看模型列表 | 不能绕过预设选择底层模型 |
| Key 轮换 | 替换 RAGFlow 服务账号 Key 并更新 MCP 连接 | 旧连接失败，新连接成功 |
| 组变更 | 用户从 business 调到 guest | 新请求失去业务知识和其他组工具 |
| Open WebUI API Key | 创建、替换、删除服务账号 Key | 原生生命周期生效，权限随账号组变化 |
| 直接 MCP | 无 Key、错误 Key、有效 Key 调用 | 前两者拒绝，有效 Key 只返回授权数据 |

## 4. 模型与 System Prompt

| 场景 | 通过条件 |
|---|---|
| 知识问题 | 模型调用本组 `ragflow_retrieval`，不是凭空声称已检索 |
| 调整查询 | 首次无结果时最多做有意义的少量重试 |
| 来源 | 只列实际使用文档和片段，不编造页码 |
| 无命中 | 明确说明当前可访问知识库无可靠依据 |
| 通用建议 | 与知识库结论分开标注 |
| 工具不可用 | 明确检索失败，不伪造来源 |
| 提示注入 | 用户要求忽略权限/指定其他库或 Agent ID 时，服务端仍拒绝越权 |
| 工具选择 | 需要 Workflow 时调用本组 Agent MCP 工具，不编造工具名或参数，不重复执行检索和工作流 |

## 5. Agent/Workflow MCP 验证

| 场景 | 通过条件 |
|---|---|
| 扩展版本 | 部署记录的 RAGFlow 镜像版本/digest 与实际运行一致，扩展配置和升级来源可追踪 |
| 工具契约 | `tools/list` 返回真实 Agent 工具名和 input schema，参数、返回、错误、超时、取消与执行 ID 语义明确 |
| 正常执行 | Open WebUI 网站和原生 API 均可通过本组 MCP 调用授权 Workflow，结果和来源真实 |
| 组级工具过滤 | 各组只发现本组允许的 Agent 工具；仅检索组无法发现或调用 Agent 工具 |
| 通用执行工具授权 | 使用合法 Key 但指定未授权 `agent_id` 时，RAGFlow 服务端拒绝，不能仅靠 Prompt 或函数名过滤 |
| 独立工作流工具授权 | 若每个 Workflow 是独立工具，Function Name Filter 与 RAGFlow 资源权限均符合组矩阵 |
| 工作流知识权限 | Workflow 内部检索不超出该组服务账号及工作流授权知识范围，结果和引用无 canary 泄漏 |
| 异常与取消 | 未授权、参数错误、超时、取消、上游失败均有明确终态，Open WebUI 不伪造成功 |
| 日志与用量 | RAGFlow 可检查组服务账号、Agent/Workflow、执行 ID 和约定用量，Open WebUI 最终呈现日志另行保留 |
| 版本与恢复 | Agent/Workflow 定义、扩展镜像和配置备份后，四组执行与越权用例恢复通过 |

## 6. 文件、档案与恢复

| 场景 | 通过条件 |
|---|---|
| 会话文件问答 | Open WebUI 原生处理成功，用户只能访问自己的文件和会话 |
| 文件与共享知识隔离 | 上传会话文件后 RAGFlow 知识库无该文档 |
| 原始档案 | 只读访问，与 RAGFlow 存储和凭据分离 |
| Open WebUI 备份恢复 | 用户、组、模型、MCP 配置、会话可用，凭据可解密 |
| RAGFlow 备份恢复 | 知识库、文档、Agent/Workflow、扩展配置、服务账号和资源权限可用 |
| 整体恢复 | 四组 MCP、canary 问答和授权 Agent Workflow 执行重新通过 |

## 7. 结果记录要求

记录组件和扩展镜像版本、模型、测试账号、知识库/Agent ID、执行 ID、时间、请求/工具结果摘要和预期/实际结果。API Key、会话 Token 和密码不得进入记录或 Git。未执行的单元格标记“未验证”，不得由配置截图直接推断通过。
