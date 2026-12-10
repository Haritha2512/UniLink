import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { eventsApi, EventData } from '@/api/events'
import { CreateEventModal } from '@/components/CreateEventModal'

const CATEGORIES = [
  { id: 'all', label: '🎯 All Events' },
  { id: 'hackathon', label: '🏆 Hackathons' },
  { id: 'workshop', label: '💻 Workshops' },
  { id: 'seminar', label: '🎤 Seminars' },
  { id: 'cultural', label: '🎨 Cultural' },
  { id: 'sports', label: '⚽ Sports' },
]

export default function EventsPage() {
  const navigate = useNavigate()
  const [category, setCategory] = useState('all')
  const [upcoming, setUpcoming] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [events, setEvents] = useState<EventData[]>([])
  const [loading, setLoading] = useState(true)
  const [isModalOpen, setIsModalOpen] = useState(false)

  useEffect(() => {
    fetchEvents()
  }, [category, upcoming])

  const fetchEvents = async () => {
    setLoading(true)
    try {
      const res = await eventsApi.listEvents({
        event_type: category,
        upcoming_only: upcoming,
        query: searchQuery || undefined,
      })
      setEvents(res.data.items)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    fetchEvents()
  }

  const handleRegister = async (eventId: string) => {
    try {
      await eventsApi.registerForEvent(eventId)
      fetchEvents()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to register.')
    }
  }

  const getDaysLeft = (dateStr: string) => {
    const diff = new Date(dateStr).getTime() - new Date().getTime()
    const days = Math.ceil(diff / (1000 * 60 * 60 * 24))
    if (days <= 0) return 'Today'
    if (days === 1) return 'Tomorrow'
    return `${days} days left`
  }

  return (
    <div className="container" style={{ padding: '40px 24px' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', marginBottom: '32px' }}>
        <div>
          <div className="badge" style={{ marginBottom: '8px' }}>🎯 Saveetha Campus Life</div>
          <h1 style={{ fontSize: '32px', fontWeight: 800 }}>Events & Opportunities</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Discover upcoming hackathons, technical workshops, seminars, and campus activities
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <Link to="/events/my" className="btn btn-outline">
            🎟️ My Registrations
          </Link>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
            ➕ Publish Event
          </button>
        </div>
      </div>

      {/* Category Pills & Search */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', marginBottom: '32px' }}>

        {/* Category Buttons */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
          {CATEGORIES.map(cat => (
            <button
              key={cat.id}
              onClick={() => setCategory(cat.id)}
              className={`btn ${category === cat.id ? 'btn-primary' : 'btn-outline'}`}
              style={{ borderRadius: 'var(--radius-full)', padding: '6px 16px', fontSize: '13px' }}
            >
              {cat.label}
            </button>
          ))}
        </div>

        {/* Search Bar & Upcoming Toggle */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '10px', flex: 1, maxWidth: '480px' }}>
            <input
              type="text"
              className="form-input"
              placeholder="Search event title, venue, or organizer..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{ fontSize: '13px' }}
            />
            <button type="submit" className="btn btn-primary btn-sm">Search</button>
          </form>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <button
              onClick={() => setUpcoming(true)}
              className={`btn btn-sm ${upcoming ? 'btn-primary' : 'btn-ghost'}`}
            >
              📅 Upcoming Events
            </button>
            <button
              onClick={() => setUpcoming(false)}
              className={`btn btn-sm ${!upcoming ? 'btn-primary' : 'btn-ghost'}`}
            >
              📜 Past Events
            </button>
          </div>
        </div>

      </div>

      {/* Event Cards Grid */}
      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : events.length > 0 ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '24px' }}>
          {events.map(ev => (
            <div
              key={ev.id}
              className="glass-card"
              style={{
                padding: '0', overflow: 'hidden', display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
                transition: 'transform 0.2s, box-shadow 0.2s'
              }}
              onMouseEnter={e => e.currentTarget.style.transform = 'translateY(-4px)'}
              onMouseLeave={e => e.currentTarget.style.transform = 'translateY(0)'}
            >
              <div>
                {/* Banner Image or Gradient Box */}
                <div style={{ height: '160px', width: '100%', position: 'relative', overflow: 'hidden', background: 'var(--gradient-brand)' }}>
                  {ev.banner_url ? (
                    <img
                      src={ev.banner_url.startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${ev.banner_url}` : ev.banner_url}
                      alt={ev.title}
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    />
                  ) : (
                    <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '48px' }}>
                      🎯
                    </div>
                  )}

                  {/* Badges Over Banner */}
                  <div style={{ position: 'absolute', top: 12, left: 12, display: 'flex', gap: 6 }}>
                    <span className="badge" style={{ background: 'rgba(8,11,20,0.85)', color: '#fff', textTransform: 'uppercase' }}>
                      {ev.event_type}
                    </span>
                  </div>

                  <div style={{ position: 'absolute', bottom: 12, right: 12 }}>
                    <span style={{
                      padding: '4px 10px', borderRadius: 'var(--radius-full)', fontSize: '11px', fontWeight: 700,
                      background: 'rgba(16,185,129,0.9)', color: '#fff'
                    }}>
                      ⏳ {getDaysLeft(ev.event_date)}
                    </span>
                  </div>
                </div>

                {/* Content */}
                <div style={{ padding: '20px' }}>
                  <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px', lineHeight: 1.3 }}>{ev.title}</h3>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '14px' }}>
                    <div>📅 {new Date(ev.event_date).toLocaleString()}</div>
                    <div>📍 {ev.venue}</div>
                    <div>🏢 Organizer: {ev.organizer}</div>
                  </div>

                  <p style={{
                    fontSize: '13px', color: 'var(--text-muted)', marginBottom: '16px', lineHeight: 1.5,
                    display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'
                  }}>
                    {ev.description}
                  </p>
                </div>
              </div>

              {/* Card Footer */}
              <div style={{ padding: '0 20px 20px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
                <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                  🎟️ {ev.registration_count} registered
                </span>

                <div style={{ display: 'flex', gap: '8px' }}>
                  <Link to={`/events/${ev.id}`} className="btn btn-outline btn-sm" style={{ textDecoration: 'none' }}>
                    Details
                  </Link>

                  {ev.is_registered ? (
                    <span className="badge" style={{ background: 'var(--color-success)', color: '#fff', padding: '6px 12px' }}>
                      ✓ Registered
                    </span>
                  ) : (
                    <button className="btn btn-primary btn-sm" onClick={() => handleRegister(ev.id)}>
                      Register
                    </button>
                  )}
                </div>
              </div>

            </div>
          ))}
        </div>
      ) : (
        <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>🎯</div>
          <h3>No events found</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '8px', marginBottom: '20px' }}>
            Check back soon for new campus hackathons, workshops, and activities!
          </p>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>Publish Event</button>
        </div>
      )}

      {/* Create Modal */}
      <CreateEventModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onCreated={(id) => navigate(`/events/${id}`)}
      />

    </div>
  )
}
