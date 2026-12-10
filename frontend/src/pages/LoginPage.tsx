import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/store/authStore'

const schema = z.object({
  email: z
    .string()
    .email('Enter a valid email')
    .refine((v) => v.toLowerCase().endsWith('@saveetha.com'), {
      message: 'Only @saveetha.com emails are allowed',
    }),
  password: z.string().min(1, 'Password is required'),
})

type FormData = z.infer<typeof schema>

export default function LoginPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { setAuth, setPendingEmail } = useAuthStore()
  const [serverError, setServerError] = useState('')
  const [loading, setLoading] = useState(false)

  const from = (location.state as any)?.from?.pathname || '/dashboard'

  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormData) => {
    setLoading(true)
    setServerError('')
    try {
      const res = await authApi.login(data)
      setAuth(res.data.user, res.data.tokens.access_token, res.data.tokens.refresh_token)
      navigate(from, { replace: true })
    } catch (err: any) {
      const status = err.response?.status
      const detail = err.response?.data?.detail
      if (status === 403 && detail?.includes('OTP')) {
        setPendingEmail(data.email)
        navigate('/verify-otp')
        return
      }
      setServerError(detail || 'Login failed. Please check your credentials.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      {/* ── Hero Side ─────────────────────────────────────────── */}
      <div className="auth-hero">
        <div style={{ position: 'relative', zIndex: 1 }}>
          <Link to="/" className="logo" style={{ marginBottom: 48, display: 'inline-flex' }}>
            <div className="logo-icon">🔗</div>
            UniLink
          </Link>
          <h2 style={{ fontSize: 36, fontWeight: 700, marginBottom: 16 }}>
            Welcome back to<br />your campus network
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 16, marginBottom: 40 }}>
            Continue collaborating, connecting, and growing with your fellow Saveetha students.
          </p>
          <div style={{
            padding: 24, background: 'var(--gradient-card)',
            border: '1px solid var(--border-primary)', borderRadius: 'var(--radius-lg)',
          }}>
            <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 4 }}>🔐 Secure Login</p>
            <p style={{ fontSize: 14, color: 'var(--text-secondary)' }}>
              Only verified Saveetha University students with @saveetha.com email addresses can access UniLink.
            </p>
          </div>
        </div>
      </div>

      {/* ── Form Side ─────────────────────────────────────────── */}
      <div className="auth-form-side">
        <div className="auth-card animate-fade-up">
          <div style={{ marginBottom: 32 }}>
            <Link to="/" className="logo" style={{ marginBottom: 24, display: 'inline-flex' }}>
              <div className="logo-icon">🔗</div>
              UniLink
            </Link>
            <h1 style={{ fontSize: 26, fontWeight: 700, marginBottom: 6 }}>Sign in to UniLink</h1>
            <p style={{ fontSize: 14 }}>Access your campus network</p>
          </div>

          {serverError && (
            <div className="alert alert-error" style={{ marginBottom: 20 }}>
              <span>⚠️</span> {serverError}
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} noValidate style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
            <div className="form-group">
              <label className="form-label">Saveetha Email</label>
              <input
                {...register('email')}
                className={`form-input ${errors.email ? 'error' : ''}`}
                type="email"
                placeholder="yourname@saveetha.com"
                autoComplete="email"
                autoFocus
              />
              {errors.email && <span className="form-error">{errors.email.message}</span>}
            </div>

            <div className="form-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <label className="form-label">Password</label>
                <Link to="/forgot-password" style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                  Forgot password?
                </Link>
              </div>
              <input
                {...register('password')}
                className={`form-input ${errors.password ? 'error' : ''}`}
                type="password"
                placeholder="Enter your password"
                autoComplete="current-password"
              />
              {errors.password && <span className="form-error">{errors.password.message}</span>}
            </div>

            <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
              {loading ? <span className="spinner" /> : '🔐 Sign In'}
            </button>
          </form>

          <div className="divider" style={{ margin: '24px 0' }}>or</div>

          <p style={{ textAlign: 'center', fontSize: 14, color: 'var(--text-secondary)' }}>
            New to UniLink?{' '}
            <Link to="/register" style={{ color: 'var(--color-primary-light)', fontWeight: 600 }}>
              Create account →
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
