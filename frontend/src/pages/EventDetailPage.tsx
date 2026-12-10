import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { eventsApi, EventData } from '@/api/events'

export default function EventDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const [event, setEvent] = useState<EventData | null>(null)
  const [loading, setLoading] = useState(true)
  const [actionLoading, setActionLoading] = useState(false)

  useEffect(() => {
    if (id) fetchEventDetail()
  }, [id])

  const fetchEventDetail = async () => {
    setLoading(true)
    try {
      const res = await eventsApi.getEventDetail(id!)
      setEvent(res.data)
    } catch {
      navigate('/events')
    } finally {
      setLoading(false)
    }
  }

  const handleRegisterToggle = async () => {
    if (!event) return
    setActionLoading(true)
    try {
      if (event.is_registered) {
        await eventsApi.cancelRegistration(event.id)
      } else {
        await eventsApi.registerForEvent(event.id)
      }
      fetchEventDetail()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Action failed.')
    } finally {
      setActionLoading(false)
    }
  }

  // Generate .ics calendar file download
  const handleDownloadCalendar = () => {
    if (!event) return
    const startStr = new Date(event.event_date).toISOString().replace(/-|:|\.\d\d\d/g, '')
    const endStr = new Date(new Date(event.event_date).getTime() + 2 * 60 * 60 * 1000)
      .toISOString().replace(/-|:|\.\d\d\d/g, '')

    const icsContent = `BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//UniLink Saveetha//Campus Events//EN
BEGIN:VEVENT
SUMMARY:${event.title}
DESCRIPTION:${event.description.replace(/\n/g, '\\n')}
LOCATION:${event.venue}
DTSTART:${startStr}
DTEND:${endStr}
STATUS:CONFIRMED
END:VEVENT
END:VCALENDAR`

    const blob = new Blob([icsContent], { type: 'text/calendar;charset=utf-8' })
    const link = document.createElement('a')
    link.href = window.URL.createObjectURL(blob)
    link.setAttribute('download', `${event.title.replace(/\s+/g, '_')}.ics`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  if (loading || !event) {
    return (
      <div style={{ minHeight: '60vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="spinner" style={{ width: '40px', height: '40px' }} />
      </div>
    )
  }

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '900px' }}>

      {/* Banner */}
      <div className="glass-card" style={{ padding: 0, overflow: 'hidden', marginBottom: '32px' }}>
        <div style={{ height: '300px', width: '100%', position: 'relative', background: 'var(--gradient-brand)' }}>
          {event.banner_url ? (
            <img
              src={event.banner_url.startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${event.banner_url}` : event.banner_url}
              alt={event.title}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          ) : (
            <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '80px' }}>
              🎯
            </div>
          )}

          <div style={{ position: 'absolute', top: 20, left: 20, display: 'flex', gap: 10 }}>
            <span className="badge" style={{ background: 'rgba(8,11,20,0.85)', color: '#fff', fontSize: '13px', textTransform: 'uppercase' }}>
              {event.event_type}
            </span>
          </div>
        </div>

        <div style={{ padding: '32px' }}>
          <h1 style={{ fontSize: '32px', fontWeight: 800, marginBottom: '16px', lineHeight: 1.2 }}>{event.title}</h1>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px', padding: '16px', background: 'var(--bg-elevated)', borderRadius: 'var(--radius-md)' }}>
            <div>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Date & Time</span>
              <p style={{ fontWeight: 700, fontSize: '14px', marginTop: '2px' }}>
                📅 {new Date(event.event_date).toLocaleString()}
              </p>
            </div>
            <div>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Venue</span>
              <p style={{ fontWeight: 700, fontSize: '14px', marginTop: '2px' }}>
                📍 {event.venue}
              </p>
            </div>
            <div>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Organizer</span>
              <p style={{ fontWeight: 700, fontSize: '14px', marginTop: '2px' }}>
                🏢 {event.organizer}
              </p>
            </div>
            <div>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Registrations</span>
              <p style={{ fontWeight: 700, fontSize: '14px', marginTop: '2px', color: 'var(--color-primary-light)' }}>
                🎟️ {event.registration_count} {event.max_participants ? `/ ${event.max_participants}` : ''}
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '32px' }}>
            <button
              className={`btn ${event.is_registered ? 'btn-outline' : 'btn-primary'}`}
              onClick={handleRegisterToggle}
              disabled={actionLoading}
              style={{ minWidth: '180px' }}
            >
              {actionLoading ? <span className="spinner" /> : event.is_registered ? '✓ Registered (Cancel)' : '🚀 Register Now'}
            </button>

            <button className="btn btn-outline" onClick={handleDownloadCalendar}>
              📅 Add to Calendar (.ics)
            </button>

            {event.registration_link && (
              <a
                href={event.registration_link}
                target="_blank"
                rel="noreferrer"
                className="btn btn-ghost"
                style={{ textDecoration: 'none' }}
              >
                🔗 External Link →
              </a>
            )}
          </div>

          <h3 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '12px' }}>About this Event</h3>
          <p style={{ fontSize: '15px', color: 'var(--text-secondary)', lineHeight: 1.8, whiteSpace: 'pre-line' }}>
            {event.description}
          </p>
        </div>
      </div>

    </div>
  )
}
