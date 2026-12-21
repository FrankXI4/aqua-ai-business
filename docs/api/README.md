# API Contracts and Mock

本目录包含身份、聊天、ID 关联三类契约初稿，以及用户业务 bootstrap 契约。版本均为 `0.1.0-draft`，需另一位 AI 后端开发者确认后冻结。

## 文件

- `identity-openapi.yaml`：身份内省接口，业务端实现真实接口。
- `chat-contract.md`：OpenAI 兼容聊天、SSE、引用和错误约定，AI 后端实现真实接口。
- `id-correlation.yaml`：requestId、用户会话和 Harness 执行 ID 关联。
- `user-business-openapi.yaml`：bootstrap 与 admin bootstrap。
- `errors.yaml`：统一错误结构和建议错误码。
- `examples/`：契约请求、响应和 SSE 示例。

## 本地验证

在 WSL Ubuntu 的项目目录执行：

```bash
docker compose up --build --abort-on-container-exit --exit-code-from contract-tests contract-tests
docker compose down
```

测试通过真实 Docker 网络调用 Mock，覆盖四角色身份、停用和多用户组拒绝、开发者权限、聊天、引用、SSE 和 ID 关联。

## 联调边界

- Mock 仅用于开发，不是 AI 后端实现。
- `X-Aqua-User-Id` 仅用于 Mock 用户业务接口；真实接口从 Open WebUI 会话获取身份。
- 真实服务通过 `AI_CHAT_BASE_URL` 和 `USER_IDENTITY_BASE_URL` 接入。
- 契约变更必须同步示例、Mock 和契约测试。
