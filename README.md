<div align="center">
  <h1>🧠 AI Resume Analyzer</h1>
  <p>An AI-powered tool that parses resumes, identifies skills, predicts career fields, and provides personalized recommendations to help you land your dream job.</p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white" alt="python" />
    <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white" alt="react" />
    <img src="https://img.shields.io/badge/Flask-3.x-000?logo=flask&logoColor=white" alt="flask" />
    <img src="https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white" alt="vite" />
    <img src="https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white" alt="mysql" />
    <img src="https://img.shields.io/github/license/Uddivz/AI-Resume-Analyzer?color=yellow" alt="license" />
  </p>

  <p>
    <strong>Built with 🤍 by <a href="https://github.com/Uddivz">Uddipan Das</a></strong>
  </p>
</div>

<br/>

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **Smart Resume Parsing** | Upload a PDF resume — AI extracts name, email, skills, education & more using NLP (spaCy) |
| 🎯 **Career Field Prediction** | Predicts best-fit career — Data Science, Web Dev, Android, iOS, or UI/UX |
| 💡 **Skill Recommendations** | Identifies skill gaps and suggests skills to boost your profile |
| 🎓 **Course Recommendations** | Curated online courses & certifications for your predicted field |
| 📊 **Resume Scoring** | Section-by-section scoring (Experience, Projects, Certifications, etc.) with actionable tips |
| 🔐 **Admin Dashboard** | Analytics, user data, feedback — all in one place with interactive charts |
| 💬 **Feedback System** | Star ratings and comments from users |

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 19, Vite 8, Tailwind CSS, Recharts |
| **Backend** | Python 3.13, Flask, spaCy NLP, pdfplumber |
| **Database** | MySQL 8 |
| **Design** | Glassmorphism UI, Aurora Background, Micro-animations |

## 🚀 Quick Start

### Prerequisites
- **Python 3.13+** — [Download](https://www.python.org/downloads/)
- **Node.js 18+** — [Download](https://nodejs.org/)
- **MySQL 8** — [Download](https://www.mysql.com/downloads/)

### 1. Clone the repo
```bash
git clone https://github.com/Uddivz/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

### 2. Backend Setup
```bash
# Create & activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
cd App
pip install -r requirements-api.txt
python -m spacy download en_core_web_sm
```

Update the MySQL credentials in `App/api.py` (line 40-44) if needed:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'db': 'cv',
}
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

### 4. Run the App
```bash
# Terminal 1 — Backend (from App/ directory)
python api.py

# Terminal 2 — Frontend (from frontend/ directory)
npm run dev
```

Open **http://localhost:5173** in your browser.

## 📖 Usage

1. **Upload** — Drop your PDF resume into the upload zone
2. **Analyze** — AI parses the document, extracts skills, predicts your career field
3. **Improve** — Review your score, tips, skill gaps, and recommended courses

**Admin Panel:** Navigate to `/admin` and login with:
- Username: `admin`
- Password: `admin@resume-analyzer`

## 📁 Project Structure

```
AI-Resume-Analyzer/
├── App/
│   ├── api.py              # Flask REST API
│   ├── App.py              # Legacy Streamlit app
│   ├── resume_parser.py    # Custom NLP resume parser (spaCy)
│   ├── skills.csv          # Skills database
│   ├── Courses.py          # Course recommendations data
│   └── requirements-api.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Router + Navbar
│   │   ├── App.css         # Layout styles
│   │   ├── index.css       # Design system (glassmorphism)
│   │   ├── main.jsx        # Entry point
│   │   └── pages/
│   │       ├── UserPage.jsx      # Resume upload + analysis
│   │       ├── FeedbackPage.jsx  # Feedback form
│   │       ├── AboutPage.jsx     # About page
│   │       └── AdminPage.jsx     # Admin dashboard
│   ├── package.json
│   └── vite.config.js      # API proxy config
└── README.md
```

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">
  <p>Built with 🤍 by <strong><a href="https://github.com/Uddivz">Uddipan Das</a></strong></p>
</div>
