# 另一位开发者契约确认清单

请将以下材料交给 AI 后端开发者确认：

- `docs/api/identity-openapi.yaml`
- `docs/api/chat-contract.md`
- `docs/api/id-correlation.yaml`
- `docs/api/errors.yaml`
- `docs/api/examples/`
- `docs/ai-backend-integration.md`
- `docs/integration-runbook.md`

需要对方明确：

1. 契约版本及是否存在字段差异。
2. 聊天真实接口地址、认证方式、SSE 和错误终态。
3. 身份内省请求中稳定用户 ID 和 requestId 的来源。
4. 引用 `aqua_citations` 的格式是否与 Harness 原生能力一致。
5. requestId、Open WebUI 会话 ID、Harness 会话/执行 ID 的关联方式。
6. 内部网络、开发凭据和 Mock 切换方式。
7. Harness 原生用量 API 路径、字段、凭据和 VPN/IP 白名单要求。
8. 四角色与三级知识的联调结果。

业务端已实现的真实身份接口：

```http
POST /internal/v1/identity/introspect
Authorization: Bearer <AI_INTERNAL_SERVICE_TOKEN>
Content-Type: application/json
```

对方不需要向业务端提供模型格式、推理参数或模型内部部署说明。
