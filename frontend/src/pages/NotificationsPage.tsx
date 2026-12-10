import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { notificationApi, NotificationData } from '@/api/notification'

export default function NotificationsPage() {
  const navigate = useNavigate()
  const [notifications, setNotifications] = useState<NotificationData[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<'all' | 'unread'>('all')

  useEffect(() => {
    fetchNotifications()
  }, [])

  const fetchNotifications = async () => {
    setLoading(true)
    try {
      const res = await notificationApi.listMyNotifications(50)
      setNotifications(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleMarkAllRead = async () => {
    try {
      await notificationApi.markAllRead()
      setNotifications(prev => prev.map(n => ({ ...n, is_read: true })))
    } catch (err) {
      console.error(err)
    }
  }

  const handleNotificationClick = async (notif: NotificationData) => {
    if (!notif.is_read) {
      await notificationApi.markRead(notif.id).catch(() => {})
      setNotifications(prev => prev.map(n => n.id === notif.id ? { ...n, is_read: true } : n))
    }

    if (notif.data?.conversation_id) navigate('/messages')
    else if (notif.data?.event_id) navigate(`/events/${notif.data.event_id}`)
    else if (notif.data?.listing_id) navigate(`/marketplace/${notif.data.listing_id}`)
  }

  const filtered = notifications.filter(n => filter === 'all' || !n.is_read)

  return (
    <div className="container" style={{ padding: '32px 24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: 800 }}>Notification Center</h1>
          <p style={{ color: 'var(--text-muted)', marginTop: '4px' }}>Stay updated on study connections, messages, events, and marketplace alerts</p>
        </div>

        <button className="btn btn-outline btn-sm" onClick={handleMarkAllRead}>
          ✓ Mark All as Read
        </button>
      </div>

      {/* Filter Tabs */}
      <div style={{ display: 'flex', gap: '8px', marginBottom: '20px' }}>
        <button
          className={`btn btn-sm ${filter === 'all' ? 'btn-primary' : 'btn-ghost'}`}
          onClick={() => setFilter('all')}
        >
          All ({notifications.length})
        </button>
        <button
          className={`btn btn-sm ${filter === 'unread' ? 'btn-primary' : 'btn-ghost'}`}
          onClick={() => setFilter('unread')}
        >
          Unread ({notifications.filter(n => !n.is_read).length})
        </button>
      </div>

      {/* Notification List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {loading ? (
          <div style={{ minHeight: '200px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="spinner" style={{ width: '32px', height: '32px' }} />
          </div>
        ) : filtered.length > 0 ? (
          filtered.map(notif => (
            <div
              key={notif.id}
              className="glass-card"
              onClick={() => handleNotificationClick(notif)}
              style={{
                padding: '16px 20px', cursor: 'pointer', transition: 'all 0.2s',
                background: notif.is_read ? 'var(--bg-elevated)' : 'var(--color-primary-glow)',
                borderLeft: notif.is_read ? '1px solid var(--border-default)' : '4px solid var(--color-primary)',
                display: 'flex', justifyContent: 'space-between', alignItems: 'center'
              }}
            >
              <div>
                <div style={{ fontWeight: 700, fontSize: '15px', color: 'var(--text-primary)', marginBottom: '4px' }}>
                  {notif.title}
                </div>
                <div style={{ color: 'var(--text-secondary)', fontSize: '13px', lineHeight: 1.5 }}>
                  {notif.body}
                </div>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)', marginTop: '6px' }}>
                  {new Date(notif.created_at).toLocaleString()}
                </div>
              </div>

              {!notif.is_read && (
                <span className="badge" style={{ background: 'var(--color-primary)', color: '#fff' }}>
                  New
                </span>
              )}
            </div>
          ))
        ) : (
          <div className="glass-card" style={{ padding: '48px', textAlign: 'center', color: 'var(--text-muted)' }}>
            No notifications found in this category.
          </div>
        )}
      </div>
    </div>
  )
}
