import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { marketplaceApi, ListingData } from '@/api/marketplace'

export default function ListingDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const [item, setItem] = useState<ListingData | null>(null)
  const [activeImgIndex, setActiveImgIndex] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (id) fetchDetail()
  }, [id])

  const fetchDetail = async () => {
    setLoading(true)
    try {
      const res = await marketplaceApi.getItemDetail(id!)
      setItem(res.data)
    } catch {
      navigate('/marketplace')
    } finally {
      setLoading(false)
    }
  }

  const handleMarkSold = async () => {
    if (!item) return
    try {
      await marketplaceApi.markAsSold(item.id)
      fetchDetail()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to update.')
    }
  }

  const handleDelete = async () => {
    if (!item || !window.confirm('Are you sure you want to delete this listing?')) return
    try {
      await marketplaceApi.deleteListing(item.id)
      navigate('/marketplace')
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to delete.')
    }
  }

  if (loading || !item) {
    return (
      <div style={{ minHeight: '60vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="spinner" style={{ width: '40px', height: '40px' }} />
      </div>
    )
  }

  const images = item.images && item.images.length > 0 ? item.images : []

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '960px' }}>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '32px' }}>

        {/* Left Column: Image Gallery / Carousel */}
        <div>
          <div className="glass-card" style={{ padding: 0, overflow: 'hidden', height: '360px', position: 'relative', background: 'var(--gradient-brand)' }}>
            {images.length > 0 ? (
              <img
                src={images[activeImgIndex].startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${images[activeImgIndex]}` : images[activeImgIndex]}
                alt={item.title}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            ) : (
              <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '96px' }}>
                📦
              </div>
            )}

            {item.status === 'sold' && (
              <div style={{
                position: 'absolute', inset: 0, background: 'rgba(8,11,20,0.75)',
                display: 'flex', alignItems: 'center', justifyContent: 'center'
              }}>
                <span style={{ fontSize: '24px', fontWeight: 800, color: '#EF4444', border: '3px solid #EF4444', padding: '8px 24px', borderRadius: '8px', transform: 'rotate(-10deg)' }}>
                  SOLD
                </span>
              </div>
            )}
          </div>

          {/* Thumbnails */}
          {images.length > 1 && (
            <div style={{ display: 'flex', gap: '10px', marginTop: '12px', overflowX: 'auto', paddingBottom: '4px' }}>
              {images.map((img, idx) => (
                <button
                  key={idx}
                  onClick={() => setActiveImgIndex(idx)}
                  style={{
                    width: '64px', height: '64px', borderRadius: '8px', overflow: 'hidden', padding: 0,
                    border: activeImgIndex === idx ? '2px solid var(--color-primary)' : '1px solid var(--border-default)',
                    cursor: 'pointer', opacity: activeImgIndex === idx ? 1 : 0.6
                  }}
                >
                  <img
                    src={img.startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${img}` : img}
                    alt=""
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Right Column: Listing Info & Seller Details */}
        <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', gap: '8px', marginBottom: '10px' }}>
              <span className="badge" style={{ textTransform: 'uppercase' }}>{item.category}</span>
              <span className="badge" style={{ background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)' }}>
                {item.condition}
              </span>
            </div>

            <h1 style={{ fontSize: '28px', fontWeight: 800, marginBottom: '12px' }}>{item.title}</h1>

            <div style={{ fontSize: '32px', fontWeight: 800, color: '#10B981', marginBottom: '20px' }}>
              ₹{item.price}
            </div>

            <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '8px' }}>Description</h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '24px', whiteSpace: 'pre-line' }}>
              {item.description}
            </p>

            {/* Seller Info Box */}
            <div className="glass-card" style={{ padding: '20px', marginBottom: '24px' }}>
              <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px' }}>SELLER INFORMATION</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div style={{
                  width: '44px', height: '44px', borderRadius: '50%', background: 'var(--gradient-brand)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '16px'
                }}>
                  {item.seller_name.slice(0, 2).toUpperCase()}
                </div>
                <div>
                  <h4 style={{ fontSize: '16px', fontWeight: 700 }}>{item.seller_name}</h4>
                  <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>🎓 {item.seller_email}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Action CTAs */}
          <div>
            {item.is_seller ? (
              <div style={{ display: 'flex', gap: '12px' }}>
                {item.status === 'available' && (
                  <button className="btn btn-primary btn-full" onClick={handleMarkSold}>
                    ✓ Mark as Sold
                  </button>
                )}
                <button className="btn btn-outline" style={{ color: 'var(--color-error)' }} onClick={handleDelete}>
                  🗑️ Delete
                </button>
              </div>
            ) : item.status === 'available' ? (
              <div style={{ display: 'flex', gap: '12px' }}>
                <a
                  href={`mailto:${item.seller_email}?subject=Interested in buying: ${encodeURIComponent(item.title)}`}
                  className="btn btn-primary btn-full"
                  style={{ textDecoration: 'none', textAlign: 'center' }}
                >
                  ✉️ Contact Seller via Email
                </a>
              </div>
            ) : (
              <div className="alert alert-info">
                This item has been marked as <strong>SOLD</strong>.
              </div>
            )}
          </div>

        </div>

      </div>

    </div>
  )
}
