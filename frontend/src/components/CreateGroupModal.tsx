import { useState, useEffect } from 'react'
import { groupsApi } from '@/api/groups'
import { profileApi } from '@/api/profile'

interface CreateGroupModalProps {
  isOpen: boolean
  onClose: () => void
  onCreated: (groupId: string) => void
}

export function CreateGroupModal({ isOpen, onClose, onCreated }: CreateGroupModalProps) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [department, setDepartment] = useState('')
  const [subject, setSubject] = useState('')
  const [departments, setDepartments] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    profileApi.getDepartments().then(res => {
      setDepartments(res.data)
      if (res.data.length > 0) setDepartment(res.data[0])
    }).catch(() => {})
  }, [])

  if (!isOpen) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim() || !description.trim() || !subject.trim()) {
      setError('Please fill in all fields.')
      return
    }

    setLoading(true)
    setError('')
    try {
      const res = await groupsApi.createGroup({ name, description, department, subject })
      onCreated(res.data.id)
      onClose()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create group.')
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
      <div className="glass-card animate-fade-up" style={{ maxWidth: '520px', width: '100%', padding: '32px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 style={{ fontSize: '22px', fontWeight: 800 }}>Create Study Group</h2>
          <button onClick={onClose} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', fontSize: '20px', cursor: 'pointer' }}>×</button>
        </div>

        {error && <div className="alert alert-error" style={{ marginBottom: '16px' }}><span>⚠️</span> {error}</div>}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="form-group">
            <label className="form-label">Group Name</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. AI & Deep Learning Study Squad"
              value={name}
              onChange={e => setName(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Subject / Course</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. Machine Learning, Operating Systems"
              value={subject}
              onChange={e => setSubject(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Department</label>
            <select className="form-input" value={department} onChange={e => setDepartment(e.target.value)}>
              {departments.map(d => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Description</label>
            <textarea
              className="form-input"
              rows={3}
              placeholder="What is the goal of this study group? Specify meeting frequency or topics covered..."
              value={description}
              onChange={e => setDescription(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end', marginTop: '8px' }}>
            <button type="button" className="btn btn-ghost" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? <span className="spinner" /> : '🚀 Create Group'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
