import { useState, useEffect } from 'react'
import { adminApi, AnalyticsData, AdminUserData, ModerationReportData, AuditLogData } from '@/api/admin'

export default function AdminDashboardPage() {
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null)
  const [users, setUsers] = useState<AdminUserData[]>([])
  const [reports, setReports] = useState<ModerationReportData[]>([])
  const [logs, setLogs] = useState<AuditLogData[]>([])
  const [activeTab, setActiveTab] = useState<'users' | 'moderation' | 'audit'>('users')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchAdminData()
  }, [])

  const fetchAdminData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [analyticsRes, usersRes, reportsRes, logsRes] = await Promise.all([
        adminApi.getAnalytics(),
        adminApi.listUsers(),
        adminApi.listReports(),
        adminApi.listAuditLogs(),
      ])
      setAnalytics(analyticsRes.data)
      setUsers(usersRes.data)
      setReports(reportsRes.data)
      setLogs(logsRes.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load admin dashboard. Ensure you have admin privileges.')
    } finally {
      setLoading(false)
    }
  }

  const handleBanToggle = async (user: AdminUserData) => {
    try {
      if (user.is_active) {
        await adminApi.banUser(user.id, 'Violation of community guidelines')
      } else {
        await adminApi.unbanUser(user.id)
      }
      fetchAdminData()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Action failed.')
    }
  }

  const handleResolveReport = async (reportId: string, action: 'action_taken' | 'dismissed') => {
    try {
      await adminApi.resolveReport(reportId, action)
      fetchAdminData()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Action failed.')
    }
  }

  const handleDeleteContent = async (contentType: string, contentId: string, reportId: string) => {
    if (!confirm('Are you sure you want to permanently delete this content?')) return
    try {
      await adminApi.removeContent(contentType, contentId)
      await adminApi.resolveReport(reportId, 'action_taken')
      fetchAdminData()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Deletion failed.')
    }
  }

  if (error) {
    return (
      <div className="container" style={{ padding: '64px 24px', textAlign: 'center' }}>
        <div className="glass-card" style={{ padding: '48px', maxWidth: '500px', margin: '0 auto' }}>
          <div style={{ fontSize: '48px', marginBottom: '16px' }}>🛡️</div>
          <h2 style={{ fontSize: '22px', fontWeight: 800, marginBottom: '8px' }}>Access Restricted</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '14px', marginBottom: '24px' }}>{error}</p>
          <a href="/dashboard" className="btn btn-primary">Return to Dashboard</a>
        </div>
      </div>
    )
  }

  return (
    <div className="container" style={{ padding: '32px 24px' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '28px' }}>
        <div>
          <h1 style={{ fontSize: '30px', fontWeight: 900 }}>Admin & Moderation Control Center</h1>
          <p style={{ color: 'var(--text-muted)', marginTop: '4px' }}>Saveetha University — Platform Management & Content Moderation</p>
        </div>
        <span className="badge" style={{ background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)', padding: '6px 14px', fontSize: '13px' }}>
          🛡️ Admin Mode
        </span>
      </div>

      {/* Analytics Summary Grid */}
      {analytics && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '16px', marginBottom: '32px' }}>
          <div className="glass-card" style={{ padding: '20px' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 700 }}>TOTAL STUDENTS</div>
            <div style={{ fontSize: '28px', fontWeight: 900, color: 'var(--color-primary-light)', marginTop: '4px' }}>{analytics.total_users}</div>
          </div>
          <div className="glass-card" style={{ padding: '20px' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 700 }}>STUDY GROUPS</div>
            <div style={{ fontSize: '28px', fontWeight: 900, color: '#10B981', marginTop: '4px' }}>{analytics.total_study_groups}</div>
          </div>
          <div className="glass-card" style={{ padding: '20px' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 700 }}>CAMPUS EVENTS</div>
            <div style={{ fontSize: '28px', fontWeight: 900, color: '#F59E0B', marginTop: '4px' }}>{analytics.total_events}</div>
          </div>
          <div className="glass-card" style={{ padding: '20px' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 700 }}>MARKETPLACE LISTINGS</div>
            <div style={{ fontSize: '28px', fontWeight: 900, color: '#EF4444', marginTop: '4px' }}>{analytics.active_listings}</div>
          </div>
          <div className="glass-card" style={{ padding: '20px' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 700 }}>PENDING FLAGS</div>
            <div style={{ fontSize: '28px', fontWeight: 900, color: analytics.pending_reports > 0 ? '#EF4444' : '#10B981', marginTop: '4px' }}>{analytics.pending_reports}</div>
          </div>
        </div>
      )}

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '12px', marginBottom: '24px', borderBottom: '1px solid var(--border-default)', paddingBottom: '12px' }}>
        <button
          className={`btn ${activeTab === 'users' ? 'btn-primary' : 'btn-ghost'}`}
          onClick={() => setActiveTab('users')}
        >
          👥 User Management ({users.length})
        </button>
        <button
          className={`btn ${activeTab === 'moderation' ? 'btn-primary' : 'btn-ghost'}`}
          onClick={() => setActiveTab('moderation')}
        >
          🚨 Moderation Queue ({reports.filter(r => r.status === 'pending').length})
        </button>
        <button
          className={`btn ${activeTab === 'audit' ? 'btn-primary' : 'btn-ghost'}`}
          onClick={() => setActiveTab('audit')}
        >
          📜 Audit Logs ({logs.length})
        </button>
      </div>

      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : activeTab === 'users' ? (
        /* Users Table */
        <div className="glass-card" style={{ padding: '24px', overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '14px' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-default)', color: 'var(--text-muted)' }}>
                <th style={{ padding: '12px' }}>Name & Email</th>
                <th style={{ padding: '12px' }}>Department</th>
                <th style={{ padding: '12px' }}>Role</th>
                <th style={{ padding: '12px' }}>Status</th>
                <th style={{ padding: '12px', textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map(u => (
                <tr key={u.id} style={{ borderBottom: '1px solid var(--border-default)' }}>
                  <td style={{ padding: '14px 12px' }}>
                    <div style={{ fontWeight: 700 }}>{u.name}</div>
                    <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{u.email}</div>
                  </td>
                  <td style={{ padding: '12px' }}>{u.department || 'N/A'}</td>
                  <td style={{ padding: '12px' }}>
                    <span className="badge" style={{ textTransform: 'uppercase', fontSize: '10px' }}>{u.role}</span>
                  </td>
                  <td style={{ padding: '12px' }}>
                    <span style={{ color: u.is_active ? '#10B981' : '#EF4444', fontWeight: 700 }}>
                      {u.is_active ? '● Active' : '● Banned'}
                    </span>
                  </td>
                  <td style={{ padding: '12px', textAlign: 'right' }}>
                    {u.role !== 'admin' && (
                      <button
                        className={`btn btn-sm ${u.is_active ? 'btn-outline' : 'btn-primary'}`}
                        onClick={() => handleBanToggle(u)}
                        style={{ borderColor: u.is_active ? '#EF4444' : undefined, color: u.is_active ? '#EF4444' : undefined }}
                      >
                        {u.is_active ? 'Ban User' : 'Unban User'}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : activeTab === 'moderation' ? (
        /* Moderation Queue */
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {reports.length > 0 ? (
            reports.map(rep => (
              <div key={rep.id} className="glass-card" style={{ padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginBottom: '6px' }}>
                    <span className="badge" style={{ background: '#EF4444', color: '#fff', fontSize: '11px' }}>
                      {rep.content_type.toUpperCase()}
                    </span>
                    <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                      Reported by {rep.reporter_name} on {new Date(rep.created_at).toLocaleDateString()}
                    </span>
                    <span className="badge" style={{ textTransform: 'uppercase', fontSize: '10px' }}>
                      {rep.status}
                    </span>
                  </div>
                  <p style={{ fontSize: '14px', fontWeight: 600, margin: 0 }}>Reason: {rep.reason}</p>
                  <p style={{ fontSize: '12px', color: 'var(--text-muted)', margin: '4px 0 0 0' }}>Content ID: {rep.content_id}</p>
                </div>

                {rep.status === 'pending' && (
                  <div style={{ display: 'flex', gap: '10px' }}>
                    <button
                      className="btn btn-primary btn-sm"
                      onClick={() => handleDeleteContent(rep.content_type, rep.content_id, rep.id)}
                      style={{ background: '#EF4444' }}
                    >
                      Delete Content
                    </button>
                    <button
                      className="btn btn-ghost btn-sm"
                      onClick={() => handleResolveReport(rep.id, 'dismissed')}
                    >
                      Dismiss
                    </button>
                  </div>
                )}
              </div>
            ))
          ) : (
            <div className="glass-card" style={{ padding: '48px', textAlign: 'center', color: 'var(--text-muted)' }}>
              No moderation reports pending review 🎉
            </div>
          )}
        </div>
      ) : (
        /* Audit Logs */
        <div className="glass-card" style={{ padding: '24px', overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '13px' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-default)', color: 'var(--text-muted)' }}>
                <th style={{ padding: '12px' }}>Timestamp</th>
                <th style={{ padding: '12px' }}>Admin</th>
                <th style={{ padding: '12px' }}>Action</th>
                <th style={{ padding: '12px' }}>Target</th>
                <th style={{ padding: '12px' }}>Details</th>
              </tr>
            </thead>
            <tbody>
              {logs.map(log => (
                <tr key={log.id} style={{ borderBottom: '1px solid var(--border-default)' }}>
                  <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{new Date(log.created_at).toLocaleString()}</td>
                  <td style={{ padding: '12px', fontWeight: 700 }}>{log.admin_name}</td>
                  <td style={{ padding: '12px' }}>
                    <span className="badge" style={{ background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)' }}>
                      {log.action}
                    </span>
                  </td>
                  <td style={{ padding: '12px' }}>{log.target_type}: {log.target_id.slice(0, 8)}...</td>
                  <td style={{ padding: '12px', color: 'var(--text-secondary)' }}>{log.details || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

    </div>
  )
}
