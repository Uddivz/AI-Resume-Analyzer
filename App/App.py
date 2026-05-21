# Developed by dnoobnerd [https://dnoobnerd.netlify.app]    Made with Streamlit


###### Packages Used ######
import streamlit as st # core package used in this project
import pandas as pd
import base64, random
import time,datetime
import pymysql
import os
import socket
import platform
import geocoder
import secrets
import random
import pdfplumber
import plotly.express as px # to create visualisations at the admin session
import plotly.graph_objects as go
from geopy.geocoders import Nominatim
# libraries used to parse the pdf files
from resume_parser import ResumeParser
from streamlit_tags import st_tags
from PIL import Image
# pre stored data for prediction purposes
from Courses import ds_course,web_course,android_course,ios_course,uiux_course
import nltk
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


###### Preprocessing functions ######


# Generates a link allowing the data in a given panda dataframe to be downloaded in csv format 
def get_csv_download_link(df,filename,text):
    csv = df.to_csv(index=False)
    ## bytes conversions
    b64 = base64.b64encode(csv.encode()).decode()      
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{text}</a>'
    return href


# Reads Pdf file and check_extractable
def pdf_reader(file):
    """Read PDF file and extract text using pdfplumber."""
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


# show uploaded file path to view pdf_display
def show_pdf(file_path):
    with open(file_path, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode('utf-8')
    pdf_display = F'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)


# course recommendations which has data already loaded from Courses.py
def course_recommender(course_list):
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown('<h3 class="gradient-text">🎓 Courses & Certificates Recommendations</h3>', unsafe_allow_html=True)
    c = 0
    rec_course = []
    ## slider to choose from range 1-10
    no_of_reco = st.slider('Choose Number of Course Recommendations:', 1, 10, 5)
    random.shuffle(course_list)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    for c_name, c_link in course_list:
        c += 1
        st.markdown(f'<div style="padding: 0.4rem 0; border-bottom: 1px solid rgba(255,255,255,0.05);"><span style="color: #667eea; font-weight: 600;">{c}.</span> <a href="{c_link}" target="_blank" style="color: #c0c0ff; text-decoration: none; transition: color 0.2s;">{c_name}</a></div>', unsafe_allow_html=True)
        rec_course.append(c_name)
        if c == no_of_reco:
            break
    st.markdown('</div>', unsafe_allow_html=True)
    return rec_course


###### Database Stuffs ######


# sql connector
try:
    connection = pymysql.connect(host='localhost',user='root',password='root@MySQL4admin',db='cv')
    cursor = connection.cursor()
except Exception as e:
    connection = None
    cursor = None
    _db_error_msg = f"Database Connection Failed: {e}. Please ensure MySQL is running and credentials are correct."


# inserting miscellaneous data, fetched results, prediction and recommendation into user_data table
def insert_data(sec_token,ip_add,host_name,dev_user,os_name_ver,latlong,city,state,country,act_name,act_mail,act_mob,name,email,res_score,timestamp,no_of_pages,reco_field,cand_level,skills,recommended_skills,courses,pdf_name):
    DB_table_name = 'user_data'
    insert_sql = "insert into " + DB_table_name + """
    values (0,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    rec_values = (str(sec_token),str(ip_add),host_name,dev_user,os_name_ver,str(latlong),city,state,country,act_name,act_mail,act_mob,name,email,str(res_score),timestamp,str(no_of_pages),reco_field,cand_level,skills,recommended_skills,courses,pdf_name)
    cursor.execute(insert_sql, rec_values)
    connection.commit()


# inserting feedback data into user_feedback table
def insertf_data(feed_name,feed_email,feed_score,comments,Timestamp):
    DBf_table_name = 'user_feedback'
    insertfeed_sql = "insert into " + DBf_table_name + """
    values (0,%s,%s,%s,%s,%s)"""
    rec_values = (feed_name, feed_email, feed_score, comments, Timestamp)
    cursor.execute(insertfeed_sql, rec_values)
    connection.commit()


###### Setting Page Configuration (favicon, Logo, Title) ######


st.set_page_config(
   page_title="AI Resume Analyzer",
   page_icon='./Logo/recommend.png',
   layout="wide",
)


###### Custom CSS for Modern UI ######
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* === Global === */
    html, body, .stApp {
        font-family: 'Inter', sans-serif !important;
    }
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #1a1a2e 40%, #16213e 100%);
    }
    .block-container {
        padding-top: 2rem !important;
        max-width: 1100px;
    }

    /* === Sidebar === */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a0a1a 0%, #1a1a3e 100%) !important;
        border-right: 1px solid rgba(100, 120, 255, 0.15);
    }
    section[data-testid="stSidebar"] .stMarkdown h1 {
        color: #e0e0ff !important;
        font-size: 1.3rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stSelectbox label {
        color: #a0a0cc !important;
        font-weight: 500 !important;
    }

    /* === Headings === */
    h1, h2, h3, h4, h5 {
        color: #e8e8ff !important;
    }
    .stMarkdown h1 { font-weight: 800 !important; letter-spacing: -0.02em; }
    .stMarkdown h2 { font-weight: 700 !important; }

    /* === Cards / Glassmorphism containers === */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem 2rem;
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(100, 120, 255, 0.25);
        box-shadow: 0 8px 32px rgba(80, 100, 255, 0.1);
        transform: translateY(-2px);
    }

    /* === Info cards for resume tips === */
    .tip-positive {
        background: linear-gradient(135deg, rgba(30, 215, 96, 0.08), rgba(30, 215, 96, 0.02));
        border-left: 4px solid #1ed760;
        border-radius: 8px;
        padding: 0.75rem 1.2rem;
        margin: 0.5rem 0;
        color: #b0ffcf;
        font-weight: 500;
        font-size: 0.92rem;
    }
    .tip-negative {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.08), rgba(255, 107, 107, 0.02));
        border-left: 4px solid #ff6b6b;
        border-radius: 8px;
        padding: 0.75rem 1.2rem;
        margin: 0.5rem 0;
        color: #ffb3b3;
        font-weight: 500;
        font-size: 0.92rem;
    }

    /* === Score display === */
    .score-container {
        text-align: center;
        padding: 2rem;
    }
    .score-big {
        font-size: 4.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.1;
    }
    .score-label {
        font-size: 1rem;
        color: #a0a0cc;
        margin-top: 0.5rem;
        font-weight: 500;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    /* === Level badges === */
    .level-badge {
        display: inline-block;
        padding: 0.4rem 1.2rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.9rem;
        letter-spacing: 0.03em;
        margin: 0.5rem 0;
    }
    .level-fresher {
        background: linear-gradient(135deg, #f093fb33, #f5576c33);
        border: 1px solid #f093fb66;
        color: #f5a0d0;
    }
    .level-intermediate {
        background: linear-gradient(135deg, #4facfe33, #00f2fe33);
        border: 1px solid #4facfe66;
        color: #8ed8ff;
    }
    .level-experienced {
        background: linear-gradient(135deg, #43e97b33, #38f9d733);
        border: 1px solid #43e97b66;
        color: #8effc5;
    }

    /* === Buttons === */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
    }

    /* === Text inputs === */
    .stTextInput input, .stTextArea textarea {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 10px !important;
        color: #e0e0ff !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2) !important;
    }

    /* === File uploader === */
    .stFileUploader {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 2px dashed rgba(102, 126, 234, 0.3) !important;
        border-radius: 16px !important;
        padding: 1rem !important;
    }

    /* === Progress bar === */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb) !important;
        border-radius: 10px !important;
    }

    /* === Dataframes === */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* === Alerts (success, warning, error, info) === */
    .stAlert { border-radius: 10px !important; }

    /* === Selectbox === */
    .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(255, 255, 255, 0.05) !important;
        border-color: rgba(255, 255, 255, 0.1) !important;
        border-radius: 10px !important;
    }

    /* === Slider === */
    .stSlider > div > div > div { color: #667eea !important; }

    /* === Section divider === */
    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.3), transparent);
        margin: 2rem 0;
    }

    /* === Animated gradient text === */
    .gradient-text {
        background: linear-gradient(135deg, #667eea, #764ba2, #f093fb, #667eea);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradient-shift 4s ease infinite;
    }
    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* === Form styling === */
    .stForm {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 1.5rem !important;
    }

    /* === Hide default streamlit elements === */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


###### Main function run() ######


def run():
    
    # (Logo, Heading, Sidebar etc)
    img = Image.open('./Logo/RESUM.png')
    st.image(img, use_container_width=True)
    if connection is None:
        st.error(_db_error_msg)
        st.stop()
    st.sidebar.markdown("# 🧠 Navigation")
    activities = ["User", "Feedback", "About", "Admin"]
    choice = st.sidebar.selectbox("Choose a section:", activities)
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<p style="color: #8080aa; font-size: 0.85rem;">Built with 🤍 by <strong style="color: #c0c0ff;">Uddipan Das</strong></p>',
        unsafe_allow_html=True
    )

    ###### Creating Database and Table ######


    # Create the DB
    db_sql = """CREATE DATABASE IF NOT EXISTS CV;"""
    cursor.execute(db_sql)


    # Create table user_data and user_feedback
    DB_table_name = 'user_data'
    table_sql = "CREATE TABLE IF NOT EXISTS " + DB_table_name + """
                    (ID INT NOT NULL AUTO_INCREMENT,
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
                """
    cursor.execute(table_sql)


    DBf_table_name = 'user_feedback'
    tablef_sql = "CREATE TABLE IF NOT EXISTS " + DBf_table_name + """
                    (ID INT NOT NULL AUTO_INCREMENT,
                        feed_name varchar(50) NOT NULL,
                        feed_email VARCHAR(50) NOT NULL,
                        feed_score VARCHAR(5) NOT NULL,
                        comments VARCHAR(100) NULL,
                        Timestamp VARCHAR(50) NOT NULL,
                        PRIMARY KEY (ID)
                    );
                """
    cursor.execute(tablef_sql)


    ###### CODE FOR CLIENT SIDE (USER) ######

    if choice == 'User':
        
        # Collecting Miscellaneous Information
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<h3 class="gradient-text">📋 Your Details</h3>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            act_name = st.text_input('Name *')
        with col2:
            act_mail = st.text_input('Email *')
        with col3:
            act_mob  = st.text_input('Mobile *')
        st.markdown('</div>', unsafe_allow_html=True)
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


        # Upload Resume
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown('<h3 class="gradient-text">📄 Upload Your Resume</h3>', unsafe_allow_html=True)
        st.markdown('<p style="color: #a0a0cc;">Drop your PDF below and get AI-powered insights instantly</p>', unsafe_allow_html=True)
        
        ## file upload in pdf format
        pdf_file = st.file_uploader("Choose your Resume", type=["pdf"])
        if pdf_file is not None:
            with st.spinner('✨ Analyzing your resume...'):
                time.sleep(2)
        
            ### saving the uploaded resume to folder
            save_image_path = './Uploaded_Resumes/'+pdf_file.name
            pdf_name = pdf_file.name
            with open(save_image_path, "wb") as f:
                f.write(pdf_file.getbuffer())
            show_pdf(save_image_path)

            ### parsing and extracting whole resume 
            resume_data = ResumeParser(save_image_path).get_extracted_data()
            if resume_data:
                
                ## Get the whole resume data into resume_text
                resume_text = pdf_reader(save_image_path)

                ## Showing Analyzed data from (resume_data)
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                st.markdown('<h2 class="gradient-text">📊 Resume Analysis</h2>', unsafe_allow_html=True)
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.markdown('<h4 style="color: #e0e0ff;">👤 Basic Information</h4>', unsafe_allow_html=True)
                try:
                    info_col1, info_col2 = st.columns(2)
                    with info_col1:
                        st.markdown(f'**Name:** {resume_data["name"]}')
                        st.markdown(f'**Email:** {resume_data["email"]}')
                        st.markdown(f'**Contact:** {resume_data["mobile_number"]}')
                    with info_col2:
                        st.markdown(f'**Degree:** {resume_data["degree"]}')
                        st.markdown(f'**Pages:** {resume_data["no_of_pages"]}')
                except (KeyError, TypeError) as e:
                    st.warning(f"Could not display some basic info: {e}")
                st.markdown('</div>', unsafe_allow_html=True)

                ## Predicting Candidate Experience Level 
                ### Trying with different possibilities
                cand_level = ''
                resume_text_upper = resume_text.upper()
                if resume_data['no_of_pages'] == 1:
                    cand_level = "Fresher"
                elif 'INTERNSHIP' in resume_text_upper:
                    cand_level = "Intermediate"
                elif 'EXPERIENCE' in resume_text_upper or 'WORK EXPERIENCE' in resume_text_upper:
                    cand_level = "Experienced"
                else:
                    cand_level = "Fresher"

                level_class = {'Fresher': 'level-fresher', 'Intermediate': 'level-intermediate', 'Experienced': 'level-experienced'}
                level_emoji = {'Fresher': '🌱', 'Intermediate': '🚀', 'Experienced': '⭐'}
                st.markdown(f'<span class="level-badge {level_class[cand_level]}">{level_emoji[cand_level]} {cand_level} Level</span>', unsafe_allow_html=True)


                ## Skills Analyzing and Recommendation
                st.subheader("**Skills Recommendation 💡**")
                
                ### Current Analyzed Skills
                keywords = st_tags(label='### Your Current Skills',
                text='See our skills recommendation below',value=resume_data['skills'],key = '1  ')

                ### Keywords for Recommendations
                ds_keyword = ['tensorflow','keras','pytorch','machine learning','deep learning','flask','streamlit']
                web_keyword = ['react', 'django', 'node js', 'react js', 'php', 'laravel', 'magento', 'wordpress','javascript', 'angular js', 'c#', 'asp.net', 'flask']
                android_keyword = ['android','android development','flutter','kotlin','xml','kivy']
                ios_keyword = ['ios','ios development','swift','cocoa','cocoa touch','xcode']
                uiux_keyword = ['ux','adobe xd','figma','zeplin','balsamiq','ui','prototyping','wireframes','storyframes','adobe photoshop','photoshop','editing','adobe illustrator','illustrator','adobe after effects','after effects','adobe premier pro','premier pro','adobe indesign','indesign','wireframe','solid','grasp','user research','user experience']
                n_any = ['english','communication','writing', 'microsoft office', 'leadership','customer management', 'social media']
                ### Skill Recommendations Starts                
                recommended_skills = []
                reco_field = ''
                rec_course = ''

                ### condition starts to check skills from keywords and predict field
                for i in (resume_data['skills'] or []):
                
                    #### Data science recommendation
                    if i.lower() in ds_keyword:
                        print(i.lower())
                        reco_field = 'Data Science'
                        st.success("** Our analysis says you are looking for Data Science Jobs.**")
                        recommended_skills = ['Data Visualization','Predictive Analysis','Statistical Modeling','Data Mining','Clustering & Classification','Data Analytics','Quantitative Analysis','Web Scraping','ML Algorithms','Keras','Pytorch','Probability','Scikit-learn','Tensorflow',"Flask",'Streamlit']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '2')
                        st.markdown('''<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job</h5>''',unsafe_allow_html=True)
                        # course recommendation
                        rec_course = course_recommender(ds_course)
                        break

                    #### Web development recommendation
                    elif i.lower() in web_keyword:
                        print(i.lower())
                        reco_field = 'Web Development'
                        st.success("** Our analysis says you are looking for Web Development Jobs **")
                        recommended_skills = ['React','Django','Node JS','React JS','php','laravel','Magento','wordpress','Javascript','Angular JS','c#','Flask','SDK']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '3')
                        st.markdown('''<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>''',unsafe_allow_html=True)
                        # course recommendation
                        rec_course = course_recommender(web_course)
                        break

                    #### Android App Development
                    elif i.lower() in android_keyword:
                        print(i.lower())
                        reco_field = 'Android Development'
                        st.success("** Our analysis says you are looking for Android App Development Jobs **")
                        recommended_skills = ['Android','Android development','Flutter','Kotlin','XML','Java','Kivy','GIT','SDK','SQLite']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '4')
                        st.markdown('''<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>''',unsafe_allow_html=True)
                        # course recommendation
                        rec_course = course_recommender(android_course)
                        break

                    #### IOS App Development
                    elif i.lower() in ios_keyword:
                        print(i.lower())
                        reco_field = 'IOS Development'
                        st.success("** Our analysis says you are looking for IOS App Development Jobs **")
                        recommended_skills = ['IOS','IOS Development','Swift','Cocoa','Cocoa Touch','Xcode','Objective-C','SQLite','Plist','StoreKit',"UI-Kit",'AV Foundation','Auto-Layout']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '5')
                        st.markdown('''<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>''',unsafe_allow_html=True)
                        # course recommendation
                        rec_course = course_recommender(ios_course)
                        break

                    #### Ui-UX Recommendation
                    elif i.lower() in uiux_keyword:
                        print(i.lower())
                        reco_field = 'UI-UX Development'
                        st.success("** Our analysis says you are looking for UI-UX Development Jobs **")
                        recommended_skills = ['UI','User Experience','Adobe XD','Figma','Zeplin','Balsamiq','Prototyping','Wireframes','Storyframes','Adobe Photoshop','Editing','Illustrator','After Effects','Premier Pro','Indesign','Wireframe','Solid','Grasp','User Research']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '6')
                        st.markdown('''<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>''',unsafe_allow_html=True)
                        # course recommendation
                        rec_course = course_recommender(uiux_course)
                        break

                    #### For Not Any Recommendations
                    elif i.lower() in n_any:
                        print(i.lower())
                        reco_field = 'NA'
                        st.warning("** Currently our tool only predicts and recommends for Data Science, Web, Android, IOS and UI/UX Development**")
                        recommended_skills = ['No Recommendations']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Currently No Recommendations',value=recommended_skills,key = '7')
                        st.markdown('''<h5 style='text-align: left; color: #092851;'>Maybe Available in Future Updates</h5>''',unsafe_allow_html=True)
                        # course recommendation
                        rec_course = "Sorry! Not Available for this Field"
                        break


                ## Resume Scorer & Resume Writing Tips
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                st.markdown('<h2 class="gradient-text">💡 Resume Tips & Score</h2>', unsafe_allow_html=True)
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                resume_score = 0
                
                ### Predicting Whether these key points are added to the resume
                if 'Objective' in resume_text or 'Summary' in resume_text:
                    resume_score = resume_score+6
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added Objective/Summary</div>',unsafe_allow_html=True)                
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add your career objective — it shows recruiters your career intention.</div>',unsafe_allow_html=True)

                if 'Education' in resume_text or 'School' in resume_text or 'College' in resume_text:
                    resume_score = resume_score + 12
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added Education Details</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Education — it shows your qualification level to recruiters.</div>',unsafe_allow_html=True)

                if 'EXPERIENCE' in resume_text or 'Experience' in resume_text:
                    resume_score = resume_score + 16
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added Experience</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Experience — it helps you stand out from the crowd.</div>',unsafe_allow_html=True)

                if any(kw in resume_text for kw in ['INTERNSHIPS', 'INTERNSHIP', 'Internships', 'Internship']):
                    resume_score = resume_score + 6
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added Internships</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Internships — it helps you stand out from the crowd.</div>',unsafe_allow_html=True)

                if any(kw in resume_text for kw in ['SKILLS', 'SKILL', 'Skills', 'Skill']):
                    resume_score = resume_score + 7
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added Skills</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Skills — it will help you a lot.</div>',unsafe_allow_html=True)

                if 'HOBBIES' in resume_text or 'Hobbies' in resume_text:
                    resume_score = resume_score + 4
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added your Hobbies</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Hobbies — it shows your personality to recruiters.</div>',unsafe_allow_html=True)

                if 'INTERESTS' in resume_text or 'Interests' in resume_text:
                    resume_score = resume_score + 5
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added your Interests</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Interests — it shows what drives you beyond work.</div>',unsafe_allow_html=True)

                if 'ACHIEVEMENTS' in resume_text or 'Achievements' in resume_text:
                    resume_score = resume_score + 13
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added your Achievements</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Achievements — it shows you are capable for the position.</div>',unsafe_allow_html=True)

                if any(kw in resume_text for kw in ['CERTIFICATIONS', 'Certifications', 'Certification']):
                    resume_score = resume_score + 12
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added your Certifications</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Certifications — it shows your specialization.</div>',unsafe_allow_html=True)

                if any(kw in resume_text for kw in ['PROJECTS', 'PROJECT', 'Projects', 'Project']):
                    resume_score = resume_score + 19
                    st.markdown('<div class="tip-positive">✅ Awesome! You have added your Projects</div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="tip-negative">⚠️ Please add Projects — it shows relevant work experience.</div>',unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                st.markdown('<h3 class="gradient-text">📝 Resume Score</h3>', unsafe_allow_html=True)

                ### Score Bar
                resume_score = min(resume_score, 100)
                my_bar = st.progress(0)
                score = 0
                for percent_complete in range(resume_score):
                    score +=1
                    time.sleep(0.1)
                    my_bar.progress(percent_complete + 1)

                ### Score Display
                st.markdown(f'''
                <div class="glass-card">
                    <div class="score-container">
                        <div class="score-big">{score}/100</div>
                        <div class="score-label">Resume Writing Score</div>
                    </div>
                </div>
                ''', unsafe_allow_html=True)
                st.markdown('<div class="tip-negative" style="border-left-color: #4facfe; background: linear-gradient(135deg, rgba(79, 172, 254, 0.08), rgba(79, 172, 254, 0.02)); color: #8ed8ff;">ℹ️ This score is calculated based on the content sections present in your resume.</div>', unsafe_allow_html=True)

                # print(str(sec_token), str(ip_add), (host_name), (dev_user), (os_name_ver), (latlong), (city), (state), (country), (act_name), (act_mail), (act_mob), resume_data['name'], resume_data['email'], str(resume_score), timestamp, str(resume_data['no_of_pages']), reco_field, cand_level, str(resume_data['skills']), str(recommended_skills), str(rec_course), pdf_name)


                ### Getting Current Date and Time
                ts = time.time()
                cur_date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                cur_time = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                timestamp = str(cur_date+'_'+cur_time)


                ## Calling insert_data to add all the data into user_data                
                insert_data(str(sec_token), str(ip_add), (host_name), (dev_user), (os_name_ver), (latlong), (city), (state), (country), (act_name), (act_mail), (act_mob), resume_data['name'], resume_data['email'], str(resume_score), timestamp, str(resume_data['no_of_pages']), reco_field, cand_level, str(resume_data['skills']), str(recommended_skills), str(rec_course), pdf_name)

                ## On Successful Result 
                st.balloons()

            else:
                st.error('Something went wrong..')                


    ###### CODE FOR FEEDBACK SIDE ######
    elif choice == 'Feedback':   
        
        # timestamp 
        ts = time.time()
        cur_date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
        cur_time = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
        timestamp = str(cur_date+'_'+cur_time)

        st.markdown('<h2 class="gradient-text">💬 Share Your Feedback</h2>', unsafe_allow_html=True)
        st.markdown('<p style="color: #a0a0cc;">Help us improve! Your feedback means a lot.</p>', unsafe_allow_html=True)
        
        # Feedback Form
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        with st.form("my_form"):
            col1, col2 = st.columns(2)
            with col1:
                feed_name = st.text_input('Your Name')
            with col2:
                feed_email = st.text_input('Your Email')
            feed_score = st.slider('⭐ Rate Us From 1 - 5', 1, 5, 3)
            comments = st.text_input('💭 Comments or Suggestions')
            Timestamp = timestamp        
            submitted = st.form_submit_button("🚀 Submit Feedback")
            if submitted:
                ## Calling insertf_data to add dat into user feedback
                insertf_data(feed_name,feed_email,feed_score,comments,Timestamp)    
                ## Success Message 
                st.success("🎉 Thanks! Your feedback was recorded.") 
                ## On Successful Submit
                st.balloons()    
        st.markdown('</div>', unsafe_allow_html=True)

        # query to fetch data from user feedback table
        query = 'select * from user_feedback'        
        plotfeed_data = pd.read_sql(query, connection)                        

        # fetching feed_score from the query and getting the unique values and total value count 
        labels = plotfeed_data.feed_score.unique()
        values = plotfeed_data.feed_score.value_counts()

        # plotting pie chart for user ratings
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown('<h3 class="gradient-text">📊 Past User Ratings</h3>', unsafe_allow_html=True)
        fig = px.pie(values=values, names=labels, title="User Rating Distribution", 
                     color_discrete_sequence=['#667eea', '#764ba2', '#f093fb', '#43e97b', '#38f9d7'],
                     hole=0.4)
        fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                         font=dict(family='Inter', color='#c0c0ff'))
        st.plotly_chart(fig, use_container_width=True)

        #  Fetching Comment History
        cursor.execute('select feed_name, comments from user_feedback')
        plfeed_cmt_data = cursor.fetchall()

        st.markdown('<h3 class="gradient-text">💭 User Comments</h3>', unsafe_allow_html=True)
        dff = pd.DataFrame(plfeed_cmt_data, columns=['User', 'Comment'])
        st.dataframe(dff, use_container_width=True)

    
    ###### CODE FOR ABOUT PAGE ######
    elif choice == 'About':   

        st.markdown('<h1 class="gradient-text">🧠 About AI Resume Analyzer</h1>', unsafe_allow_html=True)
        
        st.markdown('''
        <div class="glass-card">
            <p style="color: #c0c0e0; font-size: 1.05rem; line-height: 1.7;">
                A powerful AI-driven tool that parses your resume using <b style="color: #f093fb;">Natural Language Processing</b>, 
                identifies key skills, clusters them into career sectors, and delivers personalized 
                <b style="color: #667eea;">recommendations</b>, <b style="color: #43e97b;">predictions</b>, and 
                <b style="color: #4facfe;">analytics</b> to help you land your dream job.
            </p>
        </div>
        ''', unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown('<h3 class="gradient-text">🚀 How It Works</h3>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown('''
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📄</div>
                <h4 style="color: #667eea !important;">Upload</h4>
                <p style="color: #a0a0cc; font-size: 0.9rem;">Upload your resume in PDF format and fill in your basic details.</p>
            </div>
            ''', unsafe_allow_html=True)
        with col2:
            st.markdown('''
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔍</div>
                <h4 style="color: #764ba2 !important;">Analyze</h4>
                <p style="color: #a0a0cc; font-size: 0.9rem;">Our AI scans your resume, extracts skills, and identifies your career field.</p>
            </div>
            ''', unsafe_allow_html=True)
        with col3:
            st.markdown('''
            <div class="glass-card" style="text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">💡</div>
                <h4 style="color: #f093fb !important;">Improve</h4>
                <p style="color: #a0a0cc; font-size: 0.9rem;">Get skill recommendations, course suggestions, and a resume score with tips.</p>
            </div>
            ''', unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown('''
        <div style="text-align: center; padding: 2rem 0;">
            <p style="color: #8080aa; font-size: 0.95rem;">
                Built with 🤍 by <strong style="color: #c0c0ff;">Uddipan Das</strong>
            </p>
        </div>
        ''', unsafe_allow_html=True)


    ###### CODE FOR ADMIN SIDE (ADMIN) ######
    else:
        st.markdown('<h2 class="gradient-text">🔐 Admin Dashboard</h2>', unsafe_allow_html=True)

        #  Admin Login
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            ad_user = st.text_input("Username")
        with col2:
            ad_password = st.text_input("Password", type='password')
        st.markdown('</div>', unsafe_allow_html=True)

        if st.button('🔓 Login'):
            
            ## Credentials (WARNING: hardcoded — move to environment variables for production)
            if ad_user == 'admin' and ad_password == 'admin@resume-analyzer':

                # Helper for consistent chart styling
                dark_layout = dict(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Inter', color='#c0c0ff')
                )
                chart_colors = ['#667eea', '#764ba2', '#f093fb', '#43e97b', '#38f9d7', '#4facfe', '#ff6b6b', '#ffd93d']
                
                ### Fetch miscellaneous data from user_data(table) and convert it into dataframe
                cursor.execute('''SELECT ID, ip_add, resume_score, convert(Predicted_Field using utf8), convert(User_level using utf8), city, state, country from user_data''')
                datanalys = cursor.fetchall()
                plot_data = pd.DataFrame(datanalys, columns=['Idt', 'IP_add', 'resume_score', 'Predicted_Field', 'User_Level', 'City', 'State', 'Country'])
                
                ### Total Users Count with a Welcome Message
                values = plot_data.Idt.count()
                st.markdown(f'''
                <div class="glass-card" style="text-align: center;">
                    <h3 style="color: #e0e0ff !important;">Welcome back, Uddipan! 👋</h3>
                    <div class="score-big" style="font-size: 3rem;">{values}</div>
                    <div class="score-label">Total Users Analyzed</div>
                </div>
                ''', unsafe_allow_html=True)
                
                ### Fetch user data from user_data(table) and convert it into dataframe
                cursor.execute('''SELECT ID, sec_token, ip_add, act_name, act_mail, act_mob, convert(Predicted_Field using utf8), Timestamp, Name, Email_ID, resume_score, Page_no, pdf_name, convert(User_level using utf8), convert(Actual_skills using utf8), convert(Recommended_skills using utf8), convert(Recommended_courses using utf8), city, state, country, latlong, os_name_ver, host_name, dev_user from user_data''')
                data = cursor.fetchall()                

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                st.markdown('<h3 class="gradient-text">📋 User Data</h3>', unsafe_allow_html=True)
                df = pd.DataFrame(data, columns=['ID', 'Token', 'IP Address', 'Name', 'Mail', 'Mobile Number', 'Predicted Field', 'Timestamp',
                                                 'Predicted Name', 'Predicted Mail', 'Resume Score', 'Total Page',  'File Name',   
                                                 'User Level', 'Actual Skills', 'Recommended Skills', 'Recommended Course',
                                                 'City', 'State', 'Country', 'Lat Long', 'Server OS', 'Server Name', 'Server User',])
                
                ### Viewing the dataframe
                st.dataframe(df, use_container_width=True)
                
                ### Downloading Report of user_data in csv file
                st.markdown(get_csv_download_link(df,'User_Data.csv','📥 Download Report'), unsafe_allow_html=True)

                ### Fetch feedback data from user_feedback(table) and convert it into dataframe
                cursor.execute('''SELECT * from user_feedback''')
                data = cursor.fetchall()

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                st.markdown('<h3 class="gradient-text">💬 User Feedback Data</h3>', unsafe_allow_html=True)
                df = pd.DataFrame(data, columns=['ID', 'Name', 'Email', 'Feedback Score', 'Comments', 'Timestamp'])
                st.dataframe(df, use_container_width=True)

                ### query to fetch data from user_feedback(table)
                query = 'select * from user_feedback'
                plotfeed_data = pd.read_sql(query, connection)                        

                ### Analyzing All the Data's in pie charts
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                st.markdown('<h3 class="gradient-text">📊 Analytics Dashboard</h3>', unsafe_allow_html=True)

                # fetching feed_score from the query and getting the unique values and total value count 
                labels = plotfeed_data.feed_score.unique()
                values = plotfeed_data.feed_score.value_counts()
                
                # Charts in 2-column layout
                chart_col1, chart_col2 = st.columns(2)
                
                with chart_col1:
                    # Pie chart for user ratings
                    fig = px.pie(values=values, names=labels, title="⭐ User Ratings", color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                # fetching Predicted_Field from the query and getting the unique values and total value count                 
                labels = plot_data.Predicted_Field.unique()
                values = plot_data.Predicted_Field.value_counts()

                with chart_col2:
                    # Pie chart for predicted field recommendations
                    fig = px.pie(values=values, names=labels, title='🎯 Predicted Fields', color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                chart_col3, chart_col4 = st.columns(2)

                # fetching User_Level from the query and getting the unique values and total value count                 
                labels = plot_data.User_Level.unique()
                values = plot_data.User_Level.value_counts()

                with chart_col3:
                    # Pie chart for User's Experienced Level
                    fig = px.pie(values=values, names=labels, title="👨‍💻 Experience Levels", color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                # fetching resume_score from the query and getting the unique values and total value count                 
                labels = plot_data.resume_score.unique()                
                values = plot_data.resume_score.value_counts()

                with chart_col4:
                    # Pie chart for Resume Score
                    fig = px.pie(values=values, names=labels, title='📝 Resume Scores', color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                chart_col5, chart_col6 = st.columns(2)

                # fetching IP_add from the query and getting the unique values and total value count 
                labels = plot_data.IP_add.unique()
                values = plot_data.IP_add.value_counts()

                with chart_col5:
                    # Pie chart for Users
                    fig = px.pie(values=values, names=labels, title='👥 Usage by IP', color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                # fetching City from the query and getting the unique values and total value count 
                labels = plot_data.City.unique()
                values = plot_data.City.value_counts()

                with chart_col6:
                    # Pie chart for City
                    fig = px.pie(values=values, names=labels, title='🌆 Usage by City', color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                chart_col7, chart_col8 = st.columns(2)

                # fetching State from the query and getting the unique values and total value count 
                labels = plot_data.State.unique()
                values = plot_data.State.value_counts()

                with chart_col7:
                    # Pie chart for State
                    fig = px.pie(values=values, names=labels, title='🚉 Usage by State', color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

                # fetching Country from the query and getting the unique values and total value count 
                labels = plot_data.Country.unique()
                values = plot_data.Country.value_counts()

                with chart_col8:
                    # Pie chart for Country
                    fig = px.pie(values=values, names=labels, title='🌏 Usage by Country', color_discrete_sequence=chart_colors, hole=0.4)
                    fig.update_layout(**dark_layout)
                    st.plotly_chart(fig, use_container_width=True)

            ## For Wrong Credentials
            else:
                st.error("❌ Wrong Username or Password")

# Calling the main (run()) function to make the whole process run
run()
