import { ref } from 'vue'
import { v4 as uuidv4 } from 'uuid'
import {
  createSession,
  deleteSession,
  getMessages,
  listSessions,
} from '@/api/chat'
import type { ChatMessage, Session } from '@/api/chat'

const USER_KEY = 'smart_dietian_user_id'
const THREAD_KEY = 'smart_dietian_thread_id'

export function useChat() {
  const messages = ref<ChatMessage[]>([])
  const threadId = ref('')
  const sessions = ref<Session[]>([])
  const isLoading = ref(false)
  const userId = localStorage.getItem(USER_KEY) || uuidv4()
  localStorage.setItem(USER_KEY, userId)

  async function loadSessions() {
    sessions.value = await listSessions(userId)
  }

  async function initialize() {
    await loadSessions()
    const stored = localStorage.getItem(THREAD_KEY)
    const selected = sessions.value.find((item) => item.thread_id === stored)
    if (selected) {
      threadId.value = selected.thread_id
    } else {
      const created = await createSession(userId)
      threadId.value = created.thread_id
      sessions.value.unshift(created)
      localStorage.setItem(THREAD_KEY, created.thread_id)
    }
    await loadHistory()
  }

  async function loadHistory() {
    messages.value = threadId.value ? await getMessages(threadId.value) : []
  }

  async function switchThread(id: string) {
    if (isLoading.value || id === threadId.value) return
    threadId.value = id
    localStorage.setItem(THREAD_KEY, id)
    await loadHistory()
  }

  async function newSession() {
    if (isLoading.value) return
    const created = await createSession(userId)
    sessions.value.unshift(created)
    threadId.value = created.thread_id
    localStorage.setItem(THREAD_KEY, created.thread_id)
    messages.value = []
  }

  async function deleteThread(id: string) {
    if (isLoading.value) return
    await deleteSession(id)
    sessions.value = sessions.value.filter((item) => item.thread_id !== id)
    if (id === threadId.value) {
      const next = sessions.value[0] || await createSession(userId)
      if (sessions.value.length === 0) sessions.value.push(next)
      threadId.value = next.thread_id
      localStorage.setItem(THREAD_KEY, next.thread_id)
      await loadHistory()
    }
  }

  return {
    messages,
    sessions,
    threadId,
    isLoading,
    initialize,
    loadSessions,
    switchThread,
    newSession,
    deleteThread,
  }
}
