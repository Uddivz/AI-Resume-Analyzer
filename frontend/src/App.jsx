import { Routes, Route, NavLink } from 'react-router-dom'
import UserPage from './pages/UserPage'
import FeedbackPage from './pages/FeedbackPage'
import AboutPage from './pages/AboutPage'
import AdminPage from './pages/AdminPage'
import './App.css'

function App() {
  return (
    <>
      {/* Aurora background */}
      <div className="aurora-bg">
        <div className="aurora-third"></div>
      </div>

      {/* Navbar */}
      <nav className="navbar">
        <a href="/" className="navbar-brand">
          <span className="brand-icon">🧠</span>
          AI Resume Analyzer
        </a>
        <div className="navbar-links">
          <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>Analyze</NavLink>
          <NavLink to="/feedback" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>Feedback</NavLink>
          <NavLink to="/about" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>About</NavLink>
          <NavLink to="/admin" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>Admin</NavLink>
        </div>
      </nav>

      {/* Routes */}
      <Routes>
        <Route path="/" element={<UserPage />} />
        <Route path="/feedback" element={<FeedbackPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/admin" element={<AdminPage />} />
      </Routes>
    </>
  )
}

export default App
