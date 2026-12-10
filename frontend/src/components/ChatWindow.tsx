import { useState, useRef, useEffect, ChangeEvent } from 'react'
import { ConversationData, chatApi } from '@/api/chat'
import { useChat } from '@/hooks/useChat'
import { useAuthStore } from '@/store/authStore'

interface ChatWindowProps {
  conversation: ConversationData
}

export function ChatWindow({ conversation }: ChatWindowProps) {
  const { user } = useAuthStore()
  const { messages, typingUser, isConnected, sendMessage, sendTyping } = useChat(conversation.id)

  const [inputContent, setInputContent] = useState('')
  const [attachments, setAttachments] = useState<string[]>([])
  const [uploading, setUploading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Scroll to bottom on new message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, typingUser])

  // Partner Info for 1-to-1 chat
  const otherParticipant = conversation.participants.find(p => p.user_id !== user?.id)
  const title = conversation.type === 'group' ? (conversation.name || 'Group Chat') : (otherParticipant?.name || 'Student Chat')
  const email = conversation.type === 'group' ? `${conversation.participants.length} members` : otherParticipant?.email

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault()
    if (!inputContent.trim() && attachments.length === 0) return
    sendMessage(inputContent.trim(), attachments)
    setInputContent('')
    setAttachments([])
    sendTyping(false)
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setInputContent(e.target.value)
    if (e.target.value.length > 0) sendTyping(true)
  }

  const handleFileUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      const res = await chatApi.uploadAttachment(file)
      setAttachments(prev => [...prev, res.data.file_url])
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to upload attachment.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', background: 'var(--bg-elevated)', borderRadius: 'var(--radius-lg)', overflow: 'hidden', border: '1px solid var(--border-default)' }}>

      {/* Header */}
      <div style={{ padding: '16px 24px', background: 'var(--bg-surface)', borderBottom: '1px solid var(--border-default)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <div style={{
            width: '42px', height: '42px', borderRadius: '50%', background: 'var(--gradient-brand)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '15px'
          }}>
            {title.slice(0, 2).toUpperCase()}
          </div>
          <div>
            <h3 style={{ fontSize: '17px', fontWeight: 700 }}>{title}</h3>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{email}</span>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{
            width: '8px', height: '8px', borderRadius: '50%',
            background: isConnected ? '#10B981' : '#F59E0B'
          }} />
          <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
            {isConnected ? 'Realtime Connected' : 'Connecting...'}
          </span>
        </div>
      </div>

      {/* Message Stream */}
      <div style={{ flex: 1, padding: '24px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {messages.length > 0 ? (
          messages.map(msg => {
            const isMine = msg.sender_id === user?.id
            return (
              <div
                key={msg.id}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: isMine ? 'flex-end' : 'flex-start',
                }}
              >
                <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end', flexDirection: isMine ? 'row-reverse' : 'row' }}>
                  <div style={{
                    width: '32px', height: '32px', borderRadius: '50%', background: 'var(--gradient-brand)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '12px', flexShrink: 0
                  }}>
                    {msg.sender_name.slice(0, 2).toUpperCase()}
                  </div>

                  <div style={{
                    maxWidth: '480px',
                    padding: '12px 16px',
                    borderRadius: isMine ? '18px 18px 2px 18px' : '18px 18px 18px 2px',
                    background: isMine ? 'var(--gradient-brand)' : 'var(--bg-surface)',
                    color: '#fff',
                    border: isMine ? 'none' : '1px solid var(--border-default)',
                    boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
                  }}>
                    {!isMine && conversation.type === 'group' && (
                      <div style={{ fontSize: '11px', fontWeight: 700, color: 'var(--color-primary-light)', marginBottom: '4px' }}>
                        {msg.sender_name}
                      </div>
                    )}
                    <p style={{ fontSize: '14px', lineHeight: 1.5, margin: 0, whiteSpace: 'pre-wrap' }}>{msg.content}</p>

                    {/* Attachments */}
                    {msg.attachments && msg.attachments.length > 0 && (
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '8px' }}>
                        {msg.attachments.map((url, idx) => (
                          <a
                            key={idx}
                            href={`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${url}`}
                            target="_blank"
                            rel="noreferrer"
                            style={{ color: '#fff', fontSize: '12px', textDecoration: 'underline' }}
                          >
                            📎 Attachment #{idx + 1}
                          </a>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                <span style={{ fontSize: '10px', color: 'var(--text-muted)', marginTop: '4px', padding: '0 40px' }}>
                  {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            )
          })
        ) : (
          <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
            No messages in this chat yet. Say hello! 👋
          </div>
        )}

        {/* Typing indicator */}
        {typingUser && (
          <div style={{ fontSize: '12px', color: 'var(--color-primary-light)', fontStyle: 'italic' }}>
            ✏️ {typingUser} is typing...
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Composer */}
      <form onSubmit={handleSend} style={{ padding: '16px 24px', background: 'var(--bg-surface)', borderTop: '1px solid var(--border-default)', display: 'flex', gap: '12px', alignItems: 'center' }}>
        <label className="btn btn-ghost btn-sm" style={{ cursor: 'pointer', padding: '8px 12px' }}>
          📎
          <input type="file" onChange={handleFileUpload} style={{ display: 'none' }} />
        </label>

        {attachments.length > 0 && (
          <span className="badge" style={{ background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)' }}>
            {attachments.length} attached
          </span>
        )}

        <input
          type="text"
          className="form-input"
          placeholder="Type your message..."
          value={inputContent}
          onChange={handleInputChange}
          style={{ flex: 1 }}
        />

        <button type="submit" className="btn btn-primary btn-sm" disabled={uploading || (!inputContent.trim() && attachments.length === 0)}>
          {uploading ? <span className="spinner" /> : 'Send 🚀'}
        </button>
      </form>

    </div>
  )
}
