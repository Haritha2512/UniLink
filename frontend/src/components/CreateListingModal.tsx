import { useState, ChangeEvent } from 'react'
import { marketplaceApi } from '@/api/marketplace'

interface CreateListingModalProps {
  isOpen: boolean
  onClose: () => void
  onCreated: (listingId: string) => void
}

export function CreateListingModal({ isOpen, onClose, onCreated }: CreateListingModalProps) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('Textbooks')
  const [price, setPrice] = useState<number | ''>('')
  const [condition, setCondition] = useState('Like New')
  const [imageFiles, setImageFiles] = useState<FileList | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  if (!isOpen) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title.trim() || !description.trim() || price === '') {
      setError('Please fill in all required fields.')
      return
    }

    setLoading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('title', title.trim())
      formData.append('description', description.trim())
      formData.append('category', category)
      formData.append('price', String(price))
      formData.append('condition', condition)

      if (imageFiles) {
        for (let i = 0; i < imageFiles.length; i++) {
          formData.append('image_files', imageFiles[i])
        }
      }

      const res = await marketplaceApi.createListing(formData)
      onCreated(res.data.id)
      onClose()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to post listing.')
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
      <div className="glass-card animate-fade-up" style={{ maxWidth: '540px', width: '100%', padding: '32px', maxHeight: '90vh', overflowY: 'auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 style={{ fontSize: '22px', fontWeight: 800 }}>List Item for Sale</h2>
          <button onClick={onClose} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', fontSize: '20px', cursor: 'pointer' }}>×</button>
        </div>

        {error && <div className="alert alert-error" style={{ marginBottom: '16px' }}><span>⚠️</span> {error}</div>}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="form-group">
            <label className="form-label">Item Title *</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. Engineering Physics Textbook / Scientific Calculator FX-991EX"
              value={title}
              onChange={e => setTitle(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div className="form-group">
              <label className="form-label">Category *</label>
              <select className="form-input" value={category} onChange={e => setCategory(e.target.value)}>
                <option value="Textbooks">📚 Textbooks</option>
                <option value="Electronics">🔌 Electronics</option>
                <option value="Lab Equipment">🔬 Lab Equipment</option>
                <option value="Hostel Essentials">🛌 Hostel Essentials</option>
                <option value="Stationery">✏️ Stationery</option>
                <option value="Other">🛒 Other</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Condition *</label>
              <select className="form-input" value={condition} onChange={e => setCondition(e.target.value)}>
                <option value="Brand New">✨ Brand New</option>
                <option value="Like New">🌟 Like New</option>
                <option value="Good">👍 Good</option>
                <option value="Fair">👌 Fair</option>
              </select>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Price (₹ INR) *</label>
            <input
              type="number"
              className="form-input"
              placeholder="e.g. 450"
              value={price}
              onChange={e => setPrice(e.target.value ? Number(e.target.value) : '')}
              min="0"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Item Photos (Select multiple images)</label>
            <input
              type="file"
              accept="image/*"
              multiple
              className="form-input"
              onChange={(e: ChangeEvent<HTMLInputElement>) => setImageFiles(e.target.files)}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Item Description *</label>
            <textarea
              className="form-input"
              rows={4}
              placeholder="Include details on edition, usage duration, reason for selling, or pick-up location inside campus..."
              value={description}
              onChange={e => setDescription(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end', marginTop: '8px' }}>
            <button type="button" className="btn btn-ghost" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? <span className="spinner" /> : '🏷️ Publish Listing'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
