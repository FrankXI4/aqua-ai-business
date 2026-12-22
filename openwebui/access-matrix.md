# 原生访问配置矩阵

| Open WebUI 用户组 | 模型预设 ID | MCP Connection ID | RAGFlow 服务账号 | 知识库范围 |
|---|---|---|---|---|
| `super` | `aqua-super` | `aqua_super_kb` | `svc_owui_super` | 通用、业务、内部 |
| `management` | `aqua-management` | `aqua_management_kb` | `svc_owui_management` | 通用、业务、内部 |
| `business` | `aqua-business` | `aqua_business_kb` | `svc_owui_business` | 通用、业务 |
| `guest` | `aqua-guest` | `aqua_guest_kb` | `svc_owui_guest` | 仅通用 |

每行是一个完整授权单元：模型预设只绑定同行 MCP 连接，MCP 连接只使用同行 RAGFlow API Key，模型和 MCP 的 Access 只授予同行用户组。

- 每个普通用户只加入一个业务用户组，避免增量权限叠加。
- 四个连接都使用 `http://ragflow-cpu:9380/api/v1/mcp`，但 Connection ID 和 API Key 不同。
- 四个连接的 Function Name Filter List 均设置为 `ragflow_retrieval`。
- System Prompt 只引导模型行为，不能替代任何一层资源访问控制。
- RAGFlow 运行日志默认归因到组服务账号；终端用户对话归因在 Open WebUI。
