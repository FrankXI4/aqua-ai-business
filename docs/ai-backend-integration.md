# 模型与 RAGFlow Agent MCP 接入说明

AquaAI 2.0 不再有 AI 后端聊天契约、身份内省客户端或外部 HarnessAdapter。模型服务和 RAGFlow Agent MCP 扩展均由对应 AI 开发者提供，本仓库不实现其内部代码。

## 生成模型

提供给 Open WebUI 原生 OpenAI 兼容连接：

- API Base URL 和服务端凭据。
- 固定模型名称。
- 流式聊天能力。
- 原生工具调用/function calling 能力。
- 上下文、输出限制和已知兼容性问题。

Open WebUI 用四个模型预设复用同一生成模型，分别绑定 System Prompt 和组级 RAGFlow MCP 工具。模型服务不接收也不计算业务用户组或 KnowledgeScope。

## Open WebUI 会话文件 Embedding

Open WebUI 原生文件问答也需要 Embedding。2.0 默认 `EMBEDDING_ENGINE=openai`，避免首次启动隐式下载本地 SentenceTransformers。部署方必须在首次启动前设置 `OPENWEBUI_EMBEDDING_MODEL`，或在 Settings → Documents 配置真实模型；未配置前不代表文件问答可用。

## Embedding 与 Rerank

RAGFlow 知识库配置所需模型由部署管理员在 RAGFlow 原生 Model Providers 中维护。模型服务负责人提供兼容接口、模型名和凭据，业务仓库不实现向量检索。

## RAGFlow Agent HTTP→MCP 扩展

另一位开发者在 RAGFlow 内部将 Agent HTTP 接口适配为 MCP 工具，Open WebUI 仍只连接 RAGFlow `/api/v1/mcp`，中间不增加独立服务。该扩展交付前必须提供：

- 包含扩展的 RAGFlow 镜像版本/digest、配置项和升级方式。
- `tools/list` 中的真实工具名、说明和 input schema。
- Agent/Workflow ID、用户输入、会话/执行 ID、超时、取消、错误和返回结果的语义。
- 来源、Token/用量和执行日志的返回或查询方式。
- 组级 RAGFlow API Key 如何映射到可执行 Agent/Workflow 资源，以及服务端越权测试结果。

若一个通用工具通过 `agent_id` 执行多个工作流，Open WebUI 的 Function Name Filter 不能区分各个工作流，必须由 RAGFlow 资源权限执行限制。若每个工作流暴露为独立 MCP 工具，才可同时按工具名进行组级过滤。

## 联调与验收

1. 先由模型服务负责人完成原生接口自测。
2. Open WebUI 验证流式生成和工具调用。
3. RAGFlow 验证文档索引与检索。
4. 联合执行 `docs/test-matrix.md` 的 System Prompt、Agent Workflow、canary 权限和异常场景。

模型格式、量化、推理框架、GPU/内存调优和模型内部部署不属于本仓库。不得要求恢复聊天代理或身份内省来解决模型连接问题。
