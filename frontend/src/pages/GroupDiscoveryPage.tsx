import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { groupsApi, GroupData } from '@/api/groups'
import { profileApi } from '@/api/profile'
import { CreateGroupModal } from '@/components/CreateGroupModal'

export default function GroupDiscoveryPage() {
  const navigate = useNavigate()
  const [tab, setTab] = useState<'discover' | 'my'>('discover')
  const [groups, setGroups] = useState<GroupData[]>([])
  const [myGroups, setMyGroups] = useState<GroupData[]>([])
  const [departments, setDepartments] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [isModalOpen, setIsModalOpen] = useState(false)

  // Filters
  const [searchQuery, setSearchQuery] = useState('')
  const [deptFilter, setDeptFilter] = useState('')

  useEffect(() => {
    profileApi.getDepartments().then(res => setDepartments(res.data)).catch(() => {})
  }, [])

  useEffect(() => {
    fetchData()
  }, [tab, deptFilter])

  const fetchData = async () => {
    setLoading(true)
    try {
      if (tab === 'my') {
        const res = await groupsApi.getMyGroups()
        setMyGroups(res.data)
      } else {
        const res = await groupsApi.discoverGroups({
          query: searchQuery || undefined,
          department: deptFilter || undefined,
        })
        setGroups(res.data.items)
      }
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    fetchData()
  }

  const handleJoin = async (groupId: string) => {
    try {
      await groupsApi.joinGroup(groupId)
      navigate(`/groups/${groupId}`)
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to join group.')
    }
  }

  const listToDisplay = tab === 'my' ? myGroups : groups

  return (
    <div className="container" style={{ padding: '40px 24px' }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', marginBottom: '32px' }}>
        <div>
          <div className="badge" style={{ marginBottom: '8px' }}>📚 Academic Collaboration Hub</div>
          <h1 style={{ fontSize: '32px', fontWeight: 800 }}>Study Groups & Project Teams</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
            Join course study squads, share lecture notes, and collaborate on projects
          </p>
        </div>

        <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>
          ➕ Create Study Group
        </button>
      </div>

      {/* Tabs & Search Row */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', marginBottom: '28px' }}>
        <div style={{ display: 'flex', gap: '12px' }}>
          <button
            onClick={() => setTab('discover')}
            className={`btn ${tab === 'discover' ? 'btn-primary' : 'btn-outline'}`}
          >
            🔍 Discover Groups
          </button>
          <button
            onClick={() => setTab('my')}
            className={`btn ${tab === 'my' ? 'btn-primary' : 'btn-outline'}`}
          >
            📚 My Groups ({myGroups.length})
          </button>
        </div>

        {tab === 'discover' && (
          <form onSubmit={handleSearch} style={{ display: 'flex', gap: '12px', flex: 1, maxWidth: '500px' }}>
            <input
              type="text"
              className="form-input"
              placeholder="Search group name, course, or subject..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{ fontSize: '13px' }}
            />
            <select
              className="form-input"
              style={{ width: '180px', fontSize: '13px' }}
              value={deptFilter}
              onChange={e => setDeptFilter(e.target.value)}
            >
              <option value="">All Departments</option>
              {departments.map(d => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </form>
        )}
      </div>

      {/* Group Cards Grid */}
      {loading ? (
        <div style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" style={{ width: '36px', height: '36px' }} />
        </div>
      ) : listToDisplay.length > 0 ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '24px' }}>
          {listToDisplay.map(group => (
            <div
              key={group.id}
              className="glass-card"
              style={{
                padding: '24px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
                transition: 'transform 0.2s, box-shadow 0.2s'
              }}
              onMouseEnter={e => e.currentTarget.style.transform = 'translateY(-4px)'}
              onMouseLeave={e => e.currentTarget.style.transform = 'translateY(0)'}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
                  <span style={{
                    padding: '3px 10px', borderRadius: 'var(--radius-full)', fontSize: '12px', fontWeight: 600,
                    background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)', border: '1px solid var(--border-primary)'
                  }}>
                    📖 {group.subject}
                  </span>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                    👥 {group.member_count} {group.member_count === 1 ? 'member' : 'members'}
                  </span>
                </div>

                <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px' }}>{group.name}</h3>

                <p style={{
                  fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '16px', lineHeight: 1.5,
                  display: '-webkit-box', WebkitLineClamp: 3, WebkitBoxOrient: 'vertical', overflow: 'hidden'
                }}>
                  {group.description}
                </p>

                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '20px' }}>
                  🏫 {group.department.split('(')[0]} • Admin: {group.admin_name}
                </div>
              </div>

              <div>
                {group.is_member ? (
                  <Link to={`/groups/${group.id}`} className="btn btn-primary btn-full btn-sm" style={{ textDecoration: 'none' }}>
                    💬 Open Group Hub →
                  </Link>
                ) : (
                  <button className="btn btn-outline btn-full btn-sm" onClick={() => handleJoin(group.id)}>
                    ➕ Join Study Group
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="glass-card" style={{ padding: '48px', textAlign: 'center' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>📚</div>
          <h3>No study groups found</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '8px', marginBottom: '20px' }}>
            Be the first student to create a study group for your department!
          </p>
          <button className="btn btn-primary" onClick={() => setIsModalOpen(true)}>Create Group</button>
        </div>
      )}

      {/* Create Modal */}
      <CreateGroupModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onCreated={(id) => navigate(`/groups/${id}`)}
      />

    </div>
  )
}
