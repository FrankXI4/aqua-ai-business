# AI 后端真实接口切换与联调手册

## 1. 联调前置条件

向另一位开发者获取：

- 身份、聊天、ID 关联契约的确认版本。
- 契约参考 Mock、请求示例和错误示例。
- 聊天真实接口地址和健康检查。
- 内部服务认证方式及开发凭据。
- Harness 原生用量接口文档及访问路径。
- 引用、SSE 和 ID 关联样例。

模型格式、推理运行时和模型内部部署不属于业务端联调内容。

## 2. 环境变量

```dotenv
AI_CHAT_BASE_URL=http://localhost:9000
USER_IDENTITY_BASE_URL=http://localhost:9100
AI_INTERNAL_SERVICE_TOKEN=dev-internal-token
OPENWEBUI_BASE_URL=http://localhost:8080
REQUEST_ID_HEADER=X-Request-Id
```

- `AI_CHAT_BASE_URL` 指向 AI 后端聊天 Mock 或真实接口。
- `USER_IDENTITY_BASE_URL` 指向业务端身份内省真实接口。
- 内部服务 Token 与 Open WebUI 原生外部 API Key 完全不同。
- 生产密钥只放在部署环境，不提交 Git。

## 3. 切换顺序

1. 启动业务服务和统一 Mock：`docker compose up -d --build`。
2. 执行 `scripts/verify.sh`，确认 Mock 场景全部通过。
3. 将业务端身份内省地址提供给 AI 后端，并要求其实际调用成功。
4. 将 `AI_CHAT_BASE_URL` 切换为对方真实聊天接口。
5. 重新执行契约测试、权限矩阵和 SSE 测试。
6. 用同一个 `X-Request-Id` 对照 Open WebUI、用户业务 API、AI 中间层和 Harness 日志。
7. 外部平台按原生文档直接拉取 Harness 用量，不经过业务端统计服务。

## 4. 常用检查

```bash
curl http://localhost:9100/internal/health
curl http://localhost:9100/internal/ready
curl http://localhost:9000/internal/health
curl http://localhost:8080/health
curl http://localhost:8081/internal/health
```

身份内省示例：

```bash
curl -X POST http://localhost:9100/internal/v1/identity/introspect \
  -H "Authorization: Bearer dev-internal-token" \
  -H "Content-Type: application/json" \
  -d '{"userId":"user-business","requestId":"req-manual-check"}'
```

## 5. 故障定位

| 现象 | 优先检查 |
|---|---|
| 401 | Open WebUI 会话、API Key 或内部服务 Token 是否使用错误 |
| 403 | 用户是否激活、是否 Pending、是否有开发者权限或 API Keys 功能权限 |
| 404 | 用户 ID、接口路径、Open WebUI 版本或反向代理路径是否匹配 |
| 409 | 用户是否加入多个业务用户组 |
| 身份内省失败 | AI 后端能否访问 `USER_IDENTITY_BASE_URL`，内部网络与服务凭据是否正确 |
| SSE 中断 | requestId、上游超时、Harness 状态和流式终态是否一致 |
| 引用缺失 | Harness 原生返回和聊天契约的 `aqua_citations` 是否一致 |
| 权限不一致 | Open WebUI 用户组、身份内省结果和 AI 中间层 KnowledgeScope 是否一致 |
| 用量无法拉取 | VPN/IP 白名单、Nginx 原生路径、Harness 凭据和原生字段是否匹配 |

## 6. Mac 验证

Windows 与 Mac 使用同一业务代码和 Dockerfile。部署时只替换环境变量，验证：

- 业务镜像支持 `linux/arm64`。
- Open WebUI、用户业务 API、PostgreSQL 和 Nginx 正常启动。
- `AI_CHAT_BASE_URL` 与 `USER_IDENTITY_BASE_URL` 指向正确服务。
- 原生 API、契约测试和端到端测试通过。
- 模型内部验证由 AI 后端独立完成。
