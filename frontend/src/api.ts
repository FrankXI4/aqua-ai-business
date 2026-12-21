export interface ConsoleLink {
  id: string
  name: string
  url: string
}

export interface AdminBootstrap {
  userId: string
  businessGroup: string
  developerAccess: boolean
  consoleLinks: ConsoleLink[]
}

export async function getAdminBootstrap(): Promise<AdminBootstrap> {
  const response = await fetch('/api/v1/admin/bootstrap', {
    headers: { 'X-Aqua-User-Id': 'user-super' },
  })
  const body = await response.json()
  if (!response.ok) {
    throw new Error(body?.error?.message || '没有开发者权限')
  }
  return body
}
