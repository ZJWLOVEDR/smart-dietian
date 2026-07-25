export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  image_url?: string
}

export interface ChatRequest {
  message: string
  image_url?: string | null
  thread_id: string
}

export interface Session {
  thread_id: string
  user_id: string
  biz_type: string
  name: string
  created_at: string
  updated_at: string
}

const API_BASE = '/api/v1'

async function ensureOk(res: Response): Promise<Response> {
  if (!res.ok) {
    let message = `HTTP ${res.status}`
    try {
      const body = await res.json()
      if (body.detail) message = String(body.detail)
    } catch {
      // Keep the status-based fallback.
    }
    throw new Error(message)
  }
  return res
}

export async function streamChat(
  req: ChatRequest,
  onChunk: (text: string) => void,
  signal?: AbortSignal
): Promise<void> {
  const res = await ensureOk(await fetch(`${API_BASE}/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
    signal,
  }))
  if (!res.body) throw new Error('Streaming is not supported by this browser')

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  while (true) {
    const { done, value } = await reader.read()
    if (done) {
      const remainder = decoder.decode()
      if (remainder) onChunk(remainder)
      break
    }
    onChunk(decoder.decode(value, { stream: true }))
  }
}

export async function getMessages(threadId: string): Promise<ChatMessage[]> {
  const res = await ensureOk(
    await fetch(`${API_BASE}/chat/messages?thread_id=${encodeURIComponent(threadId)}`)
  )
  const data = await res.json()
  return data.messages ?? []
}

export async function listSessions(userId: string): Promise<Session[]> {
  const res = await ensureOk(
    await fetch(`${API_BASE}/sessions?user_id=${encodeURIComponent(userId)}&biz_type=diet`)
  )
  return res.json()
}

export async function createSession(userId: string, name = '新对话'): Promise<Session> {
  const res = await ensureOk(await fetch(`${API_BASE}/sessions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ user_id: userId, biz_type: 'diet', name }),
  }))
  return res.json()
}

export async function deleteSession(threadId: string): Promise<void> {
  await ensureOk(await fetch(`${API_BASE}/sessions/${encodeURIComponent(threadId)}`, {
    method: 'DELETE',
  }))
}
