# Open WebUI 2.0 配置资产

本目录只包含原生配置说明和 System Prompt，不包含身份内省、权限映射或 MCP 代理代码。

- `docs/openwebui-setup.md`：完整初始化步骤。
- `access-matrix.md`：用户组、模型预设、MCP 连接和 RAGFlow 服务账号的对应关系。
- `prompts/common.md`：所有模型预设共用的检索与回答规则。
- `prompts/{super,management,business,guest}.md`：各组补充说明，不是安全边界。

配置在 Open WebUI 原生管理界面完成。修改 Prompt 后必须重新执行工具调用、引用和四组权限测试。
