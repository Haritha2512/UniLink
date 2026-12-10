import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { partnersApi, PartnerCardData, PartnerSearchParams } from '@/api/partners'
import { profileApi } from '@/api/profile'
import { StudentCard } from '@/components/StudentCard'

export default function PartnerDiscoveryPage() {
  const [partners, setPartners] = useState<PartnerCardData[]>([])
  const [recommendations, setRecommendations] = useState<PartnerCardData[]>([])
  const [departments, setDepartments] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)

  // Filters
  const [searchQuery, setSearchQuery] = useState('')
  const [deptFilter, setDeptFilter] = useState('')
  const [yearFilter, setYearFilter] = useState<number | ''>('')
  const [subjectFilter, setSubjectFilter] = useState('')
  const [skillFilter, setSkillFilter] = useState('')

  useEffect(() => {
    profileApi.getDepartments().then(res => setDepartments(res.data)).catch(() => {})
    fetchRecommendations()
  }, [])

  useEffect(() => {
    fetchPartners()
  }, [page, deptFilter, yearFilter, subjectFilter, skillFilter])

  const fetchRecommendations = async () => {
    try {
      const res = await partnersApi.getTopRecommendations(4)
      setRecommendations(res.data.items)
    } catch { /* ignore */ }
  }

  const fetchPartners = async () => {
    setLoading(true)
    try {
      const params: PartnerSearchParams = {
        page,
        limit: 9,
        query: searchQuery || undefined,
        department: deptFilter || undefined,
        year_of_study: yearFilter !== '' ? Number(yearFilter) : undefined,
        subject: subjectFilter || undefined,
        skill: skillFilter || undefined,
      }
      const res = await partnersApi.searchPartners(params)
      setPartners(res.data.items)
      setTotal(res.data.total)
      setPages(res.data.pages)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setPage(1)
    fetchPartners()
  }

  const handleClearFilters = () => {
    setSearchQuery('')
    setDeptFilter('')
    setYearFilter('')
    setSubjectFilter('')
    setSkillFilter('')
    setPage(1)
  }

  return (
    <div className="container" style={{ padding: '40px 24px' }}>

      {/* Header & Title */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', marginBottom: '32px' }}>
        <div>
          <div className="badge" style={{ marginBottom: '8px' }}>🤝 Saveetha Peer Matching</div>
          <h1 style={{ fontSize: '32px', fontWeight: 800 }}>Find Study Partners</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Discover peers by department, courses, skills, and AI similarity score
          </p>
        </div>

        <Link to="/connections" className="btn btn-outline">
          👥 My Connections & Requests
        </Link>
      </div>

      {/* AI Recommendations Highlight Banner */}
      {recommendations.length > 0 && !searchQuery && !deptFilter && (
        <div style={{ marginBottom: '40px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
            <span style={{ fontSize: '20px' }}>⚡</span>
            <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Top Recommended Partners For You</h2>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px' }}>
            {recommendations.map(student => (
              <StudentCard key={student.id} student={student} onConnectionUpdated={fetchPartners} />
            ))}
          </div>
        </div>
      )}

      {/* Main Search & Discovery Layout */}
      <div style={{ display: 'grid', gridTemplateColumns: '260px 1fr', gap: '32px' }} className="responsive-grid">

        {/* Sidebar Filters */}
        <div className="glass-card" style={{ padding: '24px', height: 'fit-content' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h3 style={{ fontSize: '16px', fontWeight: 700 }}>Filters</h3>
            <button onClick={handleClearFilters} style={{ background: 'none', border: 'none', color: 'var(--color-primary-light)', fontSize: '12px', cursor: 'pointer' }}>
              Reset all
            </button>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {/* Department */}
            <div className="form-group">
              <label className="form-label">Department</label>
              <select
                className="form-input"
                style={{ fontSize: '13px', padding: '8px 12px' }}
                value={deptFilter}
                onChange={e => { setDeptFilter(e.target.value); setPage(1) }}
              >
                <option value="">All Departments</option>
                {departments.map(d => (
                  <option key={d} value={d}>{d}</option>
                ))}
              </select>
            </div>

            {/* Year of Study */}
            <div className="form-group">
              <label className="form-label">Year of Study</label>
              <select
                className="form-input"
                style={{ fontSize: '13px', padding: '8px 12px' }}
                value={yearFilter}
                onChange={e => { setYearFilter(e.target.value ? Number(e.target.value) : ''); setPage(1) }}
              >
                <option value="">All Years</option>
                <option value={1}>1st Year</option>
                <option value={2}>2nd Year</option>
                <option value={3}>3rd Year</option>
                <option value={4}>4th Year</option>
              </select>
            </div>

            {/* Subject */}
            <div className="form-group">
              <label className="form-label">Filter by Subject</label>
              <input
                type="text"
                className="form-input"
                style={{ fontSize: '13px', padding: '8px 12px' }}
                placeholder="e.g. DBMS, Python"
                value={subjectFilter}
                onChange={e => { setSubjectFilter(e.target.value); setPage(1) }}
              />
            </div>

            {/* Skill */}
            <div className="form-group">
              <label className="form-label">Filter by Skill</label>
              <input
                type="text"
                className="form-input"
                style={{ fontSize: '13px', padding: '8px 12px' }}
                placeholder="e.g. React, C++"
                value={skillFilter}
                onChange={e => { setSkillFilter(e.target.value); setPage(1) }}
              />
            </div>
          </div>
        </div>

        {/* Search Input & Cards Grid */}
        <div>
          {/* Search Bar */}
          <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '12px', marginBottom: '24px' }}>
            <input
              type="text"
              className="form-input"
              placeholder="Search by student name, bio, skills, or subjects..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{ flex: 1 }}
            />
            <button type="submit" className="btn btn-primary">
              🔍 Search
            </button>
          </form>

          {/* Results Summary */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <span style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>
              Showing {partners.length} of {total} students
            </span>
          </div>

          {/* Grid */}
          {loading ? (
            <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div className="spinner" style={{ width: '36px', height: '36px' }} />
            </div>
          ) : partners.length > 0 ? (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px', marginBottom: '32px' }}>
              {partners.map(student => (
                <StudentCard key={student.id} student={student} onConnectionUpdated={fetchPartners} />
              ))}
            </div>
          ) : (
            <div className="glass-card" style={{ padding: '48px', textAlign: 'center', color: 'var(--text-muted)' }}>
              <div style={{ fontSize: '48px', marginBottom: '12px' }}>🔍</div>
              <h3>No study partners found</h3>
              <p style={{ marginTop: '8px', fontSize: '14px' }}>Try resetting your search query or filters.</p>
              <button className="btn btn-outline btn-sm" style={{ marginTop: '16px' }} onClick={handleClearFilters}>
                Clear Filters
              </button>
            </div>
          )}

          {/* Pagination Controls */}
          {pages > 1 && (
            <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', alignItems: 'center' }}>
              <button
                className="btn btn-outline btn-sm"
                disabled={page <= 1}
                onClick={() => setPage(p => p - 1)}
              >
                ← Previous
              </button>

              <span style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>
                Page {page} of {pages}
              </span>

              <button
                className="btn btn-outline btn-sm"
                disabled={page >= pages}
                onClick={() => setPage(p => p + 1)}
              >
                Next →
              </button>
            </div>
          )}
        </div>

      </div>

    </div>
  )
}
