# AquaAI 2.0

AquaAI 2.0 是水产领域内部 AI 知识工作台。新版删除身份内省、权限映射、HarnessAdapter、聊天 Mock 和自研业务后端，直接使用：

```text
Open WebUI 用户组
  → 组可见的模型预设（System Prompt + 默认 MCP 工具）
  → 组专属 MCP 连接与 RAGFlow API Key
  → RAGFlow 服务账号可见的知识库与 Agent/Workflow
```

Open WebUI 所连接的模型负责工具选择、调用和最终呈现。RAGFlow 负责知识文档、索引与检索；另一位开发者在 RAGFlow 内部提供 Agent HTTP 接口到 MCP 的适配，使已授权 Workflow/Agent 也能通过同一 MCP 连接执行。本仓库只维护配置和验收文档，不实现该 RAGFlow 内部扩展。

## 技术基线

- Open WebUI `v0.14.3`
- RAGFlow `v1.1.0`，使用官方 Docker 部署文件
- 原生 MCP Streamable HTTP：`POST /api/v1/mcp`
- React + TypeScript + Vite，仅用于静态门户
- Nginx、Docker Compose、Pytest、Vitest
- Windows + WSL2 开发，同一配置支持 Linux/ARM64

## 目录

```text
frontend/          静态官网、原生控制台入口
openwebui/         用户组、模型预设、MCP 配置说明与 System Prompt
deploy/ragflow/    RAGFlow v1.1.0 官方部署文件
deploy/user-side/  Nginx 与原始档案配置
docs/              需求、架构、配置与验证文档
scripts/           构建和验证脚本
tests/             门户与原生 MCP 端到端测试
```

## 初始化

在 Ubuntu 24.04（WSL2）的 2.0 项目目录执行：

```bash
cp .env.example .env
cp deploy/ragflow/.env.example deploy/ragflow/.env
```

修改两个 `.env` 中的开发密钥和密码。RAGFlow 对 CPU、内存和磁盘有较高要求，资源限制见其官方文档。

启动：

```bash
docker compose up -d --build
```

主要入口：

- 官网：`http://localhost:8081/`
- Open WebUI：`http://localhost:8080/`
- RAGFlow：`http://localhost:8082/`
- 原始档案：`http://localhost:8081/archive/`
- RAGFlow MCP 仅内部使用：`http://ragflow-cpu:9380/api/v1/mcp`

首次启动后必须按 `docs/openwebui-setup.md` 配置模型连接、四个用户组、四个 MCP 连接和四个模型预设。未配置前只能证明容器骨架可用，不能视为真实问答或权限验收通过。

## 验证

```bash
bash scripts/verify.sh
```

配置测试用 RAGFlow API Key 后，可执行真实 MCP 初始化、工具发现和检索：

```bash
export RAGFLOW_API_KEY='<测试服务账号Key>'
bash scripts/verify-mcp.sh
```

ARM64 构建与镜像检查：

```bash
bash scripts/verify-arm64.sh
```

停止：

```bash
docker compose down
```

2.0 默认使用独立数据卷，不挂载或修改 1.0 的 Open WebUI 数据。镜像由 Docker 缓存自动复用；数据迁移必须先备份并单独评审。

## 文档

- `docs/HANDOFF.md`
- `docs/requirements/mvp-functional-list.md`
- `docs/architecture/system-architecture.md`
- `docs/openwebui-setup.md`
- `docs/integration-runbook.md`
- `docs/test-matrix.md`
- `docs/raw-archive.md`
