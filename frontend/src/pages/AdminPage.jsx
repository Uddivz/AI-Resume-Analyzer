import { useState } from 'react'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'

const COLORS = ['#00d4aa', '#7c3aed', '#1d4ed8', '#f59e0b', '#f43f5e', '#6ee7b7', '#c4b5fd']

function LoginForm({ onLogin }) {
  const [creds, setCreds] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault(); setLoading(true); setError('')
    try {
      const res = await fetch('/api/admin/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(creds),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error || 'Login failed')
      onLogin(data.token)
    } catch (err) { setError(err.message) }
    finally { setLoading(false) }
  }

  return (
    <div className="admin-login-container glass-static page-enter">
      <div style={{ textAlign: 'center', fontSize: '2.5rem', marginBottom: '0.5rem' }}>🔐</div>
      <h2 className="gradient-text">Admin Login</h2>
      <p>Enter your credentials to access the dashboard</p>
      <form onSubmit={handleSubmit}>
        <div className="form-group" style={{ marginBottom: '1rem' }}>
          <label htmlFor="admin-user">Username</label>
          <input id="admin-user" type="text" value={creds.username} onChange={e => setCreds(c => ({ ...c, username: e.target.value }))} placeholder="admin" />
        </div>
        <div className="form-group" style={{ marginBottom: '1.5rem' }}>
          <label htmlFor="admin-pass">Password</label>
          <input id="admin-pass" type="password" value={creds.password} onChange={e => setCreds(c => ({ ...c, password: e.target.value }))} placeholder="••••••••" />
        </div>
        {error && <p style={{ color: 'var(--accent-rose)', fontSize: '0.88rem', marginBottom: '1rem' }}>❌ {error}</p>}
        <button type="submit" className="btn-primary" disabled={loading} style={{ width: '100%', justifyContent: 'center' }}>
          {loading ? 'Logging in...' : '🚀 Login'}
        </button>
      </form>
    </div>
  )
}

function Dashboard({ token }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [tab, setTab] = useState('analytics')

  useState(() => {
    (async () => {
      try {
        const res = await fetch('/api/admin/data')
        if (!res.ok) throw new Error('Failed to load data')
        setData(await res.json())
      } catch (err) { setError(err.message) }
      finally { setLoading(false) }
    })()
  }, [])

  if (loading) return (
    <div className="page-container page-enter">
      <div className="loading-container glass-static"><div className="spinner"></div><p className="loading-text">Loading dashboard...</p></div>
    </div>
  )

  if (error) return (
    <div className="page-container page-enter">
      <div className="glass-static" style={{ padding: '2rem', textAlign: 'center' }}>
        <p style={{ color: 'var(--accent-rose)' }}>❌ {error}</p>
      </div>
    </div>
  )

  const { analytics, users, feedback, total_users } = data

  const fieldData = Object.entries(analytics.fields || {}).map(([k, v]) => ({ name: k, value: v }))
  const levelData = Object.entries(analytics.levels || {}).map(([k, v]) => ({ name: k, value: v }))
  const scoreData = Object.entries(analytics.scores || {}).map(([k, v]) => ({ name: k, value: v })).sort((a, b) => Number(a.name) - Number(b.name))

  return (
    <div className="page-container page-container-wide page-enter">
      <div className="section-header" style={{ textAlign: 'center', padding: '1rem 0 1.5rem' }}>
        <h2 className="gradient-text" style={{ fontSize: '2rem' }}>📊 Admin Dashboard</h2>
        <p>{total_users} total resume{total_users !== 1 ? 's' : ''} analyzed</p>
      </div>

      {/* Tab navigation */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '0.5rem', marginBottom: '2rem' }}>
        {['analytics', 'users', 'feedback'].map(t => (
          <button key={t} className={`btn-ghost ${tab === t ? 'active' : ''}`}
            style={tab === t ? { borderColor: 'var(--accent-teal)', color: 'var(--accent-teal)', background: 'rgba(0,212,170,0.08)' } : {}}
            onClick={() => setTab(t)}>
            {t === 'analytics' ? '📈' : t === 'users' ? '👥' : '💬'} {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {/* Analytics tab */}
      {tab === 'analytics' && (
        <>
          <div className="results-grid-3">
            <div className="glass-static stat-card animate-fade-slide-up stagger-1">
              <div className="stat-value gradient-text">{total_users}</div>
              <div className="stat-label">Total Users</div>
            </div>
            <div className="glass-static stat-card animate-fade-slide-up stagger-2">
              <div className="stat-value" style={{ color: 'var(--accent-teal)' }}>{Object.keys(analytics.fields || {}).length}</div>
              <div className="stat-label">Career Fields</div>
            </div>
            <div className="glass-static stat-card animate-fade-slide-up stagger-3">
              <div className="stat-value" style={{ color: 'var(--accent-violet)' }}>{feedback?.length || 0}</div>
              <div className="stat-label">Feedback Received</div>
            </div>
          </div>

          <div className="results-grid">
            {fieldData.length > 0 && (
              <div className="glass-static chart-container animate-fade-slide-up stagger-4">
                <h3>Career Field Distribution</h3>
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie data={fieldData} cx="50%" cy="50%" innerRadius={50} outerRadius={80} dataKey="value" label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                      {fieldData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Pie>
                    <Tooltip contentStyle={{ background: '#0d1220', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '10px', color: '#e8ecf4' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            )}

            {levelData.length > 0 && (
              <div className="glass-static chart-container animate-fade-slide-up stagger-5">
                <h3>Experience Levels</h3>
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={levelData}>
                    <XAxis dataKey="name" tick={{ fill: '#8892a8', fontSize: 12 }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fill: '#8892a8', fontSize: 12 }} axisLine={false} tickLine={false} />
                    <Tooltip contentStyle={{ background: '#0d1220', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '10px', color: '#e8ecf4' }} />
                    <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                      {levelData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          {scoreData.length > 0 && (
            <div className="glass-static chart-container animate-fade-slide-up stagger-6">
              <h3>Score Distribution</h3>
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={scoreData}>
                  <XAxis dataKey="name" tick={{ fill: '#8892a8', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#8892a8', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ background: '#0d1220', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '10px', color: '#e8ecf4' }} />
                  <Bar dataKey="value" fill="#7c3aed" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </>
      )}

      {/* Users tab */}
      {tab === 'users' && (
        <div className="data-table-container animate-fade-slide-up">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th><th>Name</th><th>Email</th><th>Field</th><th>Level</th><th>Score</th><th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {users?.length > 0 ? users.map(u => (
                <tr key={u.id}>
                  <td>{u.id}</td>
                  <td>{u.predicted_name || u.name}</td>
                  <td>{u.predicted_mail || u.mail}</td>
                  <td><span className="skill-tag" style={{ fontSize: '0.75rem' }}>{u.predicted_field}</span></td>
                  <td>{u.level}</td>
                  <td>{u.resume_score}</td>
                  <td style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>{u.timestamp}</td>
                </tr>
              )) : (
                <tr><td colSpan={7} style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>No data yet</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {/* Feedback tab */}
      {tab === 'feedback' && (
        <div className="data-table-container animate-fade-slide-up">
          <table className="data-table">
            <thead>
              <tr><th>ID</th><th>Name</th><th>Email</th><th>Rating</th><th>Comments</th><th>Timestamp</th></tr>
            </thead>
            <tbody>
              {feedback?.length > 0 ? feedback.map(f => (
                <tr key={f.id}>
                  <td>{f.id}</td>
                  <td>{f.name}</td>
                  <td>{f.email}</td>
                  <td>{'⭐'.repeat(Number(f.score))}</td>
                  <td>{f.comments}</td>
                  <td style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>{f.timestamp}</td>
                </tr>
              )) : (
                <tr><td colSpan={6} style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>No feedback yet</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default function AdminPage() {
  const [token, setToken] = useState(null)
  return token ? <Dashboard token={token} /> : (
    <div className="page-container page-enter"><LoginForm onLogin={setToken} /></div>
  )
}
