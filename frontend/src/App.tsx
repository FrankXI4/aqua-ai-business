import { useState } from 'react'
import { AdminBootstrap, getAdminBootstrap } from './api'

export default function App() {
  const [admin, setAdmin] = useState<AdminBootstrap | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function openAdmin() {
    setLoading(true)
    setError('')
    try {
      setAdmin(await getAdminBootstrap())
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : '管理入口加载失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="/">AquaAI</a>
        <nav>
          <a href="#capabilities">能力</a>
          <a href="#api">API 接入</a>
        </nav>
      </header>

      {!admin ? (
        <>
          <section className="hero">
            <p className="eyebrow">水产领域知识服务</p>
            <h1>让团队获得有依据的水产 AI 答案</h1>
            <p className="lead">单模型问答、共享知识库、会话文件问答和固定知识权限，面向内部团队的轻量 AI 工作台。</p>
            <div className="actions">
              <a className="primary" href="/openwebui/">用户登录</a>
              <button className="secondary" onClick={openAdmin} disabled={loading}>
                {loading ? '验证中…' : '开发者登录'}
              </button>
            </div>
            {error && <p role="alert" className="error">{error}</p>}
          </section>

          <section id="capabilities" className="cards">
            <article><span>01</span><h2>知识问答</h2><p>自动检索当前角色可见知识，并展示来源文档和命中片段。</p></article>
            <article><span>02</span><h2>文件问答</h2><p>在当前会话上传文本类资料，由 AI 后端原生能力完成解析与回答。</p></article>
            <article><span>03</span><h2>权限隔离</h2><p>通用、业务、内部三级知识范围，权限由后端统一确认。</p></article>
          </section>

          <section id="api" className="api-panel">
            <div>
              <p className="eyebrow">Open WebUI 原生 API</p>
              <h2>外部系统也可以正常调用</h2>
              <p>每个集成使用独立的非管理员服务账号。API Key 继承账号和用户组权限，可在 Open WebUI 个人设置中创建、替换和删除。</p>
            </div>
            <pre>{`curl ${window.location.origin}/api/v1/chat/completions \\
  -H "Authorization: Bearer sk-..." \\
  -H "Content-Type: application/json" \\
  -d '{"model":"aquaculture-default","messages":[{"role":"user","content":"水质如何管理？"}]}'`}</pre>
          </section>
        </>
      ) : (
        <section className="admin-page">
          <p className="eyebrow">开发者工作台</p>
          <h1>业务管理后台</h1>
          <p>当前用户：{admin.userId} · {admin.businessGroup}</p>
          <div className="admin-grid">
            {admin.consoleLinks.map((link) => (
              <a key={link.id} href={link.url}>{link.name}<span>打开控制台 →</span></a>
            ))}
          </div>
          <button className="secondary" onClick={() => setAdmin(null)}>返回官网</button>
        </section>
      )}
      <footer>AquaAI · 内部 MVP · 无硬性 SLA</footer>
    </main>
  )
}
