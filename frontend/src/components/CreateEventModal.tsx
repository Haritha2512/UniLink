import { useState, ChangeEvent } from 'react'
import { eventsApi } from '@/api/events'

interface CreateEventModalProps {
  isOpen: boolean
  onClose: () => void
  onCreated: (eventId: string) => void
}

export function CreateEventModal({ isOpen, onClose, onCreated }: CreateEventModalProps) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [eventType, setEventType] = useState('hackathon')
  const [eventDate, setEventDate] = useState('')
  const [venue, setVenue] = useState('')
  const [organizer, setOrganizer] = useState('')
  const [regLink, setRegLink] = useState('')
  const [maxParticipants, setMaxParticipants] = useState<number | ''>('')
  const [bannerFile, setBannerFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  if (!isOpen) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title.trim() || !description.trim() || !eventDate || !venue.trim() || !organizer.trim()) {
      setError('Please fill in all required fields.')
      return
    }

    setLoading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('title', title.trim())
      formData.append('description', description.trim())
      formData.append('event_type', eventType)
      formData.append('event_date', new Date(eventDate).toISOString())
      formData.append('venue', venue.trim())
      formData.append('organizer', organizer.trim())
      if (regLink.trim()) formData.append('registration_link', regLink.trim())
      if (maxParticipants) formData.append('max_participants', String(maxParticipants))
      if (bannerFile) formData.append('banner_file', bannerFile)

      const res = await eventsApi.createEvent(formData)
      onCreated(res.data.id)
      onClose()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to publish event.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      position: 'fixed', inset: 0, zIndex: 100,
      background: 'rgba(8, 11, 20, 0.8)', backdropFilter: 'blur(8px)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '24px'
    }}>
      <div className="glass-card animate-fade-up" style={{ maxWidth: '580px', width: '100%', padding: '32px', maxHeight: '90vh', overflowY: 'auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 style={{ fontSize: '22px', fontWeight: 800 }}>Publish Campus Event</h2>
          <button onClick={onClose} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', fontSize: '20px', cursor: 'pointer' }}>×</button>
        </div>

        {error && <div className="alert alert-error" style={{ marginBottom: '16px' }}><span>⚠️</span> {error}</div>}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="form-group">
            <label className="form-label">Event Title *</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. Saveetha AI & Robotics Hackathon 2026"
              value={title}
              onChange={e => setTitle(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div className="form-group">
              <label className="form-label">Event Type *</label>
              <select className="form-input" value={eventType} onChange={e => setEventType(e.target.value)}>
                <option value="hackathon">🏆 Hackathon</option>
                <option value="seminar">🎤 Seminar / Keynote</option>
                <option value="workshop">💻 Technical Workshop</option>
                <option value="cultural">🎨 Cultural Event</option>
                <option value="sports">⚽ Sports Tournament</option>
                <option value="other">🎯 Other</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Date & Time *</label>
              <input
                type="datetime-local"
                className="form-input"
                value={eventDate}
                onChange={e => setEventDate(e.target.value)}
                required
              />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div className="form-group">
              <label className="form-label">Venue / Location *</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. SIMATS Tech Auditorium / Lab 3"
                value={venue}
                onChange={e => setVenue(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Organizer / Club *</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. Department of AI&DS"
                value={organizer}
                onChange={e => setOrganizer(e.target.value)}
                required
              />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div className="form-group">
              <label className="form-label">External Registration Link (Optional)</label>
              <input
                type="url"
                className="form-input"
                placeholder="https://..."
                value={regLink}
                onChange={e => setRegLink(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Max Participants Limit (Optional)</label>
              <input
                type="number"
                className="form-input"
                placeholder="e.g. 100"
                value={maxParticipants}
                onChange={e => setMaxParticipants(e.target.value ? Number(e.target.value) : '')}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Banner Image (Optional)</label>
            <input
              type="file"
              accept="image/*"
              className="form-input"
              onChange={(e: ChangeEvent<HTMLInputElement>) => setBannerFile(e.target.files?.[0] || null)}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Event Description *</label>
            <textarea
              className="form-input"
              rows={4}
              placeholder="Describe agenda, prize pool, requirements, or prerequisites..."
              value={description}
              onChange={e => setDescription(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end', marginTop: '8px' }}>
            <button type="button" className="btn btn-ghost" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? <span className="spinner" /> : '🚀 Publish Event'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
