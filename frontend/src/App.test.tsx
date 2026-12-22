import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import App from './App'

describe('App', () => {
  afterEach(cleanup)

  it('renders portal and native API information', () => {
    render(<App />)
    expect(screen.getByRole('heading', { name: /让团队获得有依据/ })).toBeInTheDocument()
    expect(screen.getByText('Open WebUI 原生 API')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: '用户登录' })).toHaveAttribute('href', '/openwebui/')
  })

  it('links native consoles without a custom business API', () => {
    render(<App />)
    expect(screen.getByRole('link', { name: /Open WebUI Admin/ })).toHaveAttribute('href', '/openwebui/admin')
    expect(screen.getByRole('link', { name: /RAGFlow Console/ })).toHaveAttribute('href', 'http://localhost:8082/')
    expect(screen.getByText(/入口展示不代表授权/)).toBeInTheDocument()
  })
})
