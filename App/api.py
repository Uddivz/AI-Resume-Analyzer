"""
Flask REST API for the AI Resume Analyzer.
Wraps existing Python logic (resume_parser, Courses, scoring) for the React frontend.
"""

import os
import sys
import time
import datetime
import secrets
import socket
import platform
import random
import re

from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import pdfplumber
import geocoder
from geopy.geocoders import Nominatim

# Ensure the App directory is on the path for local imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resume_parser import ResumeParser
from Courses import ds_course, web_course, android_course, ios_course, uiux_course

import nltk
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root@MySQL4admin',
    'db': 'cv',
}

def get_db():
    """Return a fresh DB connection + cursor."""
    conn = pymysql.connect(**DB_CONFIG)
    return conn, conn.cursor()


def ensure_tables():
    """Create database and tables if they don't exist."""
    conn, cur = get_db()
    cur.execute("CREATE DATABASE IF NOT EXISTS CV;")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_data (
            ID INT NOT NULL AUTO_INCREMENT,
            sec_token varchar(20) NOT NULL,
            ip_add varchar(50) NULL,
            host_name varchar(50) NULL,
            dev_user varchar(50) NULL,
            os_name_ver varchar(50) NULL,
            latlong varchar(50) NULL,
            city varchar(50) NULL,
            state varchar(50) NULL,
            country varchar(50) NULL,
            act_name varchar(50) NOT NULL,
            act_mail varchar(50) NOT NULL,
            act_mob varchar(20) NOT NULL,
            Name varchar(500) NOT NULL,
            Email_ID VARCHAR(500) NOT NULL,
            resume_score VARCHAR(8) NOT NULL,
            Timestamp VARCHAR(50) NOT NULL,
            Page_no VARCHAR(5) NOT NULL,
            Predicted_Field BLOB NOT NULL,
            User_level BLOB NOT NULL,
            Actual_skills BLOB NOT NULL,
            Recommended_skills BLOB NOT NULL,
            Recommended_courses BLOB NOT NULL,
            pdf_name varchar(50) NOT NULL,
            PRIMARY KEY (ID)
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_feedback (
            ID INT NOT NULL AUTO_INCREMENT,
            feed_name varchar(50) NOT NULL,
            feed_email VARCHAR(50) NOT NULL,
            feed_score VARCHAR(5) NOT NULL,
            comments VARCHAR(100) NULL,
            Timestamp VARCHAR(50) NOT NULL,
            PRIMARY KEY (ID)
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


# ---------------------------------------------------------------------------
# Helpers (ported from App.py)
# ---------------------------------------------------------------------------

def pdf_reader(file_path):
    """Read PDF file and extract text using pdfplumber."""
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def compute_score(resume_text):
    """Compute resume score based on section presence. Returns (score, tips)."""
    tips = []
    score = 0

    checks = [
        (['Objective', 'Summary'], 6, 'Objective/Summary',
         'Awesome! You have added Objective/Summary',
         'Please add your career objective — it shows recruiters your career intention.'),
        (['Education', 'School', 'College'], 12, 'Education',
         'Awesome! You have added Education Details',
         'Please add Education — it shows your qualification level to recruiters.'),
        (['EXPERIENCE', 'Experience'], 16, 'Experience',
         'Awesome! You have added Experience',
         'Please add Experience — it helps you stand out from the crowd.'),
        (['INTERNSHIPS', 'INTERNSHIP', 'Internships', 'Internship'], 6, 'Internships',
         'Awesome! You have added Internships',
         'Please add Internships — it helps you stand out from the crowd.'),
        (['SKILLS', 'SKILL', 'Skills', 'Skill'], 7, 'Skills',
         'Awesome! You have added Skills',
         'Please add Skills — it will help you a lot.'),
        (['HOBBIES', 'Hobbies'], 4, 'Hobbies',
         'Awesome! You have added your Hobbies',
         'Please add Hobbies — it shows your personality to recruiters.'),
        (['INTERESTS', 'Interests'], 5, 'Interests',
         'Awesome! You have added your Interests',
         'Please add Interests — it shows what drives you beyond work.'),
        (['ACHIEVEMENTS', 'Achievements'], 13, 'Achievements',
         'Awesome! You have added your Achievements',
         'Please add Achievements — it shows you are capable for the position.'),
        (['CERTIFICATIONS', 'Certifications', 'Certification'], 12, 'Certifications',
         'Awesome! You have added your Certifications',
         'Please add Certifications — it shows your specialization.'),
        (['PROJECTS', 'PROJECT', 'Projects', 'Project'], 19, 'Projects',
         'Awesome! You have added your Projects',
         'Please add Projects — it shows relevant work experience.'),
    ]

    for keywords, points, section, pos_msg, neg_msg in checks:
        if any(kw in resume_text for kw in keywords):
            score += points
            tips.append({'type': 'positive', 'section': section, 'message': pos_msg})
        else:
            tips.append({'type': 'negative', 'section': section, 'message': neg_msg})

    return min(score, 100), tips


def predict_field_and_skills(skills):
    """Predict career field and recommend skills based on detected skills."""
    ds_keyword = ['tensorflow','keras','pytorch','machine learning','deep learning','flask','streamlit']
    web_keyword = ['react', 'django', 'node js', 'react js', 'php', 'laravel', 'magento', 'wordpress','javascript', 'angular js', 'c#', 'asp.net', 'flask']
    android_keyword = ['android','android development','flutter','kotlin','xml','kivy']
    ios_keyword = ['ios','ios development','swift','cocoa','cocoa touch','xcode']
    uiux_keyword = ['ux','adobe xd','figma','zeplin','balsamiq','ui','prototyping','wireframes','storyframes','adobe photoshop','photoshop','editing','adobe illustrator','illustrator','adobe after effects','after effects','adobe premier pro','premier pro','adobe indesign','indesign','wireframe','solid','grasp','user research','user experience']

    field_map = {
        'Data Science': (ds_keyword, ['Data Visualization','Predictive Analysis','Statistical Modeling','Data Mining','Clustering & Classification','Data Analytics','Quantitative Analysis','Web Scraping','ML Algorithms','Keras','Pytorch','Probability','Scikit-learn','Tensorflow','Flask','Streamlit'], ds_course),
        'Web Development': (web_keyword, ['React','Django','Node JS','React JS','php','laravel','Magento','wordpress','Javascript','Angular JS','c#','Flask','SDK'], web_course),
        'Android Development': (android_keyword, ['Android','Android development','Flutter','Kotlin','XML','Java','Kivy','GIT','SDK','SQLite'], android_course),
        'IOS Development': (ios_keyword, ['IOS','IOS Development','Swift','Cocoa','Cocoa Touch','Xcode','Objective-C','SQLite','Plist','StoreKit','UI-Kit','AV Foundation','Auto-Layout'], ios_course),
        'UI-UX Development': (uiux_keyword, ['UI','User Experience','Adobe XD','Figma','Zeplin','Balsamiq','Prototyping','Wireframes','Storyframes','Adobe Photoshop','Editing','Illustrator','After Effects','Premier Pro','Indesign','Wireframe','Solid','Grasp','User Research'], uiux_course),
    }

    for skill in (skills or []):
        for field, (keywords, rec_skills, courses) in field_map.items():
            if skill.lower() in keywords:
                random.shuffle(courses)
                return {
                    'field': field,
                    'recommended_skills': rec_skills,
                    'courses': [{'name': c[0], 'url': c[1]} for c in courses[:5]],
                }

    return {
        'field': 'NA',
        'recommended_skills': [],
        'courses': [],
    }


def predict_level(resume_text, no_of_pages):
    """Predict candidate experience level."""
    text_upper = resume_text.upper()
    if no_of_pages == 1:
        return 'Fresher'
    elif 'INTERNSHIP' in text_upper:
        return 'Intermediate'
    elif 'EXPERIENCE' in text_upper or 'WORK EXPERIENCE' in text_upper:
        return 'Experienced'
    return 'Fresher'


# ---------------------------------------------------------------------------
# API Routes
# ---------------------------------------------------------------------------

@app.route('/api/analyze', methods=['POST'])
def analyze_resume():
    """Upload + analyze a resume PDF."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    act_name = request.form.get('name', '')
    act_mail = request.form.get('email', '')
    act_mob = request.form.get('mobile', '')

    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Only PDF files are supported'}), 400

    # Save file
    upload_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Uploaded_Resumes')
    os.makedirs(upload_dir, exist_ok=True)
    save_path = os.path.join(upload_dir, file.filename)
    file.save(save_path)

    # Parse resume
    resume_data = ResumeParser(save_path).get_extracted_data()
    if not resume_data:
        return jsonify({'error': 'Failed to parse resume'}), 500

    resume_text = pdf_reader(save_path)
    score, tips = compute_score(resume_text)
    level = predict_level(resume_text, resume_data['no_of_pages'])
    prediction = predict_field_and_skills(resume_data['skills'])

    # Gather system info
    sec_token = secrets.token_urlsafe(12)
    host_name = socket.gethostname()
    ip_add = socket.gethostbyname(host_name)
    dev_user = os.getlogin()
    os_name_ver = platform.system() + " " + platform.release()
    try:
        g = geocoder.ip('me')
        latlong = g.latlng
        if latlong:
            geolocator = Nominatim(user_agent="http")
            location = geolocator.reverse(latlong, language='en')
            address = location.raw['address']
            city = address.get('city', '')
            state = address.get('state', '')
            country = address.get('country', '')
        else:
            latlong, city, state, country = '', '', '', ''
    except Exception:
        latlong, city, state, country = '', '', '', ''

    ts = time.time()
    timestamp = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d_%H:%M:%S')

    # Store in DB
    try:
        conn, cur = get_db()
        cur.execute("""
            INSERT INTO user_data VALUES
            (0,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            str(sec_token), str(ip_add), host_name, dev_user, os_name_ver,
            str(latlong), city, state, country, act_name, act_mail, act_mob,
            resume_data.get('name', ''), resume_data.get('email', ''),
            str(score), timestamp, str(resume_data['no_of_pages']),
            prediction['field'], level,
            str(resume_data['skills']), str(prediction['recommended_skills']),
            str(prediction['courses']), file.filename
        ))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"DB insert error: {e}")

    return jsonify({
        'name': resume_data.get('name'),
        'email': resume_data.get('email'),
        'mobile': resume_data.get('mobile_number'),
        'degree': resume_data.get('degree'),
        'no_of_pages': resume_data.get('no_of_pages'),
        'skills': resume_data.get('skills', []),
        'score': score,
        'tips': tips,
        'level': level,
        'predicted_field': prediction['field'],
        'recommended_skills': prediction['recommended_skills'],
        'courses': prediction['courses'],
    })


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Submit user feedback."""
    data = request.json
    ts = time.time()
    timestamp = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d_%H:%M:%S')
    try:
        conn, cur = get_db()
        cur.execute("""
            INSERT INTO user_feedback VALUES (0,%s,%s,%s,%s,%s)
        """, (data['name'], data['email'], str(data['score']), data.get('comments', ''), timestamp))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    """Fetch all feedback data."""
    try:
        conn, cur = get_db()
        cur.execute('SELECT * FROM user_feedback')
        data = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([
            {'id': r[0], 'name': r[1], 'email': r[2], 'score': r[3], 'comments': r[4], 'timestamp': r[5]}
            for r in data
        ])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Simple admin auth check."""
    data = request.json
    if data.get('username') == 'admin' and data.get('password') == 'admin@resume-analyzer':
        return jsonify({'success': True, 'token': secrets.token_urlsafe(32)})
    return jsonify({'error': 'Wrong credentials'}), 401


@app.route('/api/admin/data', methods=['GET'])
def admin_data():
    """Fetch admin dashboard data."""
    try:
        conn, cur = get_db()

        cur.execute("""
            SELECT ID, ip_add, resume_score,
                   convert(Predicted_Field using utf8),
                   convert(User_level using utf8),
                   city, state, country
            FROM user_data
        """)
        analytics_raw = cur.fetchall()

        cur.execute("""
            SELECT ID, sec_token, ip_add, act_name, act_mail, act_mob,
                   convert(Predicted_Field using utf8), Timestamp, Name, Email_ID,
                   resume_score, Page_no, pdf_name,
                   convert(User_level using utf8),
                   convert(Actual_skills using utf8),
                   convert(Recommended_skills using utf8),
                   convert(Recommended_courses using utf8),
                   city, state, country, latlong, os_name_ver, host_name, dev_user
            FROM user_data
        """)
        users_raw = cur.fetchall()

        cur.execute('SELECT * FROM user_feedback')
        feedback_raw = cur.fetchall()

        cur.close()
        conn.close()

        users = [dict(zip([
            'id','token','ip','name','mail','mobile','predicted_field','timestamp',
            'predicted_name','predicted_mail','resume_score','pages','filename',
            'level','skills','rec_skills','rec_courses','city','state','country',
            'latlong','os','hostname','server_user'
        ], row)) for row in users_raw]

        feedback = [
            {'id': r[0], 'name': r[1], 'email': r[2], 'score': r[3], 'comments': r[4], 'timestamp': r[5]}
            for r in feedback_raw
        ]

        # Analytics aggregations
        fields = {}
        levels = {}
        scores = {}
        cities = {}
        states = {}
        countries = {}
        ips = {}
        for r in analytics_raw:
            fields[r[3]] = fields.get(r[3], 0) + 1
            levels[r[4]] = levels.get(r[4], 0) + 1
            scores[r[2]] = scores.get(r[2], 0) + 1
            if r[5]: cities[r[5]] = cities.get(r[5], 0) + 1
            if r[6]: states[r[6]] = states.get(r[6], 0) + 1
            if r[7]: countries[r[7]] = countries.get(r[7], 0) + 1
            ips[r[1]] = ips.get(r[1], 0) + 1

        f_scores = {}
        for r in feedback_raw:
            f_scores[r[3]] = f_scores.get(r[3], 0) + 1

        return jsonify({
            'total_users': len(users_raw),
            'users': users,
            'feedback': feedback,
            'analytics': {
                'fields': fields,
                'levels': levels,
                'scores': scores,
                'cities': cities,
                'states': states,
                'countries': countries,
                'ips': ips,
                'feedback_scores': f_scores,
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    ensure_tables()
    app.run(debug=True, port=5000)
