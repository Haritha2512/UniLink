import { useState, useRef, KeyboardEvent, ClipboardEvent, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/store/authStore'

const OTP_LENGTH = 6

export default function VerifyOTPPage() {
  const navigate = useNavigate()
  const { pendingEmail, setAuth, setPendingEmail } = useAuthStore()
  const [otp, setOtp] = useState<string[]>(Array(OTP_LENGTH).fill(''))
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [resending, setResending] = useState(false)
  const [resendCooldown, setResendCooldown] = useState(0)
  const inputRefs = useRef<(HTMLInputElement | null)[]>([])

  useEffect(() => {
    if (!pendingEmail) navigate('/register')
    inputRefs.current[0]?.focus()
  }, [pendingEmail, navigate])

  // Cooldown timer
  useEffect(() => {
    if (resendCooldown <= 0) return
    const t = setTimeout(() => setResendCooldown((c) => c - 1), 1000)
    return () => clearTimeout(t)
  }, [resendCooldown])

  const handleChange = (index: number, value: string) => {
    if (!/^\d*$/.test(value)) return
    const newOtp = [...otp]
    newOtp[index] = value.slice(-1)
    setOtp(newOtp)
    if (value && index < OTP_LENGTH - 1) inputRefs.current[index + 1]?.focus()
  }

  const handleKeyDown = (index: number, e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Backspace' && !otp[index] && index > 0) {
      inputRefs.current[index - 1]?.focus()
    }
    if (e.key === 'ArrowLeft' && index > 0) inputRefs.current[index - 1]?.focus()
    if (e.key === 'ArrowRight' && index < OTP_LENGTH - 1) inputRefs.current[index + 1]?.focus()
  }

  const handlePaste = (e: ClipboardEvent<HTMLInputElement>) => {
    e.preventDefault()
    const pasted = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, OTP_LENGTH)
    if (pasted) {
      const newOtp = [...Array(OTP_LENGTH).fill('')]
      pasted.split('').forEach((char, i) => { newOtp[i] = char })
      setOtp(newOtp)
      const nextEmpty = pasted.length < OTP_LENGTH ? pasted.length : OTP_LENGTH - 1
      inputRefs.current[nextEmpty]?.focus()
    }
  }

  const handleSubmit = async () => {
    const code = otp.join('')
    if (code.length < OTP_LENGTH) { setError('Please enter all 6 digits.'); return }
    setLoading(true)
    setError('')
    try {
      const res = await authApi.verifyOTP({ email: pendingEmail!, otp: code })
      setAuth(res.data.user, res.data.tokens.access_token, res.data.tokens.refresh_token)
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Invalid or expired OTP. Try again.')
      setOtp(Array(OTP_LENGTH).fill(''))
      inputRefs.current[0]?.focus()
    } finally {
      setLoading(false)
    }
  }

  const handleResend = async () => {
    if (resendCooldown > 0 || !pendingEmail) return
    setResending(true)
    setError('')
    try {
      await authApi.register({ name: 'Saveetha Student', email: pendingEmail, password: 'ResendPass123' })
    } catch { /* expected — re-triggers OTP send */ }
    setResending(false)
    setResendCooldown(60)
    setOtp(Array(OTP_LENGTH).fill(''))
    inputRefs.current[0]?.focus()
  }

  return (
    <div style={{
      minHeight: '100vh', display: 'flex',
      alignItems: 'center', justifyContent: 'center',
      padding: '24px', background: 'var(--bg-base)',
      position: 'relative', overflow: 'hidden',
    }}>
      <div style={{
        position: 'absolute', width: 500, height: 500,
        background: 'radial-gradient(circle, rgba(99,102,241,0.1) 0%, transparent 70%)',
        top: '50%', left: '50%', transform: 'translate(-50%,-50%)',
        pointerEvents: 'none',
      }} />

      <div className="auth-card animate-fade-up" style={{ maxWidth: 480, textAlign: 'center' }}>
        {/* Icon */}
        <div style={{
          width: 72, height: 72, borderRadius: '50%',
          background: 'var(--gradient-brand)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 32, margin: '0 auto 24px',
          boxShadow: '0 0 30px rgba(99,102,241,0.4)',
        }}>
          📧
        </div>

        <h1 style={{ fontSize: 26, fontWeight: 700, marginBottom: 8 }}>Check your email</h1>
        <p style={{ fontSize: 14, marginBottom: 8 }}>
          We sent a 6-digit verification code to:
        </p>
        <p style={{ color: 'var(--color-primary-light)', fontWeight: 600, fontSize: 15, marginBottom: 32 }}>
          {pendingEmail}
        </p>

        {error && (
          <div className="alert alert-error" style={{ marginBottom: 24, textAlign: 'left' }}>
            <span>⚠️</span> {error}
          </div>
        )}

        {/* OTP Inputs */}
        <div className="otp-inputs" style={{ marginBottom: 32 }}>
          {otp.map((digit, i) => (
            <input
              key={i}
              ref={(el) => { inputRefs.current[i] = el }}
              className={`otp-input ${digit ? 'filled' : ''}`}
              type="text"
              inputMode="numeric"
              maxLength={1}
              value={digit}
              onChange={(e) => handleChange(i, e.target.value)}
              onKeyDown={(e) => handleKeyDown(i, e)}
              onPaste={handlePaste}
            />
          ))}
        </div>

        <button
          className="btn btn-primary btn-full"
          onClick={handleSubmit}
          disabled={loading || otp.join('').length < OTP_LENGTH}
          style={{ marginBottom: 20 }}
        >
          {loading ? <span className="spinner" /> : '✅ Verify Email'}
        </button>

        <p style={{ fontSize: 14, color: 'var(--text-secondary)' }}>
          Didn't receive the code?{' '}
          <button
            onClick={handleResend}
            disabled={resendCooldown > 0 || resending}
            style={{
              background: 'none', border: 'none', cursor: resendCooldown > 0 ? 'not-allowed' : 'pointer',
              color: resendCooldown > 0 ? 'var(--text-muted)' : 'var(--color-primary-light)',
              fontWeight: 600, fontSize: 14, padding: 0,
            }}
          >
            {resending ? 'Sending…' : resendCooldown > 0 ? `Resend in ${resendCooldown}s` : 'Resend OTP'}
          </button>
        </p>

        <div className="divider" style={{ margin: '24px 0' }} />
        <Link to="/register" style={{ fontSize: 13, color: 'var(--text-muted)' }}
          onClick={() => setPendingEmail(null)}>
          ← Use a different email
        </Link>
      </div>
    </div>
  )
}
