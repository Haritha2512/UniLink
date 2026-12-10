import { Link } from 'react-router-dom'

const features = [
  { icon: '🤝', title: 'Study Partner Matching', desc: 'Find peers in your department, year, and subjects for collaborative learning.' },
  { icon: '📚', title: 'Academic Hub', desc: 'Form study groups, share notes, find project teammates, and tackle assignments together.' },
  { icon: '🎯', title: 'Events & Opportunities', desc: 'Discover hackathons, workshops, seminars, and club activities on campus.' },
  { icon: '🛒', title: 'Campus Marketplace', desc: 'Buy and sell textbooks, gadgets, and hostel essentials with verified Saveetha students.' },
  { icon: '💬', title: 'Real-time Messaging', desc: 'Connect instantly with study partners, teammates, and sellers through built-in chat.' },
  { icon: '🔐', title: 'Verified Community', desc: 'Exclusive to @saveetha.com emails — a trusted, safe campus-only network.' },
]

const stats = [
  { value: '5000+', label: 'Students' },
  { value: '50+', label: 'Departments' },
  { value: '200+', label: 'Study Groups' },
  { value: '1000+', label: 'Marketplace Listings' },
]

export default function LandingPage() {
  return (
    <div style={{ minHeight: '100vh' }}>

      {/* ── Hero ───────────────────────────────────────────────── */}
      <section style={{
        minHeight: 'calc(100vh - 64px)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        textAlign: 'center', padding: '80px 24px',
        position: 'relative', overflow: 'hidden',
      }}>
        {/* Glow orbs */}
        <div style={{
          position: 'absolute', width: 600, height: 600, borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 70%)',
          top: '50%', left: '50%', transform: 'translate(-50%,-50%)',
          pointerEvents: 'none',
        }} />
        <div style={{
          position: 'absolute', width: 300, height: 300, borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(6,182,212,0.08) 0%, transparent 70%)',
          top: '20%', right: '10%', pointerEvents: 'none',
        }} />

        <div style={{ maxWidth: 720, position: 'relative' }} className="animate-fade-up">
          <div className="badge" style={{ marginBottom: 24 }}>
            🎓 Exclusively for Saveetha University Students
          </div>
          <h1 style={{
            fontFamily: 'var(--font-display)',
            fontSize: 'clamp(40px, 7vw, 80px)',
            fontWeight: 800, lineHeight: 1.1, marginBottom: 24,
            background: 'linear-gradient(135deg, #f1f5f9 0%, #6366f1 50%, #06b6d4 100%)',
            WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
            backgroundClip: 'text',
          }}>
            Your Campus.<br />Your Network.
          </h1>
          <p style={{ fontSize: 18, color: 'var(--text-secondary)', marginBottom: 40, maxWidth: 560, margin: '0 auto 40px' }}>
            UniLink connects Saveetha University students for academic collaboration,
            study partner matching, campus events, and peer-to-peer exchange — all in one secure platform.
          </p>
          <div className="flex justify-center gap-4" style={{ flexWrap: 'wrap' }}>
            <Link to="/register" className="btn btn-primary btn-lg animate-pulse-glow">
              🚀 Join UniLink Free
            </Link>
            <Link to="/login" className="btn btn-outline btn-lg">
              Sign In →
            </Link>
          </div>
          <p style={{ marginTop: 16, fontSize: 13, color: 'var(--text-muted)' }}>
            Requires an official @saveetha.com email address
          </p>
        </div>
      </section>

      {/* ── Stats ──────────────────────────────────────────────── */}
      <section style={{ padding: '48px 24px', borderTop: '1px solid var(--border-subtle)', borderBottom: '1px solid var(--border-subtle)' }}>
        <div className="container">
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: 24, textAlign: 'center' }}>
            {stats.map((s) => (
              <div key={s.label}>
                <div style={{ fontSize: 36, fontWeight: 800, fontFamily: 'var(--font-display)', background: 'var(--gradient-brand)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', backgroundClip: 'text' }}>
                  {s.value}
                </div>
                <div style={{ color: 'var(--text-secondary)', fontSize: 14, marginTop: 4 }}>{s.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Features ───────────────────────────────────────────── */}
      <section style={{ padding: '96px 24px' }}>
        <div className="container">
          <div style={{ textAlign: 'center', marginBottom: 64 }}>
            <h2 style={{ fontSize: 40, fontWeight: 700, marginBottom: 16 }}>Everything you need on campus</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: 17, maxWidth: 520, margin: '0 auto' }}>
              One platform — academic collaboration, events, messaging, and marketplace.
            </p>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 24 }}>
            {features.map((f) => (
              <div key={f.title} className="glass-card" style={{
                padding: 32, cursor: 'default',
                transition: 'transform var(--transition-base), box-shadow var(--transition-base)',
                background: 'var(--gradient-card)',
              }}
                onMouseEnter={(e) => {
                  const el = e.currentTarget as HTMLElement
                  el.style.transform = 'translateY(-6px)'
                  el.style.boxShadow = 'var(--shadow-glow)'
                }}
                onMouseLeave={(e) => {
                  const el = e.currentTarget as HTMLElement
                  el.style.transform = 'translateY(0)'
                  el.style.boxShadow = ''
                }}
              >
                <div style={{ fontSize: 36, marginBottom: 16 }}>{f.icon}</div>
                <h3 style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>{f.title}</h3>
                <p style={{ fontSize: 14, lineHeight: 1.6 }}>{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA ────────────────────────────────────────────────── */}
      <section style={{ padding: '80px 24px', textAlign: 'center' }}>
        <div style={{
          maxWidth: 600, margin: '0 auto',
          padding: 64,
          background: 'var(--gradient-card)',
          border: '1px solid var(--border-primary)',
          borderRadius: 'var(--radius-xl)',
          boxShadow: 'var(--shadow-glow)',
        }}>
          <h2 style={{ fontSize: 36, fontWeight: 700, marginBottom: 16 }}>
            Ready to connect with your campus?
          </h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 32 }}>
            Join thousands of Saveetha students already collaborating on UniLink.
          </p>
          <Link to="/register" className="btn btn-primary btn-lg">
            Get Started — It's Free 🎓
          </Link>
        </div>
      </section>

      {/* ── Footer ─────────────────────────────────────────────── */}
      <footer style={{ borderTop: '1px solid var(--border-subtle)', padding: '32px 24px', textAlign: 'center' }}>
        <div className="logo" style={{ justifyContent: 'center', marginBottom: 8 }}>
          <div className="logo-icon">🔗</div>
          UniLink
        </div>
        <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>
          © 2024 UniLink — Saveetha University Student Platform. All rights reserved.
        </p>
      </footer>
    </div>
  )
}
