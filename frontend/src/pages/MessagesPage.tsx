import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { chatApi, ConversationData } from '@/api/chat'
import { ChatWindow } from '@/components/ChatWindow'
import { useAuthStore } from '@/store/authStore'

export default function MessagesPage() {
  const [searchParams] = useSearchParams()
  const { user } = useAuthStore()
  const targetUserId = searchParams.get('user_id')

  const [conversations, setConversations] = useState<ConversationData[]>([])
  const [selectedConv, setSelectedConv] = useState<ConversationData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchConversations()
  }, [])

  useEffect(() => {
    if (targetUserId) {
      chatApi.getOrCreateConversation({ participant_user_id: targetUserId }).then(res => {
        setSelectedConv(res.data)
        fetchConversations()
      }).catch(console.error)
    }
  }, [targetUserId])

  const fetchConversations = async () => {
    setLoading(true)
    try {
      const res = await chatApi.listMyConversations()
      setConversations(res.data)
      if (res.data.length > 0 && !selectedConv) {
        setSelectedConv(res.data[0])
      }
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const getConvTitle = (conv: ConversationData) => {
    if (conv.type === 'group') return conv.name || 'Group Chat'
    const partner = conv.participants.find(p => p.user_id !== user?.id)
    return partner?.name || 'Student Chat'
  }

  return (
    <div className="container" style={{ padding: '32px 24px', height: 'calc(100vh - 100px)' }}>

      <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: '24px', height: '100%' }}>

        {/* Sidebar: Conversation List */}
        <div className="glass-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <h2 style={{ fontSize: '20px', fontWeight: 800 }}>Messages</h2>
            <span className="badge">💬 Realtime</span>
          </div>

          {loading ? (
            <div style={{ minHeight: '200px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div className="spinner" style={{ width: '28px', height: '28px' }} />
            </div>
          ) : conversations.length > 0 ? (
            <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {conversations.map(conv => {
                const title = getConvTitle(conv)
                const isSelected = selectedConv?.id === conv.id

                return (
                  <div
                    key={conv.id}
                    onClick={() => {
                      setSelectedConv(conv)
                      chatApi.markRead(conv.id).catch(() => {})
                    }}
                    style={{
                      padding: '12px 14px', borderRadius: 'var(--radius-md)', cursor: 'pointer',
                      background: isSelected ? 'var(--color-primary-glow)' : 'var(--bg-surface)',
                      border: isSelected ? '1px solid var(--color-primary)' : '1px solid var(--border-default)',
                      transition: 'all 0.2s', display: 'flex', alignItems: 'center', justifyContent: 'space-between'
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', overflow: 'hidden' }}>
                      <div style={{
                        width: '38px', height: '38px', borderRadius: '50%', background: 'var(--gradient-brand)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '13px', flexShrink: 0
                      }}>
                        {title.slice(0, 2).toUpperCase()}
                      </div>

                      <div style={{ overflow: 'hidden' }}>
                        <h4 style={{ fontSize: '14px', fontWeight: 700, marginBottom: '2px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                          {title}
                        </h4>
                        <p style={{ fontSize: '12px', color: 'var(--text-muted)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', margin: 0 }}>
                          {conv.last_message ? conv.last_message.content : 'No messages yet'}
                        </p>
                      </div>
                    </div>

                    {conv.unread_count > 0 && (
                      <span style={{
                        background: 'var(--color-primary)', color: '#fff', fontSize: '11px', fontWeight: 800,
                        borderRadius: '50%', width: '20px', height: '20px', display: 'flex', alignItems: 'center', justifyContent: 'center'
                      }}>
                        {conv.unread_count}
                      </span>
                    )}
                  </div>
                )
              })}
            </div>
          ) : (
            <div style={{ padding: '32px 16px', textAlign: 'center', color: 'var(--text-muted)' }}>
              No active chats. Match with a study partner or join a group to start messaging!
            </div>
          )}
        </div>

        {/* Main Chat Window */}
        <div style={{ height: '100%' }}>
          {selectedConv ? (
            <ChatWindow conversation={selectedConv} />
          ) : (
            <div className="glass-card" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
              Select a conversation to start chatting
            </div>
          )}
        </div>

      </div>

    </div>
  )
}
