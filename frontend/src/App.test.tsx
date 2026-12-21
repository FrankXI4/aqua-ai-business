import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'

const adminResponse = {
  userId: 'user-super',
  businessGroup: 'super',
  developerAccess: true,
  consoleLinks: [{ id: 'openwebui', name: 'Open WebUI Admin', url: '/openwebui/admin' }],
}

describe('App', () => {
  afterEach(() => {
    cleanup()
    vi.unstubAllGlobals()
  })

  it('renders portal and native API information', () => {
    render(<App />)
    expect(screen.getByRole('heading', { name: /让团队获得有依据/ })).toBeInTheDocument()
    expect(screen.getByText('Open WebUI 原生 API')).toBeInTheDocument()
  })

  it('loads developer console through the business API', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => adminResponse })
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    fireEvent.click(screen.getByRole('button', { name: '开发者登录' }))
    await waitFor(() => expect(screen.getByText('业务管理后台')).toBeInTheDocument())
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/admin/bootstrap', {
      headers: { 'X-Aqua-User-Id': 'user-super' },
    })
  })
})
