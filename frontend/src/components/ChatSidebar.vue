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

function selectFromDropdown(event: Event) {
  emit('selectThread', (event.target as HTMLSelectElement).value)
}
</script>

<template>
  <div class="flex h-14 flex-shrink-0 items-center gap-2 border-b border-primary-100 bg-white/80 px-3 md:hidden">
    <select
      class="min-w-0 flex-1 rounded-lg border border-primary-200 bg-white px-3 py-2 text-sm"
      :value="activeThreadId"
      aria-label="选择历史会话"
      @change="selectFromDropdown"
    >
      <option
        v-for="session in sessions"
        :key="session.thread_id"
        :value="session.thread_id"
      >
        {{ session.name }}
      </option>
    </select>
    <button
      type="button"
      class="rounded-lg bg-primary-500 p-2 text-white"
      aria-label="新对话"
      @click="emit('newSession')"
    >
      <Plus class="h-5 w-5" />
    </button>
  </div>

  <aside class="hidden w-72 flex-shrink-0 flex-col border-r border-primary-100/70 bg-white/65 backdrop-blur-xl md:flex">
    <div class="p-4">
      <button
        type="button"
        class="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-primary-500 to-accent-500 px-4 py-2.5 text-sm font-medium text-white shadow-md transition hover:shadow-lg"
        @click="emit('newSession')"
      >
        <Plus class="h-4 w-4" />
        新对话
      </button>
    </div>
    <nav class="flex-1 space-y-1 overflow-y-auto px-3 pb-4" aria-label="历史会话">
      <div
        v-for="session in sessions"
        :key="session.thread_id"
        class="group flex items-center rounded-xl transition"
        :class="session.thread_id === activeThreadId
          ? 'bg-primary-100 text-primary-800'
          : 'text-gray-600 hover:bg-white hover:text-gray-900'"
      >
        <button
          type="button"
          class="flex min-w-0 flex-1 items-center gap-3 px-3 py-3 text-left text-sm"
          @click="emit('selectThread', session.thread_id)"
        >
          <MessageSquare class="h-4 w-4 flex-shrink-0" />
          <span class="truncate">{{ session.name }}</span>
        </button>
        <button
          type="button"
          class="mr-2 rounded p-1 opacity-0 hover:bg-red-50 hover:text-red-500 focus:opacity-100 group-hover:opacity-100"
          aria-label="删除会话"
          @click="emit('deleteThread', session.thread_id)"
        >
          <Trash2 class="h-3.5 w-3.5" />
        </button>
      </div>
    </nav>
  </aside>
</template>
