# 原生访问配置矩阵

| Open WebUI 用户组 | 模型预设 ID | MCP Connection ID | RAGFlow 服务账号 | 知识库范围 |
|---|---|---|---|---|
| `super` | `aqua-super` | `aqua_super_kb` | `svc_owui_super` | 通用、业务、内部 |
| `management` | `aqua-management` | `aqua_management_kb` | `svc_owui_management` | 通用、业务、内部 |
| `business` | `aqua-business` | `aqua_business_kb` | `svc_owui_business` | 通用、业务 |
| `guest` | `aqua-guest` | `aqua_guest_kb` | `svc_owui_guest` | 仅通用 |

每行是一个完整授权单元：模型预设只绑定同行 MCP 连接，MCP 连接只使用同行 RAGFlow API Key，模型和 MCP 的 Access 只授予同行用户组，RAGFlow 服务账号同时获得目标知识库和 Agent/Workflow 资源。

除本表知识范围外，部署时必须为每组维护允许执行的 Agent/Workflow 清单，记录实际名称、ID、对应 MCP 工具名和负责人。该清单的授权在 RAGFlow 服务端执行；在扩展工具名和实际工作流清单交付前，不得视为配置完成。

- 每个普通用户只加入一个业务用户组，避免增量权限叠加。
- 四个连接都使用 `http://ragflow-cpu:9380/api/v1/mcp`，但 Connection ID 和 API Key 不同。
- 四个连接的 Function Name Filter List 至少包含 `ragflow_retrieval` 和实际 Agent MCP 工具名；若某组不允许执行 Workflow/Agent，则该组只保留 `ragflow_retrieval`。
- Agent 工具名以扩展后的 `tools/list` 为准。若为每个 Workflow 暴露独立工具，可按工具名过滤；若使用通用执行工具，必须在 RAGFlow 侧限制服务账号可执行的 Agent/Workflow 资源。
- System Prompt 只引导模型行为，不能替代任何一层资源访问控制。
- RAGFlow 运行日志默认归因到组服务账号；终端用户对话归因在 Open WebUI。
