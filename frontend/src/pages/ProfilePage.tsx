import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { profileApi, ProfileResponse } from '@/api/profile'
import { AvatarUpload } from '@/components/AvatarUpload'
import { TagInput } from '@/components/TagInput'
import { useAuthStore } from '@/store/authStore'

export default function ProfilePage() {
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const [profile, setProfile] = useState<ProfileResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  // Edit State
  const [editForm, setEditForm] = useState({
    bio: '',
    department: '',
    year_of_study: 1,
    subjects: [] as string[],
    academic_interests: [] as string[],
    skills: [] as string[],
    career_interests: [] as string[],
  })

  useEffect(() => {
    fetchProfile()
  }, [])

  const fetchProfile = async () => {
    setLoading(true)
    try {
      const res = await profileApi.getMyProfile()
      setProfile(res.data)
      setEditForm({
        bio: res.data.bio || '',
        department: res.data.department,
        year_of_study: res.data.year_of_study,
        subjects: res.data.subjects || [],
        academic_interests: res.data.academic_interests || [],
        skills: res.data.skills || [],
        career_interests: res.data.career_interests || [],
      })
    } catch (err: any) {
      if (err.response?.status === 404) {
        navigate('/profile/setup')
      } else {
        setError('Failed to load profile.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    setSaving(true)
    try {
      const res = await profileApi.updateProfile(editForm)
      setProfile(res.data)
      setEditing(false)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update profile.')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div style={{ minHeight: '60vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="spinner" style={{ width: '40px', height: '40px' }} />
      </div>
    )
  }

  if (!profile) return null

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '960px' }}>

      {/* Profile Banner / Header */}
      <div className="glass-card" style={{ padding: '36px', marginBottom: '32px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '24px' }}>

          <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
            <AvatarUpload
              currentUrl={profile.profile_picture_url}
              name={profile.name}
              onUploaded={(url) => setProfile({ ...profile, profile_picture_url: url })}
            />

            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
                <h1 style={{ fontSize: '28px', fontWeight: 800 }}>{profile.name}</h1>
                <span className="badge">Verified Student</span>
              </div>

              <p style={{ color: 'var(--text-secondary)', fontSize: '15px', marginBottom: '12px' }}>
                {profile.email}
              </p>

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                <span style={{
                  padding: '4px 12px', borderRadius: 'var(--radius-full)', fontSize: '13px', fontWeight: 600,
                  background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)', border: '1px solid var(--border-primary)'
                }}>
                  🏫 {profile.department}
                </span>
                <span style={{
                  padding: '4px 12px', borderRadius: 'var(--radius-full)', fontSize: '13px', fontWeight: 600,
                  background: 'rgba(6,182,212,0.1)', color: 'var(--color-accent-light)', border: '1px solid rgba(6,182,212,0.3)'
                }}>
                  🎓 Year {profile.year_of_study} Student
                </span>
              </div>
            </div>
          </div>

          <button
            className={`btn ${editing ? 'btn-outline' : 'btn-primary'}`}
            onClick={() => setEditing(!editing)}
          >
            {editing ? 'Cancel Editing' : '✏️ Edit Profile'}
          </button>
        </div>
      </div>

      {error && (
        <div className="alert alert-error" style={{ marginBottom: '24px' }}>
          <span>⚠️</span> {error}
        </div>
      )}

      {/* EDIT MODE */}
      {editing ? (
        <div className="glass-card" style={{ padding: '32px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
          <h2 style={{ fontSize: '22px', fontWeight: 700 }}>Edit Profile Information</h2>

          <div className="form-group">
            <label className="form-label">Bio</label>
            <textarea
              className="form-input"
              rows={3}
              value={editForm.bio}
              onChange={e => setEditForm({ ...editForm, bio: e.target.value })}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Year of Study</label>
            <select
              className="form-input"
              value={editForm.year_of_study}
              onChange={e => setEditForm({ ...editForm, year_of_study: Number(e.target.value) })}
            >
              <option value={1}>Year 1 (Freshman)</option>
              <option value={2}>Year 2 (Sophomore)</option>
              <option value={3}>Year 3 (Junior)</option>
              <option value={4}>Year 4 (Senior)</option>
            </select>
          </div>

          <TagInput
            label="Subjects Currently Studying"
            tags={editForm.subjects}
            onChange={tags => setEditForm({ ...editForm, subjects: tags })}
          />

          <TagInput
            label="Academic & Research Interests"
            tags={editForm.academic_interests}
            onChange={tags => setEditForm({ ...editForm, academic_interests: tags })}
          />

          <TagInput
            label="Technical & Creative Skills"
            tags={editForm.skills}
            onChange={tags => setEditForm({ ...editForm, skills: tags })}
          />

          <TagInput
            label="Career Aspirations"
            tags={editForm.career_interests}
            onChange={tags => setEditForm({ ...editForm, career_interests: tags })}
          />

          <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end', marginTop: '12px' }}>
            <button type="button" className="btn btn-ghost" onClick={() => setEditing(false)}>Cancel</button>
            <button type="button" className="btn btn-primary" disabled={saving} onClick={handleSave}>
              {saving ? <span className="spinner" /> : '💾 Save Changes'}
            </button>
          </div>
        </div>
      ) : (
        /* DISPLAY MODE */
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px' }}>

          {/* Left Column: Bio & Availability */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
            <div className="glass-card" style={{ padding: '28px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                📝 About Me
              </h3>
              <p style={{ color: 'var(--text-secondary)', lineHeight: 1.7, fontSize: '14px' }}>
                {profile.bio || 'No bio added yet. Click Edit Profile to introduce yourself!'}
              </p>
            </div>

            <div className="glass-card" style={{ padding: '28px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                ⏰ Availability
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'var(--bg-elevated)', borderRadius: 'var(--radius-md)' }}>
                  <span style={{ color: 'var(--text-muted)', fontSize: '13px' }}>Weekdays</span>
                  <span style={{ fontWeight: 600, fontSize: '13px', color: 'var(--color-primary-light)' }}>
                    {profile.availability?.weekdays || 'Evening'}
                  </span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: 'var(--bg-elevated)', borderRadius: 'var(--radius-md)' }}>
                  <span style={{ color: 'var(--text-muted)', fontSize: '13px' }}>Weekends</span>
                  <span style={{ fontWeight: 600, fontSize: '13px', color: 'var(--color-accent-light)' }}>
                    {profile.availability?.weekends || 'Afternoon'}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column: Skills, Subjects, Interests */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>

            {/* Skills */}
            <div className="glass-card" style={{ padding: '28px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                💡 Skills & Expertise
              </h3>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                {profile.skills?.length ? (
                  profile.skills.map((skill, idx) => (
                    <span key={idx} style={{
                      padding: '6px 14px', borderRadius: 'var(--radius-full)', fontSize: '13px',
                      background: 'var(--bg-elevated)', border: '1px solid var(--border-primary)', color: 'var(--text-primary)'
                    }}>
                      ⚡ {skill}
                    </span>
                  ))
                ) : (
                  <span style={{ color: 'var(--text-muted)', fontSize: '13px' }}>No skills added yet.</span>
                )}
              </div>
            </div>

            {/* Subjects & Interests */}
            <div className="glass-card" style={{ padding: '28px' }}>
              <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                📚 Subjects Currently Studying
              </h3>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '20px' }}>
                {profile.subjects?.length ? (
                  profile.subjects.map((sub, idx) => (
                    <span key={idx} style={{
                      padding: '6px 14px', borderRadius: 'var(--radius-full)', fontSize: '13px',
                      background: 'var(--bg-surface)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)'
                    }}>
                      📖 {sub}
                    </span>
                  ))
                ) : (
                  <span style={{ color: 'var(--text-muted)', fontSize: '13px' }}>No subjects added.</span>
                )}
              </div>

              <h4 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '10px' }}>Academic Interests</h4>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                {profile.academic_interests?.map((int, idx) => (
                  <span key={idx} className="badge" style={{ fontSize: '12px' }}>🎯 {int}</span>
                ))}
              </div>
            </div>

          </div>

        </div>
      )}

    </div>
  )
}
