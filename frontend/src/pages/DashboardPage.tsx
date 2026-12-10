import { useAuthStore } from '@/store/authStore'
import { Link } from 'react-router-dom'

export default function DashboardPage() {
  const { user } = useAuthStore()

  return (
    <div className="container" style={{ padding: '48px 24px' }}>
      {/* Welcome Banner */}
      <div style={{
        padding: 40,
        background: 'var(--gradient-card)',
        border: '1px solid var(--border-primary)',
        borderRadius: 'var(--radius-xl)',
        marginBottom: 40,
        boxShadow: 'var(--shadow-glow)',
        position: 'relative', overflow: 'hidden',
      }}>
        <div style={{
          position: 'absolute', width: 300, height: 300, borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(99,102,241,0.1) 0%, transparent 70%)',
          right: -100, top: -100, pointerEvents: 'none',
        }} />
        <div className="badge" style={{ marginBottom: 16 }}>🎓 Saveetha University</div>
        <h1 style={{ fontSize: 32, fontWeight: 700, marginBottom: 8 }}>
          Welcome back, {user?.name?.split(' ')[0]}! 👋
        </h1>
        <p style={{ color: 'var(--text-secondary)' }}>
          {user?.email} — Your campus network is ready.
        </p>
      </div>

      {/* Quick Links Grid */}
      <h2 style={{ fontSize: 20, fontWeight: 600, marginBottom: 20 }}>Quick Access</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 20, marginBottom: 40 }}>
        {[
          { icon: '👤', title: 'My Profile',       desc: 'Set up your student profile',     to: '/profile',      color: '#6366f1' },
          { icon: '🤝', title: 'Find Partners',    desc: 'Match with study partners',       to: '/partners',     color: '#06b6d4' },
          { icon: '📚', title: 'Collaboration Hub',desc: 'Groups, notes & project teams',   to: '/groups',       color: '#10b981' },
          { icon: '🎯', title: 'Events',           desc: 'Hackathons & campus activities',  to: '/events',       color: '#f59e0b' },
          { icon: '🛒', title: 'Marketplace',      desc: 'Buy & sell campus essentials',    to: '/marketplace',  color: '#ef4444' },
          { icon: '💬', title: 'Messages',         desc: 'Chat with peers & sellers',       to: '/messages',     color: '#8b5cf6' },
        ].map((item) => (
          <Link
            key={item.to}
            to={item.to}
            style={{ textDecoration: 'none' }}
          >
            <div className="glass-card" style={{
              padding: 24, cursor: 'pointer',
              transition: 'all var(--transition-base)',
              height: '100%',
            }}
              onMouseEnter={(e) => {
                const el = e.currentTarget as HTMLElement
                el.style.transform = 'translateY(-4px)'
                el.style.borderColor = item.color + '66'
                el.style.boxShadow = `0 8px 30px ${item.color}22`
              }}
              onMouseLeave={(e) => {
                const el = e.currentTarget as HTMLElement
                el.style.transform = 'translateY(0)'
                el.style.borderColor = ''
                el.style.boxShadow = ''
              }}
            >
              <div style={{
                width: 48, height: 48, borderRadius: 'var(--radius-md)',
                background: item.color + '22',
                border: `1px solid ${item.color}44`,
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: 22, marginBottom: 12,
              }}>
                {item.icon}
              </div>
              <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 4 }}>{item.title}</h3>
              <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>{item.desc}</p>
            </div>
          </Link>
        ))}
      </div>

      {/* Phase notice */}
      <div className="alert alert-info">
        <span>🚧</span>
        <div>
          <strong>Phase 1 Complete</strong> — Authentication is live.
          Profile setup, study partner matching, and more features are coming in the next phases.
        </div>
      </div>
    </div>
  )
}
