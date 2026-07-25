<script setup lang="ts">
import { onBeforeUnmount, ref, watch, nextTick } from 'vue'
import ChatMessage from './ChatMessage.vue'
import ChatEmpty from './ChatEmpty.vue'
import ChatInput from './ChatInput.vue'
import { streamChat } from '@/api/chat'
import { useImageUpload } from '@/composables/useImageUpload'
import type { ChatMessage as ChatMessageType } from '@/api/chat'

const props = defineProps<{
  threadId: string
  isLoading: boolean
}>()
const messages = defineModel<ChatMessageType[]>('messages', { required: true })

const emit = defineEmits<{
  sendMessage: []
  setLoading: [loading: boolean]
}>()

const {
  previewUrl,
  createPreview,
  upload,
  clear: clearImage,
} = useImageUpload()

const chatContainer = ref<HTMLDivElement | null>(null)
let abortController: AbortController | null = null

function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

watch(() => messages.value.length, scrollToBottom)
watch(
  () => messages.value[messages.value.length - 1]?.content,
  scrollToBottom
)
watch(() => props.threadId, () => abortController?.abort())
onBeforeUnmount(() => abortController?.abort())

function handleFileSelected(file: File) {
  createPreview(file)
}

async function handleSend(text: string, file: File | null) {
  if (props.isLoading) return

  let imageUrl: string | null = null
  try {
    if (file) imageUrl = await upload(file)
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: `⚠️ 图片上传失败：${error instanceof Error ? error.message : '请重试'}`,
    })
    return
  }

  const userMsg: ChatMessageType = { role: 'user', content: text }
  if (imageUrl) userMsg.image_url = imageUrl
  messages.value.push(userMsg)

  const aiMsg: ChatMessageType = { role: 'assistant', content: '' }
  messages.value.push(aiMsg)

  emit('setLoading', true)
  abortController = new AbortController()
  try {
    await streamChat(
      {
        message: text,
        image_url: imageUrl,
        thread_id: props.threadId,
      },
      (chunk) => {
        aiMsg.content += chunk
      },
      abortController.signal
    )
    emit('sendMessage')
  } catch (error) {
    if (!(error instanceof Error && error.name === 'AbortError')) {
      aiMsg.content += `\n\n⚠️ ${error instanceof Error ? error.message : '流式响应中断'}`
    }
  } finally {
    abortController = null
    emit('setLoading', false)
  }
}

function scrollToBottomForce() {
  scrollToBottom()
}

defineExpose({ scrollToBottomForce })
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Chat area -->
    <div
      ref="chatContainer"
      class="flex-1 overflow-y-auto pt-4 pb-24 scroll-smooth"
    >
      <div v-if="messages.length === 0" class="h-full flex items-center justify-center">
        <ChatEmpty />
      </div>
      <div v-else class="max-w-3xl mx-auto px-6 space-y-5">
        <ChatMessage
          v-for="(msg, i) in messages"
          :key="i"
          :message="msg"
          :loading="isLoading && i === messages.length - 1 && msg.role === 'assistant'"
        />
      </div>
    </div>

    <!-- Input -->
    <ChatInput
      :disabled="isLoading"
      :image-preview="previewUrl"
      @send="handleSend"
      @file-selected="handleFileSelected"
      @clear-image="clearImage"
    />
  </div>
</template>
