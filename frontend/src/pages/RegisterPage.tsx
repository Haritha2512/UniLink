import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/store/authStore'

const schema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters'),
  email: z
    .string()
    .email('Enter a valid email')
    .refine((v) => v.toLowerCase().endsWith('@saveetha.com'), {
      message: 'Only @saveetha.com email addresses are accepted',
    }),
  password: z
    .string()
    .min(8, 'Password must be at least 8 characters')
    .regex(/[A-Z]/, 'Must contain at least one uppercase letter')
    .regex(/[0-9]/, 'Must contain at least one number'),
  confirmPassword: z.string(),
}).refine((d) => d.password === d.confirmPassword, {
  message: 'Passwords do not match',
  path: ['confirmPassword'],
})

type FormData = z.infer<typeof schema>

export default function RegisterPage() {
  const navigate = useNavigate()
  const { setPendingEmail } = useAuthStore()
  const [serverError, setServerError] = useState('')
  const [loading, setLoading] = useState(false)

  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormData) => {
    setLoading(true)
    setServerError('')
    try {
      await authApi.register({ name: data.name, email: data.email, password: data.password })
      setPendingEmail(data.email)
      navigate('/verify-otp')
    } catch (err: any) {
      const detail = err.response?.data?.detail
      const message = err.response?.data?.message
      let errMsg = 'Registration failed. Try again.'
      if (typeof detail === 'string') errMsg = detail
      else if (Array.isArray(detail) && detail[0]?.msg) errMsg = detail[0].msg.replace('Value error, ', '')
      else if (message) errMsg = message
      setServerError(errMsg)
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
          <h2 style={{ fontSize: 36, fontWeight: 700, marginBottom: 16, lineHeight: 1.2 }}>
            Join 5000+ Saveetha<br />students on UniLink
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 16, marginBottom: 40 }}>
            Your all-in-one campus platform for academic growth,
            peer connections, and student life.
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {['🤝 Find study partners in your department', '📚 Join academic collaboration groups', '🎯 Discover campus events & hackathons', '🛒 Buy & sell within the Saveetha community'].map((item) => (
              <div key={item} className="flex items-center gap-4" style={{ gap: 12 }}>
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--gradient-brand)', flexShrink: 0 }} />
                <span style={{ color: 'var(--text-secondary)', fontSize: 14 }}>{item}</span>
              </div>
            ))}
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
            <h1 style={{ fontSize: 26, fontWeight: 700, marginBottom: 6 }}>Create your account</h1>
            <p style={{ fontSize: 14 }}>Use your official @saveetha.com email to register</p>
          </div>

          {serverError && (
            <div className="alert alert-error" style={{ marginBottom: 20 }}>
              <span>⚠️</span> {serverError}
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} noValidate style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
            <div className="form-group">
              <label className="form-label">Full Name</label>
              <input
                {...register('name')}
                className={`form-input ${errors.name ? 'error' : ''}`}
                placeholder="e.g. Priya Sharma"
                autoComplete="name"
              />
              {errors.name && <span className="form-error">{errors.name.message}</span>}
            </div>

            <div className="form-group">
              <label className="form-label">Saveetha Email</label>
              <input
                {...register('email')}
                className={`form-input ${errors.email ? 'error' : ''}`}
                type="email"
                placeholder="yourname@saveetha.com"
                autoComplete="email"
              />
              {errors.email && <span className="form-error">{errors.email.message}</span>}
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <input
                {...register('password')}
                className={`form-input ${errors.password ? 'error' : ''}`}
                type="password"
                placeholder="Min 8 chars, 1 uppercase, 1 number"
                autoComplete="new-password"
              />
              {errors.password && <span className="form-error">{errors.password.message}</span>}
            </div>

            <div className="form-group">
              <label className="form-label">Confirm Password</label>
              <input
                {...register('confirmPassword')}
                className={`form-input ${errors.confirmPassword ? 'error' : ''}`}
                type="password"
                placeholder="Re-enter your password"
                autoComplete="new-password"
              />
              {errors.confirmPassword && <span className="form-error">{errors.confirmPassword.message}</span>}
            </div>

            <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
              {loading ? <span className="spinner" /> : '🚀 Create Account'}
            </button>
          </form>

          <div className="divider" style={{ margin: '24px 0' }}>or</div>

          <p style={{ textAlign: 'center', fontSize: 14, color: 'var(--text-secondary)' }}>
            Already have an account?{' '}
            <Link to="/login" style={{ color: 'var(--color-primary-light)', fontWeight: 600 }}>
              Sign in →
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
