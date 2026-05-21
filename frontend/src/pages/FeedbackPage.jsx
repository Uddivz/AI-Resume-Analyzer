import { useState } from 'react'

export default function FeedbackPage() {
  const [form, setForm] = useState({ name: '', email: '', score: 3, comments: '' })
  const [submitted, setSubmitted] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => setForm(f => ({ ...f, [e.target.name]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.name || !form.email) { setError('Please fill in your name and email'); return }
    setLoading(true); setError('')
    try {
      const res = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      if (!res.ok) throw new Error('Failed to submit')
      setSubmitted(true)
    } catch (err) {
      setError(err.message)
    } finally { setLoading(false) }
  }

  if (submitted) {
    return (
      <div className="page-container page-enter">
        <div style={{ textAlign: 'center', padding: '4rem 0' }}>
          <div style={{ fontSize: '4rem', marginBottom: '1.5rem' }}>🎉</div>
          <h2 className="gradient-text" style={{ fontSize: '2rem', marginBottom: '0.75rem' }}>Thank You!</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '1rem', marginBottom: '2rem' }}>
            Your feedback has been recorded successfully.
          </p>
          <button className="btn-primary" onClick={() => { setSubmitted(false); setForm({ name: '', email: '', score: 3, comments: '' }) }}>
            Submit Another
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="page-container page-enter">
      <div className="section-header" style={{ textAlign: 'center', padding: '1rem 0 2rem' }}>
        <h2 className="gradient-text" style={{ fontSize: '2.2rem' }}>💬 Share Your Feedback</h2>
        <p>Help us improve! Your feedback means a lot.</p>
      </div>

      <div className="glass-static" style={{ padding: '2rem', maxWidth: '560px', margin: '0 auto' }}>
        <form onSubmit={handleSubmit}>
          <div className="form-grid" style={{ marginBottom: '1.25rem' }}>
            <div className="form-group">
              <label htmlFor="feed-name">Your Name *</label>
              <input id="feed-name" type="text" name="name" value={form.name} onChange={handleChange} placeholder="Jane Doe" />
            </div>
            <div className="form-group">
              <label htmlFor="feed-email">Your Email *</label>
              <input id="feed-email" type="email" name="email" value={form.email} onChange={handleChange} placeholder="jane@example.com" />
            </div>
          </div>

          {/* Star rating */}
          <div style={{ marginBottom: '1.25rem' }}>
            <label>Rate Us</label>
            <div className="star-rating">
              {[1, 2, 3, 4, 5].map(n => (
                <button key={n} type="button" className={`star-btn ${n <= form.score ? 'active' : ''}`}
                  onClick={() => setForm(f => ({ ...f, score: n }))}>
                  ⭐
                </button>
              ))}
            </div>
          </div>

          <div className="form-group" style={{ marginBottom: '1.5rem' }}>
            <label htmlFor="feed-comments">Comments or Suggestions</label>
            <textarea id="feed-comments" name="comments" value={form.comments} onChange={handleChange}
              placeholder="Tell us what you think..." rows={4} />
          </div>

          {error && <p style={{ color: 'var(--accent-rose)', fontSize: '0.88rem', marginBottom: '1rem' }}>❌ {error}</p>}

          <button type="submit" className="btn-primary" disabled={loading} style={{ width: '100%', justifyContent: 'center' }}>
            {loading ? 'Submitting...' : '🚀 Submit Feedback'}
          </button>
        </form>
      </div>
    </div>
  )
}
