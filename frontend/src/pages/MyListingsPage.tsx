import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { marketplaceApi, ListingData } from '@/api/marketplace'

export default function MyListingsPage() {
  const [listings, setListings] = useState<ListingData[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchMyListings()
  }, [])

  const fetchMyListings = async () => {
    setLoading(true)
    try {
      const res = await marketplaceApi.getMyListings()
      setListings(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleMarkSold = async (id: string) => {
    try {
      await marketplaceApi.markAsSold(id)
      fetchMyListings()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to update.')
    }
  }

  const handleDelete = async (id: string) => {
    if (!window.confirm('Are you sure you want to delete this listing?')) return
    try {
      await marketplaceApi.deleteListing(id)
      fetchMyListings()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to delete.')
    }
  }

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '900px' }}>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: 800 }}>My Marketplace Listings</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Manage your items for sale, update availability, or mark items as sold
          </p>
        </div>

        <Link to="/marketplace" className="btn btn-primary">
          🔍 Browse Marketplace
        </Link>
      </div>

      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : listings.length > 0 ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {listings.map(item => (
            <div key={item.id} className="glass-card" style={{ padding: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '20px' }}>
              <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                <div style={{ width: '64px', height: '64px', borderRadius: '12px', overflow: 'hidden', background: 'var(--gradient-brand)', flexShrink: 0 }}>
                  {item.images && item.images.length > 0 ? (
                    <img
                      src={item.images[0].startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${item.images[0]}` : item.images[0]}
                      alt=""
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    />
                  ) : (
                    <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '24px' }}>📦</div>
                  )}
                </div>

                <div>
                  <div style={{ display: 'flex', gap: '8px', marginBottom: '4px' }}>
                    <span className="badge">{item.category}</span>
                    <span className={`badge ${item.status === 'sold' ? 'alert-error' : 'alert-info'}`} style={{ textTransform: 'uppercase' }}>
                      {item.status}
                    </span>
                  </div>

                  <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '2px' }}>{item.title}</h3>
                  <div style={{ fontSize: '15px', fontWeight: 800, color: '#10B981' }}>₹{item.price}</div>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '10px' }}>
                <Link to={`/marketplace/${item.id}`} className="btn btn-outline btn-sm" style={{ textDecoration: 'none' }}>
                  View Details
                </Link>
                {item.status === 'available' && (
                  <button className="btn btn-primary btn-sm" onClick={() => handleMarkSold(item.id)}>
                    ✓ Mark Sold
                  </button>
                )}
                <button className="btn btn-ghost btn-sm" style={{ color: 'var(--color-error)' }} onClick={() => handleDelete(item.id)}>
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>🏷️</div>
          <h3>No items listed yet</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '8px', marginBottom: '20px' }}>
            Got unused textbooks or lab gear? Sell them to fellow Saveetha students!
          </p>
          <Link to="/marketplace" className="btn btn-primary">Go to Marketplace</Link>
        </div>
      )}

    </div>
  )
}
