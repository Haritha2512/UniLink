import { useState, KeyboardEvent } from 'react'

interface TagInputProps {
  label: string
  tags: string[]
  onChange: (tags: string[]) => void
  placeholder?: string
  suggestions?: string[]
}

export function TagInput({ label, tags, onChange, placeholder = 'Type & press Enter', suggestions = [] }: TagInputProps) {
  const [input, setInput] = useState('')

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault()
      addTag(input)
    }
  }

  const addTag = (val: string) => {
    const trimmed = val.trim()
    if (trimmed && !tags.includes(trimmed)) {
      onChange([...tags, trimmed])
      setInput('')
    }
  }

  const removeTag = (indexToRemove: number) => {
    onChange(tags.filter((_, i) => i !== indexToRemove))
  }

  return (
    <div className="form-group">
      <label className="form-label">{label}</label>

      {/* Selected Tags Chips */}
      <div style={{
        display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: tags.length ? '8px' : '0'
      }}>
        {tags.map((tag, idx) => (
          <span key={idx} className="badge" style={{
            display: 'inline-flex', alignItems: 'center', gap: '6px',
            padding: '6px 12px', fontSize: '13px', background: 'var(--bg-elevated)',
            border: '1px solid var(--border-primary)', color: 'var(--text-primary)'
          }}>
            {tag}
            <button
              type="button"
              onClick={() => removeTag(idx)}
              style={{
                background: 'none', border: 'none', color: 'var(--text-muted)',
                cursor: 'pointer', fontSize: '14px', lineHeight: 1, padding: 0
              }}
            >
              ×
            </button>
          </span>
        ))}
      </div>

      {/* Input */}
      <input
        type="text"
        className="form-input"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={placeholder}
      />

      {/* Suggestions Pills */}
      {suggestions.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '8px' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-muted)', width: '100%' }}>Popular suggestions:</span>
          {suggestions.filter(s => !tags.includes(s)).slice(0, 6).map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => addTag(s)}
              style={{
                background: 'var(--bg-surface)', border: '1px solid var(--border-default)',
                color: 'var(--text-secondary)', borderRadius: 'var(--radius-full)',
                padding: '3px 10px', fontSize: '12px', cursor: 'pointer', transition: 'all 0.2s'
              }}
              onMouseEnter={(e) => (e.currentTarget.style.borderColor = 'var(--color-primary)')}
              onMouseLeave={(e) => (e.currentTarget.style.borderColor = 'var(--border-default)')}
            >
              + {s}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
