import { useState, useEffect, ChangeEvent } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import {
  groupsApi,
  GroupData,
  PostData,
  ResourceData,
  GroupMemberData
} from '@/api/groups'

const EMOJIS = ['👍', '❤️', '🚀', '💡', '🔥']

export default function GroupDetailPage() {
  const { id: groupId } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const [group, setGroup] = useState<GroupData | null>(null)
  const [activeTab, setActiveTab] = useState<'feed' | 'resources' | 'members'>('feed')
  const [loading, setLoading] = useState(true)

  // Feed State
  const [posts, setPosts] = useState<PostData[]>([])
  const [newPostText, setNewPostText] = useState('')
  const [posting, setPosting] = useState(false)

  // Resources State
  const [resources, setResources] = useState<ResourceData[]>([])
  const [showUploadModal, setShowUploadModal] = useState(false)
  const [resourceTitle, setResourceTitle] = useState('')
  const [resourceDesc, setResourceDesc] = useState('')
  const [uploadFile, setUploadFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)

  // Members State
  const [members, setMembers] = useState<GroupMemberData[]>([])

  useEffect(() => {
    if (groupId) fetchGroupDetail()
  }, [groupId])

  useEffect(() => {
    if (!groupId) return
    if (activeTab === 'feed') fetchPosts()
    if (activeTab === 'resources') fetchResources()
    if (activeTab === 'members') fetchMembers()
  }, [groupId, activeTab])

  const fetchGroupDetail = async () => {
    setLoading(true)
    try {
      const res = await groupsApi.getGroupDetail(groupId!)
      setGroup(res.data)
    } catch {
      navigate('/groups')
    } finally {
      setLoading(false)
    }
  }

  const fetchPosts = async () => {
    try {
      const res = await groupsApi.getGroupPosts(groupId!)
      setPosts(res.data)
    } catch (err) { console.error(err) }
  }

  const fetchResources = async () => {
    try {
      const res = await groupsApi.getGroupResources(groupId!)
      setResources(res.data)
    } catch (err) { console.error(err) }
  }

  const fetchMembers = async () => {
    try {
      const res = await groupsApi.getGroupMembers(groupId!)
      setMembers(res.data)
    } catch (err) { console.error(err) }
  }

  const handleCreatePost = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newPostText.trim()) return
    setPosting(true)
    try {
      await groupsApi.createPost(groupId!, { content: newPostText })
      setNewPostText('')
      fetchPosts()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to post.')
    } finally {
      setPosting(false)
    }
  }

  const handleReaction = async (postId: string, emoji: string) => {
    try {
      await groupsApi.reactToPost(groupId!, postId, emoji)
      fetchPosts()
    } catch (err: any) {
      console.error(err)
    }
  }

  const handleUploadResource = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!uploadFile || !resourceTitle.trim()) return
    setUploading(true)
    try {
      await groupsApi.uploadResource(groupId!, uploadFile, resourceTitle, resourceDesc)
      setShowUploadModal(false)
      setResourceTitle('')
      setResourceDesc('')
      setUploadFile(null)
      fetchResources()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to upload resource.')
    } finally {
      setUploading(false)
    }
  }

  const handleJoinLeave = async () => {
    if (!group) return
    try {
      if (group.is_member) {
        await groupsApi.leaveGroup(group.id)
      } else {
        await groupsApi.joinGroup(group.id)
      }
      fetchGroupDetail()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Action failed.')
    }
  }

  if (loading || !group) {
    return (
      <div style={{ minHeight: '60vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="spinner" style={{ width: '40px', height: '40px' }} />
      </div>
    )
  }

  return (
    <div className="container" style={{ padding: '40px 24px', maxWidth: '960px' }}>

      {/* Group Header Banner */}
      <div className="glass-card" style={{ padding: '32px', marginBottom: '32px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '20px' }}>
          <div>
            <div style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
              <span className="badge">📖 {group.subject}</span>
              <span className="badge" style={{ background: 'var(--bg-elevated)', color: 'var(--text-secondary)' }}>
                👥 {group.member_count} Members
              </span>
            </div>

            <h1 style={{ fontSize: '28px', fontWeight: 800, marginBottom: '8px' }}>{group.name}</h1>
            <p style={{ color: 'var(--text-secondary)', fontSize: '15px', lineHeight: 1.6, marginBottom: '16px' }}>
              {group.description}
            </p>

            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
              🏫 {group.department} • Admin: {group.admin_name}
            </span>
          </div>

          <button
            className={`btn ${group.is_member ? 'btn-outline' : 'btn-primary'}`}
            onClick={handleJoinLeave}
          >
            {group.is_member ? 'Leave Group' : '➕ Join Group'}
          </button>
        </div>
      </div>

      {/* Tabs Row */}
      <div style={{ display: 'flex', gap: '12px', borderBottom: '1px solid var(--border-default)', marginBottom: '32px' }}>
        {[
          { id: 'feed', label: '💬 Discussion Feed' },
          { id: 'resources', label: '📁 Notes & Resources' },
          { id: 'members', label: '👥 Members' },
        ].map(t => (
          <button
            key={t.id}
            onClick={() => setActiveTab(t.id as any)}
            style={{
              background: 'none', border: 'none', padding: '12px 20px',
              fontSize: '15px', fontWeight: 600, cursor: 'pointer',
              color: activeTab === t.id ? 'var(--color-primary-light)' : 'var(--text-muted)',
              borderBottom: activeTab === t.id ? '2px solid var(--color-primary)' : '2px solid transparent',
              transition: 'all 0.2s'
            }}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* TAB 1: FEED */}
      {activeTab === 'feed' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>

          {/* Post Composer */}
          {group.is_member ? (
            <form onSubmit={handleCreatePost} className="glass-card" style={{ padding: '24px' }}>
              <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '12px' }}>Start a discussion</h3>
              <textarea
                className="form-input"
                rows={3}
                placeholder="Ask a question, share an update, or propose a study session..."
                value={newPostText}
                onChange={e => setNewPostText(e.target.value)}
                style={{ marginBottom: '12px' }}
              />
              <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <button type="submit" className="btn btn-primary btn-sm" disabled={posting || !newPostText.trim()}>
                  {posting ? <span className="spinner" /> : '🚀 Post to Feed'}
                </button>
              </div>
            </form>
          ) : (
            <div className="alert alert-info">
              <span>💡</span> Join this study group to post questions and participate in discussions.
            </div>
          )}

          {/* Feed Posts List */}
          {posts.length > 0 ? (
            posts.map(post => (
              <div key={post.id} className="glass-card" style={{ padding: '24px' }}>
                {/* Author Info */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '14px' }}>
                  <div style={{
                    width: '40px', height: '40px', borderRadius: '50%', background: 'var(--gradient-brand)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '14px'
                  }}>
                    {post.author_name.slice(0, 2).toUpperCase()}
                  </div>

                  <div>
                    <span style={{ fontWeight: 700, fontSize: '15px' }}>{post.author_name}</span>
                    <span style={{ fontSize: '12px', color: 'var(--text-muted)', marginLeft: '10px' }}>
                      {new Date(post.created_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>

                {/* Content */}
                <p style={{ fontSize: '14px', color: 'var(--text-primary)', lineHeight: 1.6, marginBottom: '16px', whiteSpace: 'pre-line' }}>
                  {post.content}
                </p>

                {/* Reactions Bar */}
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
                  {EMOJIS.map(emoji => {
                    const count = post.reaction_counts[emoji] || 0
                    const isReacted = post.user_reacted_emoji === emoji
                    return (
                      <button
                        key={emoji}
                        onClick={() => handleReaction(post.id, emoji)}
                        style={{
                          background: isReacted ? 'var(--color-primary-glow)' : 'var(--bg-elevated)',
                          border: isReacted ? '1px solid var(--color-primary)' : '1px solid var(--border-default)',
                          color: isReacted ? 'var(--color-primary-light)' : 'var(--text-secondary)',
                          borderRadius: 'var(--radius-full)', padding: '4px 10px', fontSize: '12px',
                          cursor: 'pointer', display: 'inline-flex', alignItems: 'center', gap: '4px',
                          transition: 'all 0.2s'
                        }}
                      >
                        {emoji} {count > 0 && <span style={{ fontWeight: 700 }}>{count}</span>}
                      </button>
                    )
                  })}
                </div>
              </div>
            ))
          ) : (
            <div className="glass-card" style={{ padding: '36px', textAlign: 'center', color: 'var(--text-muted)' }}>
              No discussions yet. Be the first to start a topic!
            </div>
          )}
        </div>
      )}

      {/* TAB 2: RESOURCES */}
      {activeTab === 'resources' && (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 700 }}>Study Notes & Files ({resources.length})</h3>
            {group.is_member && (
              <button className="btn btn-primary btn-sm" onClick={() => setShowUploadModal(true)}>
                📤 Upload Notes / PDF
              </button>
            )}
          </div>

          {resources.length > 0 ? (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
              {resources.map(res => (
                <div key={res.id} className="glass-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                      <span className="badge" style={{ textTransform: 'uppercase' }}>
                        📄 {res.file_type}
                      </span>
                      <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                        {(res.file_size / (1024 * 1024)).toFixed(1)} MB
                      </span>
                    </div>

                    <h4 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '6px' }}>{res.title}</h4>
                    {res.description && <p style={{ fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '12px' }}>{res.description}</p>}
                    <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '16px' }}>Uploaded by {res.uploader_name}</p>
                  </div>

                  <a
                    href={`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${res.file_url}`}
                    target="_blank"
                    rel="noreferrer"
                    className="btn btn-outline btn-full btn-sm"
                    style={{ textDecoration: 'none', textAlign: 'center' }}
                  >
                    ⬇️ Download File
                  </a>
                </div>
              ))}
            </div>
          ) : (
            <div className="glass-card" style={{ padding: '48px', textAlign: 'center', color: 'var(--text-muted)' }}>
              No notes or resources uploaded to this group yet.
            </div>
          )}
        </div>
      )}

      {/* TAB 3: MEMBERS */}
      {activeTab === 'members' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {members.map(m => (
            <div key={m.user_id} className="glass-card" style={{ padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                <div style={{
                  width: '40px', height: '40px', borderRadius: '50%', background: 'var(--gradient-brand)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700
                }}>
                  {m.name.slice(0, 2).toUpperCase()}
                </div>

                <div>
                  <span style={{ fontWeight: 700, fontSize: '15px' }}>{m.name}</span>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)', marginLeft: '12px' }}>{m.email}</span>
                </div>
              </div>

              {m.role === 'admin' ? (
                <span className="badge" style={{ background: 'var(--color-primary-glow)', color: 'var(--color-primary-light)' }}>
                  👑 Group Admin
                </span>
              ) : (
                <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Member</span>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Upload Resource Modal */}
      {showUploadModal && (
        <div style={{
          position: 'fixed', inset: 0, zIndex: 100,
          background: 'rgba(8, 11, 20, 0.8)', backdropFilter: 'blur(8px)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '24px'
        }}>
          <div className="glass-card animate-fade-up" style={{ maxWidth: '480px', width: '100%', padding: '28px' }}>
            <h3 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '16px' }}>Upload Study Notes or PDF</h3>

            <form onSubmit={handleUploadResource} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div className="form-group">
                <label className="form-label">Resource Title</label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="e.g. Unit 3 Neural Networks Notes"
                  value={resourceTitle}
                  onChange={e => setResourceTitle(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">Description (Optional)</label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="Brief description of the material..."
                  value={resourceDesc}
                  onChange={e => setResourceDesc(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Select File (PDF, DOCX, ZIP up to 20MB)</label>
                <input
                  type="file"
                  className="form-input"
                  onChange={(e: ChangeEvent<HTMLInputElement>) => setUploadFile(e.target.files?.[0] || null)}
                  required
                />
              </div>

              <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end', marginTop: '8px' }}>
                <button type="button" className="btn btn-ghost" onClick={() => setShowUploadModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary" disabled={uploading}>
                  {uploading ? <span className="spinner" /> : '📤 Upload File'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  )
}
