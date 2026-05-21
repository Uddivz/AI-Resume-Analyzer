import { useState, useRef, useCallback } from 'react'

/* ── Score Ring SVG ── */
function ScoreRing({ score }) {
  const r = 78, c = 2 * Math.PI * r
  const offset = c - (score / 100) * c
  return (
    <div className="score-ring-container">
      <div className="score-ring-wrapper">
        <svg width="180" height="180" viewBox="0 0 180 180">
          <circle cx="90" cy="90" r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="10" />
          <circle cx="90" cy="90" r={r} fill="none" stroke="url(#scoreGrad)" strokeWidth="10" strokeLinecap="round"
            className="progress-ring-circle" strokeDasharray={c} strokeDashoffset={offset} />
          <defs>
            <linearGradient id="scoreGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#00d4aa" />
              <stop offset="50%" stopColor="#7c3aed" />
              <stop offset="100%" stopColor="#1d4ed8" />
            </linearGradient>
          </defs>
        </svg>
        <div className="score-ring-label">
          <div className="score-value">{score}</div>
          <div className="score-text">Score</div>
        </div>
      </div>
    </div>
  )
}

/* ── Tip Card ── */
function TipCard({ tip }) {
  const isPositive = tip.type === 'positive'
  return (
    <div className={`tip-card animate-fade-slide-up ${isPositive ? 'tip-card-positive' : 'tip-card-negative'}`}>
      <span style={{ marginRight: '0.5rem' }}>{isPositive ? '✅' : '⚠️'}</span>
      <span>{tip.message}</span>
    </div>
  )
}

/* ── Level Badge ── */
function LevelBadge({ level }) {
  const cls = level === 'Experienced' ? 'badge-experienced' : level === 'Intermediate' ? 'badge-intermediate' : 'badge-fresher'
  const emoji = level === 'Experienced' ? '⭐' : level === 'Intermediate' ? '🚀' : '🌱'
  return <span className={`badge ${cls}`}>{emoji} {level}</span>
}

export default function UserPage() {
  const [form, setForm] = useState({ name: '', email: '', mobile: '' })
  const [file, setFile] = useState(null)
  const [dragging, setDragging] = useState(false)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const fileRef = useRef()

  const handleChange = (e) => setForm(f => ({ ...f, [e.target.name]: e.target.value }))

  const handleDrop = useCallback((e) => {
    e.preventDefault(); setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f && f.type === 'application/pdf') setFile(f)
  }, [])

  const handleFileInput = (e) => {
    const f = e.target.files[0]
    if (f) setFile(f)
  }

  const handleSubmit = async () => {
    if (!file) return
    setLoading(true); setError(''); setResult(null)
    try {
      const fd = new FormData()
      fd.append('file', file)
      fd.append('name', form.name)
      fd.append('email', form.email)
      fd.append('mobile', form.mobile)
      const res = await fetch('/api/analyze', { method: 'POST', body: fd })
      if (!res.ok) { const d = await res.json(); throw new Error(d.error || 'Analysis failed') }
      setResult(await res.json())
    } catch (err) {
      setError(err.message)
    } finally { setLoading(false) }
  }

  const handleReset = () => { setFile(null); setResult(null); setError('') }

  return (
    <div className="page-container page-enter">
      {/* Header */}
      <div className="section-header" style={{ textAlign: 'center', padding: '1rem 0 2rem' }}>
        <h2 className="gradient-text" style={{ fontSize: '2.4rem' }}>Resume Analyzer</h2>
        <p>Upload your resume and get AI-powered insights instantly</p>
      </div>

      {/* User details form */}
      <div className="glass-static" style={{ padding: '1.75rem', marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1.1rem', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          📋 Your Details
        </h3>
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="user-name">Full Name</label>
            <input id="user-name" type="text" name="name" value={form.name} onChange={handleChange} placeholder="John Doe" />
          </div>
          <div className="form-group">
            <label htmlFor="user-email">Email</label>
            <input id="user-email" type="email" name="email" value={form.email} onChange={handleChange} placeholder="john@example.com" />
          </div>
          <div className="form-group">
            <label htmlFor="user-mobile">Mobile</label>
            <input id="user-mobile" type="tel" name="mobile" value={form.mobile} onChange={handleChange} placeholder="+91 xxxxxxxxxx" />
          </div>
        </div>
      </div>

      {/* Upload zone */}
      {!result && !loading && (
        <div
          className={`upload-zone animate-fade-slide-up stagger-2 ${dragging ? 'dragging' : ''}`}
          onClick={() => fileRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
        >
          <input ref={fileRef} type="file" accept=".pdf" onChange={handleFileInput} style={{ display: 'none' }} />
          <span className="upload-icon">📄</span>
          <h3 style={{ marginBottom: '0.5rem', fontSize: '1.15rem' }}>
            {file ? 'Ready to analyze!' : 'Drop your resume here'}
          </h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            {file ? '' : 'or click to browse — PDF files only'}
          </p>
          {file && <div className="file-tag">📎 {file.name}</div>}
        </div>
      )}

      {/* Submit button */}
      {file && !result && !loading && (
        <div style={{ textAlign: 'center', marginTop: '1.5rem' }} className="animate-fade-slide-up stagger-3">
          <button className="btn-primary" onClick={handleSubmit}>✨ Analyze Resume</button>
          <button className="btn-ghost" onClick={handleReset} style={{ marginLeft: '0.75rem' }}>Reset</button>
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div className="loading-container glass-static">
          <div className="spinner"></div>
          <p className="loading-text">✨ Analyzing your resume with AI...</p>
        </div>
      )}

      {/* Error */}
      {error && <div className="error-toast">❌ {error}</div>}

      {/* Results */}
      {result && (
        <div className="animate-fade-slide-up" style={{ marginTop: '2rem' }}>
          <div className="section-divider" />
          <div className="section-header">
            <h2 className="gradient-text">📊 Analysis Results</h2>
          </div>

          {/* Basic info + Score */}
          <div className="results-grid">
            <div className="glass-static" style={{ padding: '1.75rem' }}>
              <h3 style={{ fontSize: '1rem', marginBottom: '1rem' }}>👤 Basic Information</h3>
              <div style={{ display: 'grid', gap: '0.6rem', fontSize: '0.92rem' }}>
                {result.name && <div><span style={{ color: 'var(--text-muted)' }}>Name:</span> {result.name}</div>}
                {result.email && <div><span style={{ color: 'var(--text-muted)' }}>Email:</span> {result.email}</div>}
                {result.mobile && <div><span style={{ color: 'var(--text-muted)' }}>Contact:</span> {result.mobile}</div>}
                {result.degree && <div><span style={{ color: 'var(--text-muted)' }}>Degree:</span> {result.degree.join(', ')}</div>}
                {result.no_of_pages && <div><span style={{ color: 'var(--text-muted)' }}>Pages:</span> {result.no_of_pages}</div>}
              </div>
              <div style={{ marginTop: '1rem' }}>
                <LevelBadge level={result.level} />
              </div>
            </div>
            <div className="glass-static">
              <ScoreRing score={result.score} />
            </div>
          </div>

          {/* Predicted field */}
          {result.predicted_field && result.predicted_field !== 'NA' && (
            <div className="glass-static animate-fade-slide-up stagger-1" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>🎯 Predicted Career Field</h3>
              <div style={{ fontSize: '1.3rem', fontWeight: 700, fontFamily: 'var(--font-heading)' }} className="gradient-text">
                {result.predicted_field}
              </div>
            </div>
          )}

          {/* Current skills */}
          {result.skills?.length > 0 && (
            <div className="glass-static animate-fade-slide-up stagger-2" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', marginBottom: '1rem' }}>🛠️ Your Skills</h3>
              <div className="skills-container">
                {result.skills.map((s, i) => <span key={i} className="skill-tag">{s}</span>)}
              </div>
            </div>
          )}

          {/* Recommended skills */}
          {result.recommended_skills?.length > 0 && (
            <div className="glass-static animate-fade-slide-up stagger-3" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>💡 Recommended Skills</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1rem' }}>
                Adding these skills will boost 🚀 your chances of landing a job
              </p>
              <div className="skills-container">
                {result.recommended_skills.map((s, i) => <span key={i} className="skill-tag skill-tag-recommended">{s}</span>)}
              </div>
            </div>
          )}

          {/* Courses */}
          {result.courses?.length > 0 && (
            <div className="animate-fade-slide-up stagger-4" style={{ marginBottom: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', marginBottom: '1rem' }}>🎓 Recommended Courses</h3>
              <div style={{ display: 'grid', gap: '0.6rem' }}>
                {result.courses.map((c, i) => (
                  <a key={i} href={c.url} target="_blank" rel="noreferrer" className="course-card">
                    <span className="course-num">{i + 1}</span>
                    <span className="course-name">{c.name}</span>
                  </a>
                ))}
              </div>
            </div>
          )}

          {/* Tips */}
          <div className="section-divider" />
          <h3 style={{ fontSize: '1rem', marginBottom: '1rem' }}>💡 Resume Tips</h3>
          {result.tips?.map((t, i) => <TipCard key={i} tip={t} />)}

          {/* Reset */}
          <div style={{ textAlign: 'center', marginTop: '2rem' }}>
            <button className="btn-primary" onClick={handleReset}>🔄 Analyze Another Resume</button>
          </div>
        </div>
      )}
    </div>
  )
}
