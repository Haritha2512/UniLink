import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { partnersApi, ConnectionItem, PendingConnectionsResponse } from '@/api/partners'
import { StudentCard } from '@/components/StudentCard'

export default function MyConnectionsPage() {
  const [tab, setTab] = useState<'active' | 'pending'>('active')
  const [connections, setConnections] = useState<ConnectionItem[]>([])
  const [pending, setPending] = useState<PendingConnectionsResponse>({ incoming: [], outgoing: [] })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
  }, [tab])

  const fetchData = async () => {
    setLoading(true)
    try {
      if (tab === 'active') {
        const res = await partnersApi.getMyConnections()
        setConnections(res.data)
      } else {
        const res = await partnersApi.getPendingRequests()
        setPending(res.data)
      }
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleRespond = async (connectionId: string, status: 'accepted' | 'rejected') => {
    try {
      await partnersApi.respondToRequest(connectionId, status)
      fetchData()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Action failed.')
    }
  }

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '1000px' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <h1 style={{ fontSize: '28px', fontWeight: 800 }}>Peer Connections</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Manage your active study partners and connection requests
          </p>
        </div>

        <Link to="/partners" className="btn btn-primary">
          🔍 Find More Partners
        </Link>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '12px', borderBottom: '1px solid var(--border-default)', marginBottom: '32px' }}>
        <button
          onClick={() => setTab('active')}
          style={{
            background: 'none', border: 'none', padding: '12px 20px',
            fontSize: '15px', fontWeight: 600, cursor: 'pointer',
            color: tab === 'active' ? 'var(--color-primary-light)' : 'var(--text-muted)',
            borderBottom: tab === 'active' ? '2px solid var(--color-primary)' : '2px solid transparent',
            transition: 'all 0.2s'
          }}
        >
          🤝 Active Connections ({connections.length})
        </button>

        <button
          onClick={() => setTab('pending')}
          style={{
            background: 'none', border: 'none', padding: '12px 20px',
            fontSize: '15px', fontWeight: 600, cursor: 'pointer',
            color: tab === 'pending' ? 'var(--color-primary-light)' : 'var(--text-muted)',
            borderBottom: tab === 'pending' ? '2px solid var(--color-primary)' : '2px solid transparent',
            transition: 'all 0.2s',
            display: 'inline-flex', alignItems: 'center', gap: '8px'
          }}
        >
          📥 Pending Requests
          {pending.incoming.length > 0 && (
            <span style={{
              background: 'var(--color-danger)', color: '#fff', fontSize: '11px',
              padding: '2px 8px', borderRadius: 'var(--radius-full)', fontWeight: 700
            }}>
              {pending.incoming.length}
            </span>
          )}
        </button>
      </div>

      {/* Content */}
      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : tab === 'active' ? (
        /* ACTIVE CONNECTIONS GRID */
        connections.length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
            {connections.map(item => (
              <StudentCard key={item.id} student={item.other_user} onConnectionUpdated={fetchData} />
            ))}
          </div>
        ) : (
          <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
            <div style={{ fontSize: '48px', marginBottom: '12px' }}>🤝</div>
            <h3>No active connections yet</h3>
            <p style={{ color: 'var(--text-secondary)', marginTop: '8px', marginBottom: '20px' }}>
              Search for peers in your department or courses to connect and collaborate.
            </p>
            <Link to="/partners" className="btn btn-primary">Find Study Partners</Link>
          </div>
        )
      ) : (
        /* PENDING REQUESTS SECTION */
        <div style={{ display: 'flex', flexDirection: 'column', gap: '36px' }}>

          {/* Incoming Requests */}
          <div>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              📥 Incoming Requests ({pending.incoming.length})
            </h3>

            {pending.incoming.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                {pending.incoming.map(req => (
                  <div key={req.id} className="glass-card" style={{ padding: '20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', flexWrap: 'wrap' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                      <div style={{ width: '48px', height: '48px', borderRadius: '50%', background: 'var(--gradient-brand)', padding: '2px' }}>
                        <div style={{ width: '100%', height: '100%', borderRadius: '50%', background: 'var(--bg-surface)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700 }}>
                          {req.other_user.name.slice(0, 2).toUpperCase()}
                        </div>
                      </div>
                      <div>
                        <h4 style={{ fontSize: '16px', fontWeight: 700 }}>{req.other_user.name}</h4>
                        <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                          {req.other_user.department} • Year {req.other_user.year_of_study}
                        </p>
                        <span className="badge" style={{ marginTop: '4px', fontSize: '11px' }}>
                          ⚡ {req.other_user.match_percentage}% Match
                        </span>
                      </div>
                    </div>

                    <div style={{ display: 'flex', gap: '10px' }}>
                      <button
                        className="btn btn-sm"
                        style={{ background: 'var(--color-success)', color: '#fff' }}
                        onClick={() => handleRespond(req.id, 'accepted')}
                      >
                        ✓ Accept
                      </button>
                      <button
                        className="btn btn-outline btn-sm"
                        onClick={() => handleRespond(req.id, 'rejected')}
                      >
                        Decline
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ padding: '20px', background: 'var(--bg-surface)', borderRadius: 'var(--radius-md)', color: 'var(--text-muted)', fontSize: '14px' }}>
                No incoming connection requests.
              </div>
            )}
          </div>

          {/* Outgoing Requests */}
          <div>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '16px' }}>
              📤 Outgoing Requests Sent ({pending.outgoing.length})
            </h3>

            {pending.outgoing.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {pending.outgoing.map(req => (
                  <div key={req.id} className="glass-card" style={{ padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <span style={{ fontSize: '18px' }}>👤</span>
                      <div>
                        <span style={{ fontWeight: 600, fontSize: '14px' }}>{req.other_user.name}</span>
                        <span style={{ fontSize: '12px', color: 'var(--text-muted)', marginLeft: '12px' }}>
                          {req.other_user.department}
                        </span>
                      </div>
                    </div>
                    <span className="badge" style={{ background: 'var(--bg-elevated)', color: 'var(--text-muted)' }}>
                      Pending Approval
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ padding: '20px', background: 'var(--bg-surface)', borderRadius: 'var(--radius-md)', color: 'var(--text-muted)', fontSize: '14px' }}>
                No pending outgoing requests.
              </div>
            )}
          </div>

        </div>
      )}

    </div>
  )
}
