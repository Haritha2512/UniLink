import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { authApi } from '@/api/auth'
import { NotificationBell } from '@/components/NotificationBell'

export function Navbar() {
  const { isAuthenticated, user, logout, refreshToken } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await authApi.logout(refreshToken ?? undefined)
    } catch { /* ignore */ }
    logout()
    navigate('/')
  }

  return (
    <nav className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="logo">
          <div className="logo-icon">🔗</div>
          UniLink
        </Link>

        <div className="flex items-center gap-4">
          {isAuthenticated ? (
            <>
              <Link to="/dashboard" className="btn btn-ghost btn-sm">Dashboard</Link>
              <NotificationBell />
              <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>
                {user?.name?.split(' ')[0]}
              </span>
              <button onClick={handleLogout} className="btn btn-outline btn-sm">
                Sign Out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-ghost btn-sm">Sign In</Link>
              <Link to="/register" className="btn btn-primary btn-sm">Join UniLink</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}
