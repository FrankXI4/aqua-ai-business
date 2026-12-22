export default function App() {
  return (
    <main>
      <header className="topbar">
        <a className="brand" href="/">AquaAI</a>
        <nav>
          <a href="#capabilities">能力</a>
          <a href="#consoles">管理控制台</a>
          <a href="#api">API 接入</a>
        </nav>
      </header>

      <section className="hero">
        <p className="eyebrow">水产领域知识服务 · 2.0</p>
        <h1>让团队获得有依据的水产 AI 答案</h1>
        <p className="lead">Open WebUI 原生对话与模型能力，结合 RAGFlow 知识检索。用户组、模型预设和知识库权限均由原生平台配置。</p>
        <div className="actions">
          <a className="primary" href="/openwebui/">用户登录</a>
          <a className="secondary" href="#consoles">管理控制台</a>
        </div>
      </section>

      <section id="capabilities" className="cards">
        <article><span>01</span><h2>知识问答</h2><p>模型按 System Prompt 引导调用 RAGFlow MCP，回答时标明来源文档与检索依据。</p></article>
        <article><span>02</span><h2>会话文件问答</h2><p>使用 Open WebUI 原生文件能力处理当前会话资料，文件不会自动进入 RAGFlow 共享知识库。</p></article>
        <article><span>03</span><h2>组级权限隔离</h2><p>用户组控制模型和 MCP 可见性，RAGFlow 服务账号控制最终可检索知识库。</p></article>
      </section>

      <section id="consoles" className="admin-page">
        <p className="eyebrow">原生管理入口</p>
        <h2>管理控制台</h2>
        <p className="lead">入口展示不代表授权。各控制台使用原生账号和权限独立鉴权，生产环境仅通过内网或 VPN 开放。</p>
        <div className="admin-grid">
          <a href="/openwebui/admin">Open WebUI Admin<span>用户、用户组、模型与 MCP 连接</span></a>
          <a href="http://localhost:8082/">RAGFlow Console<span>知识库、文档与检索服务账号</span></a>
          <a href="/archive/">原始档案<span>只读档案目录，与知识文件分离</span></a>
        </div>
      </section>

      <section id="api" className="api-panel">
        <div>
          <p className="eyebrow">Open WebUI 原生 API</p>
          <h2>外部系统使用同一套组级权限</h2>
          <p>每个集成使用独立非管理员服务账号，调用其用户组可见的模型预设。API Key 在 Open WebUI 原生设置中创建、轮换和撤销。</p>
        </div>
        <pre>{`curl ${window.location.origin}/api/v1/chat/completions \\
  -H "Authorization: Bearer sk-..." \\
  -H "Content-Type: application/json" \\
  -d '{"model":"aqua-business","messages":[{"role":"user","content":"水质如何管理？"}]}'`}</pre>
      </section>

      <footer>AquaAI 2.0 · Open WebUI + RAGFlow MCP · 内部 MVP</footer>
    </main>
  )
}
