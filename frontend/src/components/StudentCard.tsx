import { useState } from 'react'
import { Link } from 'react-router-dom'
import { PartnerCardData, partnersApi } from '@/api/partners'

interface StudentCardProps {
  student: PartnerCardData
  onConnectionUpdated?: () => void
}

export function StudentCard({ student, onConnectionUpdated }: StudentCardProps) {
  const [status, setStatus] = useState(student.connection_status)
  const [loading, setLoading] = useState(false)

  const handleConnect = async () => {
    setLoading(true)
    try {
      await partnersApi.sendConnectionRequest(student.id)
      setStatus('pending_sent')
      if (onConnectionUpdated) onConnectionUpdated()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to send request.')
    } finally {
      setLoading(false)
    }
  }

  const handleAccept = async () => {
    if (!student.connection_id) return
    setLoading(true)
    try {
      await partnersApi.respondToRequest(student.connection_id, 'accepted')
      setStatus('accepted')
      if (onConnectionUpdated) onConnectionUpdated()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to accept request.')
    } finally {
      setLoading(false)
    }
  }

  const getInitials = (n: string) => n.split(' ').map(p => p[0]).join('').toUpperCase().slice(0, 2)

  // Color helper for match percentage badge
  const getMatchColor = (score: number) => {
    if (score >= 80) return { bg: 'rgba(16,185,129,0.15)', text: '#6ee7b7', border: 'rgba(16,185,129,0.4)' }
    if (score >= 60) return { bg: 'rgba(99,102,241,0.15)', text: '#818cf8', border: 'rgba(99,102,241,0.4)' }
    return { bg: 'rgba(6,182,212,0.15)', text: '#22d3ee', border: 'rgba(6,182,212,0.4)' }
  }

  const matchStyle = getMatchColor(student.match_percentage)

  return (
    <div
      className="glass-card"
      style={{
        padding: '24px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        height: '100%',
        position: 'relative',
        transition: 'transform var(--transition-base), box-shadow var(--transition-base)',
      }}
      onMouseEnter={e => {
        e.currentTarget.style.transform = 'translateY(-4px)'
        e.currentTarget.style.boxShadow = 'var(--shadow-glow)'
      }}
      onMouseLeave={e => {
        e.currentTarget.style.transform = 'translateY(0)'
        e.currentTarget.style.boxShadow = 'var(--shadow-lg)'
      }}
    >
      <div>
        {/* Top Header: Avatar + Match Badge */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <div style={{
              width: '54px', height: '54px', borderRadius: '50%',
              background: 'var(--gradient-brand)', padding: '2px', flexShrink: 0
            }}>
              <div style={{
                width: '100%', height: '100%', borderRadius: '50%', overflow: 'hidden',
                background: 'var(--bg-surface)', display: 'flex', alignItems: 'center', justifyContent: 'center'
              }}>
                {student.profile_picture_url ? (
                  <img
                    src={student.profile_picture_url.startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${student.profile_picture_url}` : student.profile_picture_url}
                    alt={student.name}
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                ) : (
                  <span style={{ fontSize: '18px', fontWeight: 700, color: 'var(--text-primary)' }}>
                    {getInitials(student.name)}
                  </span>
                )}
              </div>
            </div>

            <div>
              <h3 style={{ fontSize: '17px', fontWeight: 700, lineHeight: 1.2 }}>{student.name}</h3>
              <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '2px' }}>
                {student.department.split('(')[0]}
              </p>
            </div>
          </div>

          {/* Match Score Badge */}
          <span style={{
            padding: '4px 10px', borderRadius: 'var(--radius-full)', fontSize: '12px', fontWeight: 700,
            background: matchStyle.bg, color: matchStyle.text, border: `1px solid ${matchStyle.border}`,
            whiteSpace: 'nowrap'
          }}>
            ⚡ {student.match_percentage}% Match
          </span>
        </div>

        {/* Badges Row */}
        <div style={{ display: 'flex', gap: '8px', marginBottom: '14px', flexWrap: 'wrap' }}>
          <span style={{
            padding: '3px 10px', borderRadius: 'var(--radius-full)', fontSize: '11px', fontWeight: 600,
            background: 'var(--bg-elevated)', color: 'var(--text-secondary)', border: '1px solid var(--border-default)'
          }}>
            🎓 Year {student.year_of_study}
          </span>

          {student.availability?.weekdays && (
            <span style={{
              padding: '3px 10px', borderRadius: 'var(--radius-full)', fontSize: '11px', fontWeight: 600,
              background: 'var(--bg-elevated)', color: 'var(--color-primary-light)', border: '1px solid var(--border-subtle)'
            }}>
              ⏰ {student.availability.weekdays}
            </span>
          )}
        </div>

        {/* Bio */}
        {student.bio && (
          <p style={{
            fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '16px', lineHeight: 1.5,
            display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'
          }}>
            {student.bio}
          </p>
        )}

        {/* Skills Chips */}
        {student.skills?.length > 0 && (
          <div style={{ marginBottom: '16px' }}>
            <span style={{ fontSize: '11px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px', fontWeight: 600 }}>
              SKILLS & EXPERTISE
            </span>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
              {student.skills.slice(0, 4).map((skill, idx) => {
                const isOverlap = student.overlapping_skills?.includes(skill)
                return (
                  <span
                    key={idx}
                    style={{
                      padding: '3px 9px', borderRadius: 'var(--radius-md)', fontSize: '11px',
                      background: isOverlap ? 'var(--color-primary-glow)' : 'var(--bg-surface)',
                      color: isOverlap ? 'var(--color-primary-light)' : 'var(--text-secondary)',
                      border: isOverlap ? '1px solid var(--color-primary)' : '1px solid var(--border-default)',
                      fontWeight: isOverlap ? 600 : 400
                    }}
                  >
                    {isOverlap ? '⚡ ' : ''}{skill}
                  </span>
                )
              })}
              {student.skills.length > 4 && (
                <span style={{ fontSize: '11px', color: 'var(--text-muted)', alignSelf: 'center' }}>
                  +{student.skills.length - 4} more
                </span>
              )}
            </div>
          </div>
        )}

        {/* Subjects Overlap Indicator */}
        {student.overlapping_subjects?.length > 0 && (
          <div style={{
            padding: '8px 12px', background: 'rgba(6,182,212,0.08)', borderRadius: 'var(--radius-md)',
            border: '1px solid rgba(6,182,212,0.2)', marginBottom: '16px', fontSize: '12px', color: 'var(--color-accent-light)'
          }}>
            🤝 Common Subjects: {student.overlapping_subjects.join(', ')}
          </div>
        )}
      </div>

      {/* CTA Button Row */}
      <div style={{ paddingTop: '12px', borderTop: '1px solid var(--border-subtle)' }}>
        {status === 'none' && (
          <button
            className="btn btn-primary btn-full btn-sm"
            onClick={handleConnect}
            disabled={loading}
          >
            {loading ? <span className="spinner" /> : '➕ Connect as Study Partner'}
          </button>
        )}

        {status === 'pending_sent' && (
          <button className="btn btn-outline btn-full btn-sm" disabled>
            ⏳ Request Sent
          </button>
        )}

        {status === 'pending_received' && (
          <button
            className="btn btn-full btn-sm"
            style={{ background: 'var(--color-success)', color: '#fff' }}
            onClick={handleAccept}
            disabled={loading}
          >
            {loading ? <span className="spinner" /> : '📥 Accept Connection'}
          </button>
        )}

        {status === 'accepted' && (
          <Link
            to="/messages"
            className="btn btn-full btn-sm"
            style={{ background: 'var(--color-accent)', color: '#fff', textDecoration: 'none' }}
          >
            💬 Send Message
          </Link>
        )}
      </div>
    </div>
  )
}
