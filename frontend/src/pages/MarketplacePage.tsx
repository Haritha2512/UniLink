import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { marketplaceApi, ListingData } from '@/api/marketplace'
import { CreateListingModal } from '@/components/CreateListingModal'

const CATEGORIES = [
  { id: 'all', label: '🛒 All Items' },
  { id: 'Textbooks', label: '📚 Textbooks' },
  { id: 'Electronics', label: '🔌 Electronics' },
  { id: 'Lab Equipment', label: '🔬 Lab Equipment' },
  { id: 'Hostel Essentials', label: '宿 Hostel Essentials' },
  { id: 'Stationery', label: '✏️ Stationery' },
  { id: 'Other', label: '🛍️ Other' },
]

export default function MarketplacePage() {
  const navigate = useNavigate()
  const [category, setCategory] = useState('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [maxPriceFilter, setMaxPriceFilter] = useState<number | ''>('')
  const [items, setItems] = useState<ListingData[]>([])
  const [loading, setLoading] = useState(true)
  const [isModalOpen, setIsModalOpen] = useState(false)

  useEffect(() => {
    fetchListings()
  }, [category])

  const fetchListings = async () => {
    setLoading(true)
    try {
      const res = await marketplaceApi.listItems({
        category: category === 'all' ? undefined : category,
        query: searchQuery || undefined,
        max_price: maxPriceFilter ? Number(maxPriceFilter) : undefined,
      })
      setItems(res.data.items)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    fetchListings()
  }

  return (
    <div className="container" style={{ padding: '40px 24px' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', marginBottom: '32px' }}>
        <div>
          <div className="badge" style={{ marginBottom: '8px' }}>🛒 Saveetha Peer-to-Peer Market</div>
          <h1 style={{ fontSize: '32px', fontWeight: 800 }}>Campus Marketplace</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Buy and sell textbooks, electronics, lab equipment, and hostel essentials verified by campus email
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <Link to="/marketplace/my" className="btn btn-outline">
            📦 My Listings
          </Link>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
            ➕ Sell an Item
          </button>
        </div>
      </div>

      {/* Category Pills & Filters */}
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

        {/* Search & Price Filter Bar */}
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
          <div style={{ display: 'flex', gap: '12px', flex: 1, maxWidth: '580px' }}>
            <input
              type="text"
              className="form-input"
              placeholder="Search item title, description, or course..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{ fontSize: '13px' }}
            />
            <input
              type="number"
              className="form-input"
              placeholder="Max ₹ price"
              value={maxPriceFilter}
              onChange={e => setMaxPriceFilter(e.target.value ? Number(e.target.value) : '')}
              style={{ width: '130px', fontSize: '13px' }}
            />
            <button type="submit" className="btn btn-primary btn-sm">Filter</button>
          </div>
        </form>

      </div>

      {/* Item Cards Grid */}
      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : items.length > 0 ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '24px' }}>
          {items.map(item => (
            <div
              key={item.id}
              className="glass-card"
              style={{
                padding: '0', overflow: 'hidden', display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
                transition: 'transform 0.2s, box-shadow 0.2s'
              }}
              onMouseEnter={e => e.currentTarget.style.transform = 'translateY(-4px)'}
              onMouseLeave={e => e.currentTarget.style.transform = 'translateY(0)'}
            >
              <div>
                {/* Photo Preview or Placeholder */}
                <div style={{ height: '180px', width: '100%', position: 'relative', overflow: 'hidden', background: 'var(--gradient-brand)' }}>
                  {item.images && item.images.length > 0 ? (
                    <img
                      src={item.images[0].startsWith('/static') ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${item.images[0]}` : item.images[0]}
                      alt={item.title}
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    />
                  ) : (
                    <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '54px' }}>
                      📦
                    </div>
                  )}

                  {/* Price Tag Badge */}
                  <div style={{ position: 'absolute', top: 12, right: 12 }}>
                    <span style={{
                      padding: '6px 14px', borderRadius: 'var(--radius-full)', fontSize: '14px', fontWeight: 800,
                      background: 'rgba(8,11,20,0.9)', color: '#10B981', border: '1px solid #10B981'
                    }}>
                      ₹{item.price}
                    </span>
                  </div>

                  {/* Condition Badge */}
                  <div style={{ position: 'absolute', bottom: 12, left: 12 }}>
                    <span className="badge" style={{ background: 'rgba(8,11,20,0.85)', color: '#fff' }}>
                      {item.condition}
                    </span>
                  </div>
                </div>

                {/* Content */}
                <div style={{ padding: '20px' }}>
                  <span style={{ fontSize: '11px', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                    {item.category}
                  </span>
                  <h3 style={{ fontSize: '17px', fontWeight: 700, marginTop: '4px', marginBottom: '8px', lineHeight: 1.3 }}>{item.title}</h3>

                  <p style={{
                    fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '16px', lineHeight: 1.5,
                    display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'
                  }}>
                    {item.description}
                  </p>

                  <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                    👤 Seller: {item.seller_name}
                  </div>
                </div>
              </div>

              {/* Card Footer */}
              <div style={{ padding: '0 20px 20px 20px' }}>
                <Link to={`/marketplace/${item.id}`} className="btn btn-primary btn-full btn-sm" style={{ textDecoration: 'none' }}>
                  View Item & Contact Seller →
                </Link>
              </div>

            </div>
          ))}
        </div>
      ) : (
        <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>🛒</div>
          <h3>No items listed yet</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '8px', marginBottom: '20px' }}>
            Be the first student to post a textbook, lab coat, or gadget for sale!
          </p>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>Sell an Item</button>
        </div>
      )}

      {/* Create Modal */}
      <CreateListingModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onCreated={(id) => navigate(`/marketplace/${id}`)}
      />

    </div>
  )
}
