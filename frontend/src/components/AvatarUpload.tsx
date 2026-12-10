import { useState, ChangeEvent } from 'react'
import { profileApi } from '@/api/profile'

interface AvatarUploadProps {
  currentUrl?: string
  name?: string
  onUploaded?: (newUrl: string) => void
}

export function AvatarUpload({ currentUrl, name = 'Student', onUploaded }: AvatarUploadProps) {
  const [preview, setPreview] = useState<string | null>(currentUrl || null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  const getInitials = (n: string) => {
    return n.split(' ').map(p => p[0]).join('').toUpperCase().slice(0, 2)
  }

  const handleFileChange = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      setError('Only JPG, PNG, and WebP images are supported.')
      return
    }

    if (file.size > 5 * 1024 * 1024) {
      setError('Image must be smaller than 5MB.')
      return
    }

    // Local preview
    const reader = new FileReader()
    reader.onloadend = () => setPreview(reader.result as string)
    reader.readAsDataURL(file)

    // Upload API call
    setUploading(true)
    setError('')
    try {
      const res = await profileApi.uploadPicture(file)
      const fullUrl = res.data.profile_picture_url
      setPreview(fullUrl)
      if (onUploaded) onUploaded(fullUrl)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload profile picture.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
      <div style={{
        position: 'relative', width: '96px', height: '96px', borderRadius: '50%',
        background: 'var(--gradient-brand)', padding: '3px', flexShrink: 0
      }}>
        <div style={{
          width: '100%', height: '100%', borderRadius: '50%', overflow: 'hidden',
          background: 'var(--bg-surface)', display: 'flex', alignItems: 'center', justifyContent: 'center'
        }}>
          {preview ? (
            <img
              src={preview.startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${preview}` : preview}
              alt={name}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          ) : (
            <span style={{ fontSize: '28px', fontWeight: 700, color: 'var(--text-primary)' }}>
              {getInitials(name)}
            </span>
          )}
        </div>

        {uploading && (
          <div style={{
            position: 'absolute', inset: 0, borderRadius: '50%',
            background: 'rgba(8,11,20,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}>
            <div className="spinner" />
          </div>
        )}
      </div>

      <div>
        <label className="btn btn-outline btn-sm" style={{ cursor: 'pointer', display: 'inline-flex' }}>
          📷 {uploading ? 'Uploading...' : 'Change Photo'}
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={handleFileChange}
            disabled={uploading}
            style={{ display: 'none' }}
          />
        </label>
        <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '6px' }}>
          JPG, PNG or WebP under 5MB
        </p>
        {error && <p style={{ fontSize: '12px', color: 'var(--color-danger)', marginTop: '4px' }}>{error}</p>}
      </div>
    </div>
  )
}
