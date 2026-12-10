import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { notificationApi, NotificationData } from '@/api/notification'

export function NotificationBell() {
  const navigate = useNavigate()
  const [unreadCount, setUnreadCount] = useState(0)
  const [notifications, setNotifications] = useState<NotificationData[]>([])
  const [isOpen, setIsOpen] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    fetchUnreadCount()
    const interval = setInterval(fetchUnreadCount, 15000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    if (isOpen) {
      notificationApi.listMyNotifications(10).then(res => setNotifications(res.data)).catch(console.error)
    }
  }, [isOpen])

  const fetchUnreadCount = async () => {
    try {
      const res = await notificationApi.getUnreadCount()
      setUnreadCount(res.data.unread_count)
    } catch (err) {
      console.error(err)
    }
  }

  const handleMarkAllRead = async () => {
    try {
      await notificationApi.markAllRead()
      setUnreadCount(0)
      setNotifications(prev => prev.map(n => ({ ...n, is_read: true })))
    } catch (err) {
      console.error(err)
    }
  }

  const handleNotificationClick = async (notif: NotificationData) => {
    if (!notif.is_read) {
      await notificationApi.markRead(notif.id).catch(() => {})
      setUnreadCount(prev => Math.max(0, prev - 1))
    }
    setIsOpen(false)

    // Navigation based on data payload
    if (notif.data?.conversation_id) navigate('/messages')
    else if (notif.data?.event_id) navigate(`/events/${notif.data.event_id}`)
    else if (notif.data?.listing_id) navigate(`/marketplace/${notif.data.listing_id}`)
    else navigate('/notifications')
  }

  return (
    <div style={{ position: 'relative' }} ref={dropdownRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="btn btn-ghost btn-sm"
        style={{ position: 'relative', fontSize: '18px', padding: '6px 10px' }}
      >
        🔔
        {unreadCount > 0 && (
          <span style={{
            position: 'absolute', top: '2px', right: '2px', background: '#EF4444', color: '#fff',
            fontSize: '10px', fontWeight: 800, borderRadius: '50%', width: '16px', height: '16px',
            display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}>
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        )}
      </button>

      {isOpen && (
        <div style={{
          position: 'absolute', right: 0, top: '44px', width: '340px', background: 'var(--bg-elevated)',
          border: '1px solid var(--border-default)', borderRadius: 'var(--radius-lg)', boxShadow: '0 10px 30px rgba(0,0,0,0.3)',
          zIndex: 1000, overflow: 'hidden'
        }}>
          <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border-default)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontWeight: 700, fontSize: '14px' }}>Notifications</span>
            {unreadCount > 0 && (
              <button onClick={handleMarkAllRead} style={{ background: 'none', border: 'none', color: 'var(--color-primary-light)', fontSize: '12px', cursor: 'pointer', fontWeight: 600 }}>
                Mark all read
              </button>
            )}
          </div>

          <div style={{ maxHeight: '320px', overflowY: 'auto' }}>
            {notifications.length > 0 ? (
              notifications.map(n => (
                <div
                  key={n.id}
                  onClick={() => handleNotificationClick(n)}
                  style={{
                    padding: '12px 16px', borderBottom: '1px solid var(--border-default)', cursor: 'pointer',
                    background: n.is_read ? 'transparent' : 'var(--color-primary-glow)', transition: 'background 0.2s'
                  }}
                >
                  <div style={{ fontWeight: 700, fontSize: '13px', color: 'var(--text-primary)', marginBottom: '2px' }}>
                    {n.title}
                  </div>
                  <div style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.4 }}>
                    {n.body}
                  </div>
                  <div style={{ fontSize: '10px', color: 'var(--text-muted)', marginTop: '4px' }}>
                    {new Date(n.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
              ))
            ) : (
              <div style={{ padding: '24px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
                No notifications right now 🔔
              </div>
            )}
          </div>

          <div style={{ padding: '10px', textAlign: 'center', borderTop: '1px solid var(--border-default)', background: 'var(--bg-surface)' }}>
            <button onClick={() => { setIsOpen(false); navigate('/notifications') }} style={{ background: 'none', border: 'none', color: 'var(--text-primary)', fontSize: '12px', fontWeight: 600, cursor: 'pointer' }}>
              View Notification Center →
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
