# Open WebUI 用户与原生 API 配置

## 首次初始化

1. 打开 `http://localhost:8080`。
2. 按 Open WebUI 原生引导创建首位管理员，不要使用项目示例密码作为生产密码。
3. 确认 `Settings → Authentication` 中禁止公开注册，新用户默认角色为 `pending`。
4. 确认 API Keys 全局开关已启用。

Compose 已设置：`ENABLE_SIGNUP=false`、`DEFAULT_USER_ROLE=pending`、`ENABLE_API_KEYS=true`。

## 用户组

在 Admin → Groups 中建立以下业务用户组：

| 用户组 | 知识范围 | 管理入口 |
|---|---|---|
| `super` | 全部 | 开发者管理后台 |
| `management` | 全部 | 无 |
| `business` | 通用和业务 | 无 |
| `guest` | 通用 | 无 |

- 每个普通用户只加入一个业务用户组。
- 新批准用户默认加入 `guest`，再按需调整。
- 不使用个人例外授权，避免 Open WebUI 增量权限叠加造成越权。
- 使用 Access Preview 检查实际资源访问结果。

## 外部集成账号

每个外部系统单独创建一个非 Admin 服务账号：

1. 创建账号并加入所需业务用户组。
2. 为该账号或专用 API 用户组开启 API Keys 功能权限。
3. 在 Profile → API keys → Secrets 中创建 Key。
4. Key 只在创建时完整显示，应复制到外部系统的密钥管理中。
5. 在 Authentication → API Key Endpoint Restrictions 中只开放实际需要的模型、聊天、文件和 RAG 路径。

推荐最小端点：

```text
/api/models
/api/v1/chat/completions
```

只有需要文件或知识库能力时才增加对应原生路径。不要开放用户管理、账号安全或 Harness 管理路径。

## 验证

- 服务账号无权限访问管理后台。
- API Key 替换后旧 Key 立即失效。
- 删除 Key 后调用返回 401。
- 停用或归档账号后，API Key 不再可用。
- 网站和 API 的知识范围一致。
- 未携带 Key 调用 `/api/models` 返回 401。

## 身份接入

开发环境默认 `IDENTITY_PROVIDER=mock`。真实接入前需要确认当前 Open WebUI 版本的用户查询接口、组名称或组 ID，然后设置：

```dotenv
IDENTITY_PROVIDER=openwebui
AUTH_MODE=openwebui
OPENWEBUI_BASE_URL=http://openwebui:8080
OPENWEBUI_ADMIN_API_KEY=<原生最小可用管理凭据>
OPENWEBUI_GROUP_SUPER=super
OPENWEBUI_GROUP_MANAGEMENT=management
OPENWEBUI_GROUP_BUSINESS=business
OPENWEBUI_GROUP_GUEST=guest
```

该管理凭据只用于服务端身份查询，不进入前端，也不交给外部 API 调用方。
