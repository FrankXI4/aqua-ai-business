# Open WebUI 业务配置

本目录只保存用户业务侧 Open WebUI 配置，不包含 AI 后端实现。

开发环境使用以下原则：

- `ENABLE_SIGNUP=false`：不开放公众注册。
- `DEFAULT_USER_ROLE=pending`：新用户需超管批准。
- `ENABLE_API_KEYS=true`：允许原生真实 API Key。
- 用户和用户组由超管在原生 Admin 中维护。
- 外部集成使用独立非 Admin 服务账号。
- 原生 API 端点只开放所需模型、聊天、文件和 RAG 路径。

真实身份接入通过用户业务服务的 `IDENTITY_PROVIDER=openwebui` 配置。开发骨架默认使用 `mock`，避免在 Open WebUI 版本和组 ID 尚未确认前硬编码身份数据。
