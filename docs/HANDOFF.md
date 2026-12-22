# AquaAI 2.0 项目交接

## 1. 当前状态

当前 2.0 版本已定稿并冻结在 `v2.0-ragflow-mcp` 分支，后续需求或架构变更另行评审。定稿范围是架构、骨架、原生配置和验收约定；RAGFlow Agent MCP 扩展交付及其实际验证仍按第 6 节跟踪，不视为已完成。

2.0 工作目录为 `D:\Dev projects\aqua-ai-business-2.0`，Git 分支为 `v2.0-ragflow-mcp`。旧目录 `D:\Dev projects\aqua-ai-business` 和 `master` 未修改。

本轮已完成架构与骨架改造：

- 固定 Open WebUI `v0.14.3`、RAGFlow `v1.1.0`。
- 引入 RAGFlow 官方 `v1.1.0` Docker 部署目录。
- Open WebUI 与 RAGFlow 使用内部 Docker 网络，原生 `/api/v1/mcp` 直连。
- 删除 user-service、PostgreSQL、身份内省、聊天/身份 Mock、自研契约与契约测试。
- 门户改为静态页面和原生控制台链接，不再调用自研业务 API。
- 提供四组访问矩阵、公共/分组 System Prompt、原生配置手册和 MCP 验证脚本。
- 2.0 使用独立数据卷，不默认复用旧 Open WebUI 数据。

## 2. 已确认架构边界

1. RAGFlow 原生 MCP 承担知识检索；另一位开发者在 RAGFlow 内部提供 Agent HTTP→MCP 扩展，使授权 Workflow/Agent 经同一连接执行。
2. System Prompt 引导模型选择绑定的检索或 Agent MCP 工具；模型预设 Tools 负责默认加载。
3. 每组一个模型预设、一个 MCP 连接、一个 RAGFlow 服务账号/API Key。
4. Open WebUI 与 RAGFlow 之间不增加独立中间层；Agent 适配代码和扩展镜像由另一位开发者负责，本仓库不实现。
5. 会话文件由 Open WebUI 原生处理，不自动传给 RAGFlow。
6. 完全删除自研业务后端，接受组级而非逐用户 RAGFlow 日志归因。
7. Open WebUI 生成与 RAGFlow 检索/Agent 执行日志分别保留，不开发统一用量或审计层。

## 3. 启动与配置

```bash
cp .env.example .env
cp deploy/ragflow/.env.example deploy/ragflow/.env
# 修改两个 .env 的密钥和密码
docker compose up -d --build
```

然后严格执行 `docs/openwebui-setup.md`。仅启动容器不等于四组权限、模型工具调用或真实问答已配置完成。

## 4. 验证命令

```bash
bash scripts/verify.sh
RAGFLOW_API_KEY='<组级测试Key>' bash scripts/verify-mcp.sh
bash scripts/verify-arm64.sh
```

`verify.sh` 覆盖 Compose、门户/容器骨架和无 Key MCP 拒绝；设置根 `.env` 的 `RAGFLOW_API_KEY` 后，还覆盖真实 initialize 和工具发现。`verify-mcp.sh` 进一步执行原生检索。Agent Workflow 的工具发现和真实执行需要扩展镜像及其实际 schema，当前脚本不能替代该验收。

## 5. 验证记录

| 验证项 | 当前结果 |
|---|---|
| `docker compose config --quiet` | 通过；RAGFlow profiles、内部网络和依赖正确展开 |
| Shell 脚本 `bash -n`、E2E Python 语法编译 | 通过 |
| `bash scripts/verify.sh` | 通过；真实容器 E2E `7 passed, 1 skipped`，前端 `2 passed`，生产构建成功 |
| RAGFlow/Open WebUI 全量启动 | 通过；MySQL、Elasticsearch、MinIO、Kvrocks、NATS 和 Open WebUI 健康，RAGFlow 控制台与 MCP 无 Key 拒绝可用 |
| 真实浏览器入口 | AquaAI 门户、Open WebUI 初始化页、RAGFlow 登录页均通过 |
| MCP 正向 initialize/tools/list/retrieval | 1 项 E2E 跳过；需要真实组级 API Key，不能记为已通过 |
| Agent MCP 扩展与 Workflow 执行 | 未验证；等待另一位开发者提供扩展镜像、真实工具 schema 和授权 Agent/Workflow |
| 四组真实模型和权限矩阵 | 未验证，需要实际服务账号、生成模型和三级知识库配置 |
| 自研前端与 E2E 镜像 ARM64 构建 | 均通过 |
| 上游 Open WebUI ARM64 | 已确认 `v0.14.3` manifest 包含 `linux/arm64` |
| 上游 RAGFlow 及依赖 ARM64 | 未完整验证；Docker Hub manifest 查询网络超时 |
| 敏感配置/运行时产物检查 | `.env`、node_modules、dist 均被忽略，示例配置可提交 |

验证过程中修正了完整依赖启动、Open WebUI 隐式本地下载 Embedding、CORS 和两条不符合原生行为的测试断言。前端 `npm ci` 仍报告 2 个 high severity 依赖审计项，本轮未使用 `npm audit fix --force` 扩大依赖变更范围。

真实四组用户、真实生成模型、canary 权限矩阵、会话文件和 API Key 生命周期必须由具备相应凭据的环境执行，不能由静态配置推断为通过。

## 6. 未决事项

1. RAGFlow 内部 Agent HTTP→MCP 扩展的镜像版本/digest、配置、真实工具名、input schema、返回/错误、超时/取消、来源与执行日志契约。
2. 生成模型的 OpenAI 兼容地址、工具调用能力和原生连接配置。
3. 四个 RAGFlow 服务账号、API Key、三级知识库和 Agent/Workflow 实际授权。
4. 四组网站与 API 的 canary 越权和授权/未授权 Workflow 执行测试。
5. MCP 检索与 Agent 结果在目标 Open WebUI 版本中的实际引用展示效果。
6. Open WebUI 会话文件的 Embedding 模型、格式、隔离和清理验证。
7. ARM64 的 RAGFlow 扩展及全部依赖镜像检查。
8. 生产 HTTPS、VPN/控制台访问策略和备份恢复演练。

## 7. 开发约束

- 所有后续改动只在 2.0 工作目录和分支进行。
- 不恢复身份内省、权限映射、外部 HarnessAdapter 或聊天代理；RAGFlow 内部 Agent MCP 扩展由另一位开发者交付。
- 不把 System Prompt 当成权限边界。
- 不在门户中实现登录、权限、检索、文件解析或引用逻辑。
- RAGFlow 升级按 `deploy/ragflow/AQUA.md` 同步上游并重新验证。
