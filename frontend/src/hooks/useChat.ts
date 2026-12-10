import { useState, useEffect, useRef, useCallback } from 'react'
import { MessageData, chatApi } from '@/api/chat'
import { useAuthStore } from '@/store/authStore'

export function useChat(conversationId: string | null) {
  const { accessToken } = useAuthStore()
  const [messages, setMessages] = useState<MessageData[]>([])
  const [typingUser, setTypingUser] = useState<string | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const socketRef = useRef<WebSocket | null>(null)
  const typingTimeoutRef = useRef<any>(null)

  // Fetch history on conversation switch
  useEffect(() => {
    if (!conversationId) {
      setMessages([])
      return
    }

    chatApi.getMessages(conversationId).then(res => {
      setMessages(res.data)
      chatApi.markRead(conversationId).catch(() => {})
    }).catch(console.error)
  }, [conversationId])

  // WebSocket Connection
  useEffect(() => {
    if (!conversationId || !accessToken) return

    const wsUrl = `${import.meta.env.VITE_WS_URL || 'ws://localhost:8000'}/api/v1/chat/ws/${conversationId}?token=${accessToken}`
    const ws = new WebSocket(wsUrl)
    socketRef.current = ws

    ws.onopen = () => {
      setIsConnected(true)
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'new_message' && data.message) {
          setMessages(prev => {
            if (prev.some(m => m.id === data.message.id)) return prev
            return [...prev, data.message]
          })
          if (conversationId) chatApi.markRead(conversationId).catch(() => {})
        } else if (data.type === 'typing') {
          if (data.is_typing) {
            setTypingUser(data.user_name)
            if (typingTimeoutRef.current) clearTimeout(typingTimeoutRef.current)
            typingTimeoutRef.current = setTimeout(() => setTypingUser(null), 3000)
          } else {
            setTypingUser(null)
          }
        }
      } catch (err) {
        console.error(err)
      }
    }

    ws.onclose = () => {
      setIsConnected(false)
    }

    return () => {
      ws.close()
    }
  }, [conversationId, accessToken])

  const sendMessage = useCallback((content: string, attachments: string[] = []) => {
    if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({
        type: 'message',
        content,
        attachments,
      }))
    } else if (conversationId) {
      // REST fallback
      chatApi.sendMessageRest(conversationId, content, attachments).then(res => {
        setMessages(prev => [...prev, res.data])
      }).catch(console.error)
    }
  }, [conversationId])

  const sendTyping = useCallback((isTyping: boolean) => {
    if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({
        type: 'typing',
        is_typing: isTyping,
      }))
    }
  }, [])

  return {
    messages,
    typingUser,
    isConnected,
    sendMessage,
    sendTyping,
  }
}
