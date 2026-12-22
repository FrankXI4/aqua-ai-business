# RAGFlow 部署来源与 AquaAI 本地调整

本目录来自 [infiniflow/ragflow](https://github.com/infiniflow/ragflow) `v1.1.0`（tag commit `43ee1ef65c11b15f6979c7a487fed7cc47a3da98`）的 `docker/` 目录，许可证保存在 `LICENSE`。

保留官方 Compose、配置模板和启动脚本，不自行实现 RAGFlow。官方部署说明见本目录 `README.md`，MCP 使用 [Use RAGFlow as an MCP Server](https://ragflow.io/docs/use_ragflow_as_mcp_server)。

AquaAI 2.0 的本地调整：

- 官方 `.env` 转为 `.env.example`，真实本地配置不提交。
- 默认镜像固定为 `infiniflow/ragflow:v1.1.0`。
- Web 控制台改为 `127.0.0.1:8082`，HTTPS 改为 `127.0.0.1:8443`。
- Go API 和 Admin API 分别绑定 `127.0.0.1:9380`、`127.0.0.1:9381`。
- 基线 Elasticsearch、MySQL、MinIO、Kvrocks 和 NATS 主机端口绑定 `127.0.0.1`。
- 默认关闭 RAGFlow 公开注册。
- 使用内置 `POST /api/v1/mcp`，不启用额外 MCP listener 或 mcpo。
- 根目录 `compose.yaml` 通过 Compose include 加载本目录，并让 Open WebUI 加入 `ragflow` 内部网络。

另一位开发者的 Agent HTTP→MCP 扩展不包含在上游 `v1.1.0` 中。交付扩展后，应使用其提供的固定镜像版本/digest替换部署环境 `RAGFLOW_IMAGE`，记录来源、配置和工具 schema，并重新执行检索、Agent Workflow、四组权限及 ARM64 验证。本目录不存放扩展实现，也不使用未追踪的 `latest`。

升级 RAGFlow 时必须同步整个上游 `docker/` 目录，重新应用并审查上述调整，再执行 Compose、MCP、Agent Workflow、权限和 ARM64 验证。
