export default function AboutPage() {
  return (
    <div className="page-container page-enter">
      <div className="about-hero">
        <h1 className="gradient-text">🧠 AI Resume Analyzer</h1>
        <p>An intelligent tool that parses your resume, identifies skills, predicts career fields, and provides personalized recommendations to help you land your dream job.</p>
      </div>

      {/* Feature cards */}
      <div className="info-card-row">
        <div className="glass info-card animate-fade-slide-up stagger-1">
          <h3>📄 Smart Parsing</h3>
          <p>Upload your PDF resume and our AI extracts key information — name, email, skills, education, and more — automatically using NLP.</p>
        </div>
        <div className="glass info-card animate-fade-slide-up stagger-2">
          <h3>🎯 Career Prediction</h3>
          <p>Based on your skill set, we predict your best-fit career field — Data Science, Web Dev, Android, iOS, or UI/UX — and recommend skills to learn.</p>
        </div>
        <div className="glass info-card animate-fade-slide-up stagger-3">
          <h3>💡 Resume Scoring</h3>
          <p>Get a detailed score breakdown based on the presence of key sections like Experience, Projects, Certifications, and more.</p>
        </div>
      </div>

      <div className="section-divider" />

      {/* Tech stack */}
      <div className="section-header">
        <h2 style={{ fontSize: '1.4rem' }}>⚙️ Tech Stack</h2>
        <p>Built with modern technologies</p>
      </div>
      <div className="tech-grid" style={{ marginBottom: '2rem' }}>
        {[
          '🐍 Python', '⚛️ React', '🎨 Tailwind CSS', '🌶️ Flask',
          '🗄️ MySQL', '📊 Recharts', '🔍 spaCy NLP', '📄 pdfplumber',
          '⚡ Vite', '🌐 REST API'
        ].map((t, i) => (
          <div key={i} className="tech-item animate-fade-slide-up" style={{ animationDelay: `${0.05 * i}s` }}>
            {t}
          </div>
        ))}
      </div>

      <div className="section-divider" />

      {/* How it works */}
      <div className="section-header">
        <h2 style={{ fontSize: '1.4rem' }}>🔄 How It Works</h2>
      </div>
      <div className="info-card-row">
        <div className="glass-static info-card animate-fade-slide-up stagger-1">
          <h3>1️⃣ Upload</h3>
          <p>Drop your resume PDF into the upload zone. We accept standard PDF format resumes.</p>
        </div>
        <div className="glass-static info-card animate-fade-slide-up stagger-2">
          <h3>2️⃣ Analyze</h3>
          <p>Our AI engine parses the document, extracts entities, identifies skills, and evaluates content sections.</p>
        </div>
        <div className="glass-static info-card animate-fade-slide-up stagger-3">
          <h3>3️⃣ Improve</h3>
          <p>Review your score, tips, skill gaps, and recommended courses to strengthen your resume.</p>
        </div>
      </div>

      <div className="section-divider" />

      {/* Credits */}
      <div className="glass-static" style={{ padding: '2rem', textAlign: 'center', marginBottom: '2rem' }}>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          Built with 🤍 by <strong style={{ color: 'var(--accent-teal)' }}>Uddipan Das</strong>
        </p>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '0.4rem' }}>
          AI Resume Analyzer — Empowering job seekers with data-driven insights
        </p>
      </div>
    </div>
  )
}
