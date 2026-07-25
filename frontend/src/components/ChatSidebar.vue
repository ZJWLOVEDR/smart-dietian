<script setup lang="ts">
import { MessageSquare, Plus, Trash2 } from 'lucide-vue-next'
import type { Session } from '@/api/chat'

defineProps<{
  sessions: Session[]
  activeThreadId: string
}>()

const emit = defineEmits<{
  selectThread: [id: string]
  newSession: []
  deleteThread: [id: string]
}>()

function remove(event: MouseEvent, id: string) {
  event.stopPropagation()
  emit('deleteThread', id)
}
</script>

<template>
  <aside class="hidden md:flex w-72 flex-shrink-0 flex-col border-r border-primary-100/70 bg-white/65 backdrop-blur-xl">
    <div class="p-4">
      <button
        class="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-primary-500 to-accent-500 px-4 py-2.5 text-sm font-medium text-white shadow-md transition hover:shadow-lg"
        @click="emit('newSession')"
      >
        <Plus class="h-4 w-4" />
        新对话
      </button>
    </div>
    <nav class="flex-1 space-y-1 overflow-y-auto px-3 pb-4" aria-label="历史会话">
      <button
        v-for="session in sessions"
        :key="session.thread_id"
        class="group flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm transition"
        :class="session.thread_id === activeThreadId
          ? 'bg-primary-100 text-primary-800'
          : 'text-gray-600 hover:bg-white hover:text-gray-900'"
        @click="emit('selectThread', session.thread_id)"
      >
        <MessageSquare class="h-4 w-4 flex-shrink-0" />
        <span class="min-w-0 flex-1 truncate">{{ session.name }}</span>
        <span
          role="button"
          tabindex="0"
          class="rounded p-1 opacity-0 hover:bg-red-50 hover:text-red-500 group-hover:opacity-100"
          aria-label="删除会话"
          @click="remove($event, session.thread_id)"
          @keydown.enter="emit('deleteThread', session.thread_id)"
        >
          <Trash2 class="h-3.5 w-3.5" />
        </span>
      </button>
    </nav>
  </aside>
</template>
