import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { profileApi, ProfileData } from '@/api/profile'
import { TagInput } from '@/components/TagInput'
import { useAuthStore } from '@/store/authStore'

const SUGGESTED_SUBJECTS = ['Machine Learning', 'Data Structures & Algorithms', 'Web Development', 'Digital Signal Processing', 'Database Systems', 'Software Engineering']
const SUGGESTED_SKILLS = ['Python', 'JavaScript', 'React', 'Java', 'C++', 'UI/UX Design', 'SQL', 'Git', 'Figma', 'PyTorch']
const SUGGESTED_INTERESTS = ['Artificial Intelligence', 'Cybersecurity', 'Cloud Computing', 'App Development', 'Competitive Programming', 'Robotics']

export default function ProfileSetupPage() {
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const [step, setStep] = useState(1)
  const [departments, setDepartments] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [formData, setFormData] = useState<ProfileData>({
    department: '',
    year_of_study: 1,
    bio: '',
    subjects: [],
    academic_interests: [],
    skills: [],
    career_interests: [],
    availability: { weekdays: 'Evening', weekends: 'Afternoon' },
  })

  useEffect(() => {
    profileApi.getDepartments().then(res => {
      setDepartments(res.data)
      if (res.data.length > 0) setFormData(prev => ({ ...prev, department: res.data[0] }))
    }).catch(() => {
      setDepartments([
        'Computer Science & Engineering (CSE)',
        'Artificial Intelligence & Data Science (AI&DS)',
        'Electronics & Communication Engineering (ECE)',
        'Information Technology (IT)',
        'Other'
      ])
    })
  }, [])

  const handleSubmit = async () => {
    if (!formData.department) {
      setError('Please select your department.')
      return
    }
    setLoading(true)
    setError('')
    try {
      await profileApi.createProfile(formData)
      navigate('/profile')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create profile. Please check all fields.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ minHeight: 'calc(100vh - 64px)', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '40px 24px' }}>
      <div className="auth-card animate-fade-up" style={{ maxWidth: '640px', width: '100%' }}>

        {/* Wizard Progress Indicator */}
        <div style={{ marginBottom: '32px' }}>
          <div className="badge" style={{ marginBottom: '12px' }}>🎓 Setup Your Student Profile ({step} of 4)</div>
          <div style={{ display: 'flex', gap: '8px', height: '6px', width: '100%', background: 'var(--bg-elevated)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
            {[1, 2, 3, 4].map(s => (
              <div key={s} style={{ flex: 1, background: s <= step ? 'var(--gradient-brand)' : 'transparent', transition: 'all 0.3s' }} />
            ))}
          </div>
        </div>

        {error && (
          <div className="alert alert-error" style={{ marginBottom: '20px' }}>
            <span>⚠️</span> {error}
          </div>
        )}

        {/* STEP 1: Academic Info */}
        {step === 1 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div>
              <h2 style={{ fontSize: '22px', fontWeight: 700, marginBottom: '6px' }}>Academic Info</h2>
              <p style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>Tell us about your department and year at Saveetha</p>
            </div>

            <div className="form-group">
              <label className="form-label">Department</label>
              <select
                className="form-input"
                value={formData.department}
                onChange={e => setFormData({ ...formData, department: e.target.value })}
              >
                {departments.map(dept => (
                  <option key={dept} value={dept}>{dept}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Year of Study</label>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
                {[1, 2, 3, 4].map(yr => (
                  <button
                    key={yr}
                    type="button"
                    className={`btn ${formData.year_of_study === yr ? 'btn-primary' : 'btn-outline'}`}
                    onClick={() => setFormData({ ...formData, year_of_study: yr })}
                  >
                    Year {yr}
                  </button>
                ))}
              </div>
            </div>

            <button type="button" className="btn btn-primary btn-full" onClick={() => setStep(2)}>
              Next: Bio & Availability →
            </button>
          </div>
        )}

        {/* STEP 2: Bio & Availability */}
        {step === 2 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div>
              <h2 style={{ fontSize: '22px', fontWeight: 700, marginBottom: '6px' }}>Bio & Availability</h2>
              <p style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>Introduce yourself to prospective study partners</p>
            </div>

            <div className="form-group">
              <label className="form-label">About You / Bio</label>
              <textarea
                className="form-input"
                rows={4}
                placeholder="Share your academic goals, project interests, or study habits..."
                value={formData.bio}
                onChange={e => setFormData({ ...formData, bio: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Preferred Study Sessions Availability</label>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                <div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Weekdays</span>
                  <select
                    className="form-input"
                    style={{ marginTop: '4px' }}
                    value={formData.availability.weekdays || 'Evening'}
                    onChange={e => setFormData({ ...formData, availability: { ...formData.availability, weekdays: e.target.value } })}
                  >
                    <option value="Morning">Morning (8 AM - 12 PM)</option>
                    <option value="Afternoon">Afternoon (12 PM - 4 PM)</option>
                    <option value="Evening">Evening (4 PM - 8 PM)</option>
                    <option value="Night">Night (8 PM+)</option>
                  </select>
                </div>
                <div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Weekends</span>
                  <select
                    className="form-input"
                    style={{ marginTop: '4px' }}
                    value={formData.availability.weekends || 'Afternoon'}
                    onChange={e => setFormData({ ...formData, availability: { ...formData.availability, weekends: e.target.value } })}
                  >
                    <option value="Flexible">Flexible</option>
                    <option value="Morning">Morning</option>
                    <option value="Afternoon">Afternoon</option>
                    <option value="Evening">Evening</option>
                  </select>
                </div>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '12px' }}>
              <button type="button" className="btn btn-outline" onClick={() => setStep(1)}>← Back</button>
              <button type="button" className="btn btn-primary" style={{ flex: 1 }} onClick={() => setStep(3)}>Next: Subjects →</button>
            </div>
          </div>
        )}

        {/* STEP 3: Subjects & Academic Interests */}
        {step === 3 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div>
              <h2 style={{ fontSize: '22px', fontWeight: 700, marginBottom: '6px' }}>Subjects & Interests</h2>
              <p style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>Add courses you are currently taking or interested in</p>
            </div>

            <TagInput
              label="Subjects Currently Studying"
              tags={formData.subjects}
              onChange={tags => setFormData({ ...formData, subjects: tags })}
              placeholder="e.g. Machine Learning, DBMS..."
              suggestions={SUGGESTED_SUBJECTS}
            />

            <TagInput
              label="Academic & Research Interests"
              tags={formData.academic_interests}
              onChange={tags => setFormData({ ...formData, academic_interests: tags })}
              placeholder="e.g. AI, Quantum Computing..."
              suggestions={SUGGESTED_INTERESTS}
            />

            <div style={{ display: 'flex', gap: '12px' }}>
              <button type="button" className="btn btn-outline" onClick={() => setStep(2)}>← Back</button>
              <button type="button" className="btn btn-primary" style={{ flex: 1 }} onClick={() => setStep(4)}>Next: Skills & Career →</button>
            </div>
          </div>
        )}

        {/* STEP 4: Skills & Career Interests */}
        {step === 4 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div>
              <h2 style={{ fontSize: '22px', fontWeight: 700, marginBottom: '6px' }}>Skills & Career Aspirations</h2>
              <p style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>Showcase technical & non-technical skills to peers</p>
            </div>

            <TagInput
              label="Technical & Creative Skills"
              tags={formData.skills}
              onChange={tags => setFormData({ ...formData, skills: tags })}
              placeholder="e.g. Python, Figma, React..."
              suggestions={SUGGESTED_SKILLS}
            />

            <TagInput
              label="Career Aspirations"
              tags={formData.career_interests}
              onChange={tags => setFormData({ ...formData, career_interests: tags })}
              placeholder="e.g. Software Engineer, Product Manager..."
            />

            <div style={{ display: 'flex', gap: '12px' }}>
              <button type="button" className="btn btn-outline" onClick={() => setStep(3)}>← Back</button>
              <button
                type="button"
                className="btn btn-primary"
                style={{ flex: 1 }}
                disabled={loading}
                onClick={handleSubmit}
              >
                {loading ? <span className="spinner" /> : '🚀 Complete Profile'}
              </button>
            </div>
          </div>
        )}

      </div>
    </div>
  )
}
