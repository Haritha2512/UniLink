import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { eventsApi, EventRegistrationItem } from '@/api/events'

export default function MyEventsPage() {
  const [registrations, setRegistrations] = useState<EventRegistrationItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchMyEvents()
  }, [])

  const fetchMyEvents = async () => {
    setLoading(true)
    try {
      const res = await eventsApi.getMyRegistrations()
      setRegistrations(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleCancel = async (eventId: string) => {
    try {
      await eventsApi.cancelRegistration(eventId)
      fetchMyEvents()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to cancel.')
    }
  }

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '900px' }}>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: 800 }}>My Registered Events</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Keep track of campus hackathons, workshops, and seminars you are attending
          </p>
        </div>

        <Link to="/events" className="btn btn-primary">
          🔍 Discover More Events
        </Link>
      </div>

      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : registrations.length > 0 ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {registrations.map(reg => {
            const ev = reg.event
            return (
              <div key={reg.id} className="glass-card" style={{ padding: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '20px' }}>
                <div>
                  <div style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
                    <span className="badge" style={{ textTransform: 'uppercase' }}>{ev.event_type}</span>
                    <span className="badge" style={{ background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)' }}>
                      Registered on {new Date(reg.registered_at).toLocaleDateString()}
                    </span>
                  </div>

                  <h3 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '6px' }}>{ev.title}</h3>
                  <div style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
                    📅 {new Date(ev.event_date).toLocaleString()} • 📍 {ev.venue} • 🏢 {ev.organizer}
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '10px' }}>
                  <Link to={`/events/${ev.id}`} className="btn btn-primary btn-sm" style={{ textDecoration: 'none' }}>
                    View Event Details →
                  </Link>
                  <button className="btn btn-outline btn-sm" onClick={() => handleCancel(ev.id)}>
                    Cancel
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      ) : (
        <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>🎟️</div>
          <h3>No event registrations yet</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '8px', marginBottom: '20px' }}>
            Explore campus events and register for upcoming hackathons & workshops!
          </p>
          <Link to="/events" className="btn btn-primary">Browse Events</Link>
        </div>
      )}

    </div>
  )
}
