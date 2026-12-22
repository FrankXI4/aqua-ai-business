# AquaAI 2.0 联调手册

## 1. 联调对象

2.0 不再联调身份内省、OpenAI 兼容聊天 Adapter 或三类自研契约。需要联调的原生依赖与 RAGFlow 内部扩展包括：

1. Open WebUI 的 OpenAI 兼容生成模型连接。
2. RAGFlow 的 Embedding/Rerank 模型配置。
3. Open WebUI → RAGFlow `/api/v1/mcp`。
4. 另一位开发者提供的 RAGFlow 内部 Agent HTTP→MCP 扩展及授权 Workflow。
5. Open WebUI 原生外部 API。

模型内部实现、推理运行时和模型效果调优仍由模型服务负责人负责。

## 2. 启动检查

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
curl http://localhost:8080/health
curl http://localhost:8082/
curl http://localhost:8081/internal/health
```

RAGFlow 初始化可能明显慢于门户和 Open WebUI。先检查官方依赖健康和资源使用，不要在未就绪时反复重建数据卷。

## 3. MCP 网络与协议

Open WebUI 容器内使用：

```text
http://ragflow-cpu:9380/api/v1/mcp
```

宿主机验证使用：

```text
http://localhost:9380/api/v1/mcp
```

必须是 Streamable HTTP POST，不是 `/sse`。认证为 `Authorization: Bearer <组级RAGFlow API Key>`。

宿主机执行：

```bash
RAGFLOW_API_KEY='<测试Key>' bash scripts/verify-mcp.sh
```

脚本依次验证 initialize、tools/list 和 `ragflow_retrieval`。上游原生工具包括：

```text
ragflow_retrieval
ragflow_list_datasets
ragflow_list_chats
```

部署另一位开发者的 RAGFlow 内部 Agent MCP 扩展后，`tools/list` 还必须包含实际 Agent/Workflow 执行工具。记录其真实名称、input schema、返回和错误结构，并按该 schema 增加真实执行验证；当前脚本只自动验证原生检索，不能据此宣称 Workflow 已通过。

## 4. 配置顺序

1. 在 RAGFlow 配置模型、三级知识库、Agent/Workflow、四个服务账号和资源权限，并部署固定版本的 Agent MCP 扩展镜像。
2. 用四个 Key 分别运行 MCP 验证，确认检索和 Agent 工具的服务端权限正确。
3. 在 Open WebUI 配置生成模型并隐藏底层模型。
4. 创建四组和四个 MCP 连接，设置组 Access，以及 `ragflow_retrieval` 加本组允许的 Agent MCP 工具过滤。
5. 创建四个模型预设，合并 System Prompt，绑定对应工具与组 Access。
6. 创建测试用户和外部服务账号，执行网站/API 权限矩阵。

完整字段见 `docs/openwebui-setup.md` 和 `openwebui/access-matrix.md`。

## 5. 故障定位

| 现象 | 优先检查 |
|---|---|
| MCP Failed to connect | 服务名、端口、`/api/v1/mcp`、Streamable HTTP、容器是否加入 ragflow 网络 |
| 401/403 | RAGFlow Key 是否有效、是否录入正确连接、是否已撤销 |
| Verify 成功但调用失败 | 用真实只读工具调用验证；Verify 不代表所有工具权限正确 |
| 看不到工具 | Open WebUI 组 Access、模型预设 Tools、Function Name Filter List |
| 看不到模型 | 模型预设 Access、底层模型连接、用户组 |
| 模型不检索 | 底层模型工具调用能力、System Prompt、默认 Tools 绑定 |
| Agent 工具不存在 | 扩展镜像版本/digest、RAGFlow 内部适配注册、tools/list 和 Function Name Filter List |
| Agent 执行失败/越权 | input schema、Agent ID、组服务账号资源权限、扩展日志、超时与取消语义 |
| 越权召回 | 立即停用对应连接，检查组服务账号知识库权限及是否共用高权限 Key |
| 引用缺失 | 检查 MCP chunks 原始返回和模型答案；当前不承诺专用引用 UI |
| 文件未进入 RAGFlow | 这是设计边界；会话文件由 Open WebUI 处理 |
| 保存连接重启后失效 | `WEBUI_SECRET_KEY` 是否固定并正确备份 |

## 6. 真实验收

按 `docs/test-matrix.md` 执行四组 × 三级知识 × 网站/API 的矩阵，并验证授权 Agent/Workflow 执行与越权、文件、无命中、模型工具选择、Key 轮换和撤销。保留脱敏证据，不把 Mock、原生检索成功或静态配置结果写成 Agent Workflow 验收通过。

## 7. 生产切换

- 替换所有示例密码和 Key，固定并备份 `WEBUI_SECRET_KEY`。
- 公网仅开放经评审的 HTTPS 门户/Open WebUI 入口。
- RAGFlow 控制台、API、数据库和索引不直接暴露公网。
- 保持相同镜像与配置结构，仅替换环境地址和凭据。
- 完成备份恢复和 ARM64 验证后再切换流量。
