import streamlit as st
import pyodbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from model import recommend, get_skill_gaps

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="CareerPath Oracle",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }
    .main-header h1 { font-size: 2.8rem; font-weight: 700; margin: 0; letter-spacing: -1px; }
    .main-header p  { font-size: 1.1rem; opacity: 0.75; margin-top: 0.5rem; }

    .metric-card {
        background: white;
        border: 1px solid #e8eaed;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .metric-card .metric-value { font-size: 2rem; font-weight: 700; color: #1a1a2e; }
    .metric-card .metric-label { font-size: 0.8rem; color: #6b7280; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 4px; }

    .career-card {
        background: white;
        border: 1px solid #e8eaed;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        transition: all 0.2s;
    }
    .career-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.12); border-color: #4f46e5; }
    .career-card .score-badge {
        display: inline-block;
        background: #4f46e5;
        color: white;
        font-size: 0.85rem;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 20px;
    }
    .career-card .career-title { font-size: 1.1rem; font-weight: 600; color: #1a1a2e; }
    .career-card .career-field { font-size: 0.8rem; color: #6b7280; }

    .gap-badge {
        display: inline-block;
        background: #fef3c7;
        color: #92400e;
        font-size: 0.78rem;
        font-weight: 500;
        padding: 3px 10px;
        border-radius: 20px;
        margin: 3px;
    }
    .gap-badge.high { background: #fee2e2; color: #991b1b; }
    .gap-badge.medium { background: #fef3c7; color: #92400e; }

    .stButton > button {
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s;
    }
    .stButton > button:hover { background: #4338ca; transform: translateY(-1px); }

    section[data-testid="stSidebar"] {
        background: #1a1a2e !important;
        color: white !important;
    }
    section[data-testid="stSidebar"] .css-17lntkn { color: white !important; }
    section[data-testid="stSidebar"] label { color: #d1d5db !important; }
</style>
""", unsafe_allow_html=True)

# =========================
# DATABASE CONNECTION
# =========================
@st.cache_resource
def get_connection():
    return pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=DESKTOP-G4N5BH3\\SQLEXPRESS;'
        'DATABASE=CareerPathOracle;'
        'Trusted_Connection=yes;'
    )

conn   = get_connection()
cursor = conn.cursor()

# =========================
# SESSION STATE
# =========================
if "user_id"   not in st.session_state: st.session_state.user_id   = None
if "user_name" not in st.session_state: st.session_state.user_name = ""

# =========================
# HEADER
# =========================
st.markdown("""
<div class="main-header">
    <h1>🎓 CareerPath Oracle</h1>
    <p>AI-powered career recommendations tailored to your unique profile</p>
</div>
""", unsafe_allow_html=True)

# =========================
# SIDEBAR AUTH
# =========================
with st.sidebar:
    st.markdown("## 👤 Account")

    if st.session_state.user_id:
        st.success(f"Welcome, {st.session_state.user_name}!")
        if st.button("🚪 Logout"):
            st.session_state.user_id   = None
            st.session_state.user_name = ""
            st.rerun()
        st.markdown("---")
        page = st.radio("📂 Navigate", [
            "🏠 Dashboard",
            "⚡ Skills",
            "💡 Interests",
            "🤖 AI Recommendation",
            "📊 Analytics",
            "📋 My Profile",
        ])
    else:
        auth_tab = st.radio("", ["Login", "Register"])

        if auth_tab == "Login":
            email    = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                cursor.execute("""
                    SELECT student_id, name FROM Students
                    WHERE email=? AND password=?
                """, (email, password))
                user = cursor.fetchone()
                if user:
                    st.session_state.user_id   = user[0]
                    st.session_state.user_name = user[1]
                    st.success("Login Successful!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")

        else:  # Register
            name     = st.text_input("Full Name")
            email    = st.text_input("Email")
            password = st.text_input("Password", type="password")
            age      = st.number_input("Age", min_value=15, max_value=60, value=20)
            gender   = st.selectbox("Gender", ["Male", "Female", "Other", "Prefer not to say"])
            cgpa     = st.number_input("Academic %", 0.0, 100.0, value=75.0)
            edu      = st.selectbox("Education Level", ["Matric", "Intermediate", "Bachelor", "Master", "PhD"])
            city     = st.text_input("City")

            if st.button("Create Account"):
                try:
                    cursor.execute("""
                        INSERT INTO Students (name, email, password, age, gender,
                            academic_percentage, education_level, city)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (name, email, password, age, gender, cgpa, edu, city))
                    conn.commit()
                    st.success("Account created! Please login.")
                except Exception as e:
                    st.error("Email already exists or error occurred.")

# =========================
# NOT LOGGED IN
# =========================
if not st.session_state.user_id:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">🎯</div>
            <div class="metric-label">AI-Powered Matching</div>
            <p style="font-size:0.85rem; color:#6b7280; margin-top:8px;">Cosine similarity + interest scoring + academic eligibility</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">📈</div>
            <div class="metric-label">Skill Gap Analysis</div>
            <p style="font-size:0.85rem; color:#6b7280; margin-top:8px;">See exactly what skills you need for each career</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">📊</div>
            <div class="metric-label">Analytics Dashboard</div>
            <p style="font-size:0.85rem; color:#6b7280; margin-top:8px;">Visual insights into your profile and career matches</p>
        </div>
        """, unsafe_allow_html=True)
    st.info("👈 Please login or register to get started.")
    st.stop()

# =========================
# DASHBOARD
# =========================
student_id = st.session_state.user_id

if page == "🏠 Dashboard":
    student_df = pd.read_sql(f"SELECT * FROM Students WHERE student_id = {student_id}", conn)
    s = student_df.iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    skill_count    = pd.read_sql(f"SELECT COUNT(*) as c FROM Student_Skills WHERE student_id={student_id}", conn).iloc[0]['c']
    interest_count = pd.read_sql(f"SELECT COUNT(*) as c FROM Student_Interests WHERE student_id={student_id}", conn).iloc[0]['c']
    rec_count      = pd.read_sql(f"SELECT COUNT(*) as c FROM Recommendations WHERE student_id={student_id}", conn).iloc[0]['c']

    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{s["academic_percentage"]:.0f}%</div><div class="metric-label">Academic Score</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{skill_count}</div><div class="metric-label">Skills Added</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{interest_count}</div><div class="metric-label">Interests</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{rec_count}</div><div class="metric-label">Recommendations</div></div>', unsafe_allow_html=True)

    st.markdown("### 🏆 Top Career Matches")
    recs = pd.read_sql(f"""
        SELECT c.career_name, c.career_field, c.demand_level, c.salary_range,
               r.match_score
        FROM Recommendations r
        JOIN Careers c ON r.career_id = c.career_id
        WHERE r.student_id = {student_id}
        ORDER BY r.match_score DESC
    """, conn)

    if recs.empty:
        st.info("No recommendations yet — go to 🤖 AI Recommendation to generate them!")
    else:
        for _, row in recs.head(5).iterrows():
            color = "#10b981" if row['match_score'] >= 70 else ("#f59e0b" if row['match_score'] >= 40 else "#ef4444")
            st.markdown(f"""
            <div class="career-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <div class="career-title">{row['career_name']}</div>
                        <div class="career-field">📂 {row['career_field']} &nbsp;|&nbsp; 🔥 Demand: {row['demand_level']} &nbsp;|&nbsp; 💰 {row['salary_range']} PKR</div>
                    </div>
                    <div class="score-badge" style="background:{color};">{row['match_score']:.1f}%</div>
                </div>
                <div style="background:#f3f4f6; border-radius:8px; height:6px; margin-top:12px;">
                    <div style="background:{color}; width:{min(row['match_score'], 100):.0f}%; height:6px; border-radius:8px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# =========================
# SKILLS PAGE
# =========================
elif page == "⚡ Skills":
    st.markdown("### ⚡ Manage Your Skills")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("#### Add a New Skill")
        skills_df = pd.read_sql("SELECT * FROM Skills ORDER BY skill_name", conn)
        selected_skill = st.selectbox("Select Skill", skills_df['skill_name'])
        level = st.select_slider("Proficiency Level", options=["Beginner", "Intermediate", "Advanced"])
        exp   = st.number_input("Years of Experience", min_value=0, max_value=20, value=0)

        if st.button("➕ Add Skill"):
            try:
                skill_id = int(skills_df[skills_df['skill_name'] == selected_skill]['skill_id'].values[0])
                cursor.execute("""
                    INSERT INTO Student_Skills (student_id, skill_id, proficiency_level, experience_years)
                    VALUES (?, ?, ?, ?)
                """, (student_id, skill_id, level, exp))
                conn.commit()
                st.success(f"✅ {selected_skill} added!")
                st.rerun()
            except Exception:
                st.warning("This skill is already in your profile!")

    with col2:
        st.markdown("#### Your Current Skills")
        my_skills = pd.read_sql(f"""
            SELECT s.skill_name, ss.proficiency_level, ss.experience_years
            FROM Student_Skills ss JOIN Skills s ON ss.skill_id = s.skill_id
            WHERE ss.student_id = {student_id}
            ORDER BY ss.proficiency_level DESC
        """, conn)

        if my_skills.empty:
            st.info("No skills added yet.")
        else:
            level_colors = {"Advanced": "🟢", "Intermediate": "🟡", "Beginner": "🔴"}
            for _, row in my_skills.iterrows():
                icon = level_colors.get(row['proficiency_level'], "⚪")
                st.markdown(f"{icon} **{row['skill_name']}** — {row['proficiency_level']} ({row['experience_years']} yrs)")

# =========================
# INTERESTS PAGE
# =========================
elif page == "💡 Interests":
    st.markdown("### 💡 Manage Your Interests")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("#### Add an Interest")
        interests_df = pd.read_sql("SELECT * FROM Interests ORDER BY interest_name", conn)
        selected_int = st.selectbox("Select Interest", interests_df['interest_name'])

        if st.button("➕ Add Interest"):
            try:
                int_id = int(interests_df[interests_df['interest_name'] == selected_int]['interest_id'].values[0])
                cursor.execute("""
                    INSERT INTO Student_Interests (student_id, interest_id)
                    VALUES (?, ?)
                """, (student_id, int_id))
                conn.commit()
                st.success(f"✅ {selected_int} added!")
                st.rerun()
            except Exception:
                st.warning("Interest already added!")

    with col2:
        st.markdown("#### Your Interests")
        my_interests = pd.read_sql(f"""
            SELECT i.interest_name, i.interest_category
            FROM Student_Interests si JOIN Interests i ON si.interest_id = i.interest_id
            WHERE si.student_id = {student_id}
        """, conn)

        if my_interests.empty:
            st.info("No interests added yet.")
        else:
            for _, row in my_interests.iterrows():
                st.markdown(f"🌟 **{row['interest_name']}** — {row['interest_category']}")

# =========================
# AI RECOMMENDATION
# =========================
elif page == "🤖 AI Recommendation":
    st.markdown("### 🤖 AI-Powered Career Recommendations")
    st.markdown("Our engine combines **skill matching (55%)**, **interest alignment (30%)**, and **academic eligibility (15%)** to rank careers for you.")

    if st.button("🚀 Generate Recommendations"):
        with st.spinner("Running AI analysis..."):
            results = recommend(student_id)

        if not results:
            st.warning("Please add skills and interests first!")
        else:
            cursor.execute("DELETE FROM Recommendations WHERE student_id=?", (student_id,))
            conn.commit()

            for r in results:
                score = min(r['final_score'], 100.0)
                cursor.execute("""
                    INSERT INTO Recommendations (student_id, career_id, match_score, status)
                    VALUES (?, ?, ?, 'AI Recommended')
                """, (student_id, r['career_id'], score))
            conn.commit()

            st.success(f"✅ Generated {len(results)} career recommendations!")
            st.markdown("---")

            for i, r in enumerate(results):
                score = r['final_score']
                color = "#10b981" if score >= 70 else ("#f59e0b" if score >= 40 else "#ef4444")

                with st.expander(f"#{i+1} {r['career_name']} — {score:.1f}% Match", expanded=(i < 3)):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Skill Match", f"{r['skill_score']:.1f}%")
                    with col2:
                        st.metric("Interest Match", f"{r['interest_score']:.1f}%")
                    with col3:
                        st.metric("Academic Score", f"{r['acad_score']:.1f}%")

                    # Skill Gap Analysis
                    gaps = get_skill_gaps(student_id, r['career_id'])
                    if gaps:
                        st.markdown("**🔍 Skills you're missing for this career:**")
                        gap_html = ""
                        for g in gaps:
                            css_class = "high" if g['importance_level'] == "High" else "medium"
                            gap_html += f'<span class="gap-badge {css_class}">{g["skill_name"]} ({g["importance_level"]})</span>'
                        st.markdown(gap_html, unsafe_allow_html=True)
                    else:
                        st.success("✅ You have all required skills for this career!")

# =========================
# ANALYTICS
# =========================
elif page == "📊 Analytics":
    st.markdown("### 📊 Your Career Analytics")

    recs = pd.read_sql(f"""
        SELECT c.career_name, c.career_field, r.match_score
        FROM Recommendations r
        JOIN Careers c ON r.career_id = c.career_id
        WHERE r.student_id = {student_id}
        ORDER BY r.match_score DESC
    """, conn)

    my_skills = pd.read_sql(f"""
        SELECT s.skill_category, COUNT(*) as count
        FROM Student_Skills ss JOIN Skills s ON ss.skill_id = s.skill_id
        WHERE ss.student_id = {student_id}
        GROUP BY s.skill_category
    """, conn)

    col1, col2 = st.columns(2)

    with col1:
        if not recs.empty:
            fig = px.bar(
                recs.head(10),
                x='match_score', y='career_name',
                orientation='h',
                color='match_score',
                color_continuous_scale='Viridis',
                title="Top Career Match Scores",
                labels={'match_score': 'Match Score (%)', 'career_name': 'Career'}
            )
            fig.update_layout(height=400, showlegend=False, yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Generate recommendations first.")

    with col2:
        if not my_skills.empty:
            fig2 = px.pie(
                my_skills, names='skill_category', values='count',
                title="Your Skills by Category",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Add skills to see your skill breakdown.")

    if not recs.empty:
        st.markdown("#### Career Field Distribution")
        field_counts = recs.groupby('career_field')['match_score'].mean().reset_index()
        fig3 = px.bar(
            field_counts, x='career_field', y='match_score',
            color='career_field',
            title="Average Match Score by Career Field",
            labels={'match_score': 'Avg Match Score (%)', 'career_field': 'Field'}
        )
        fig3.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig3, use_container_width=True)

# =========================
# MY PROFILE
# =========================
elif page == "📋 My Profile":
    st.markdown("### 📋 My Profile")

    student_df = pd.read_sql(f"SELECT * FROM Students WHERE student_id = {student_id}", conn)
    s = student_df.iloc[0]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Personal Information")
        st.write(f"**Name:** {s['name']}")
        st.write(f"**Email:** {s['email']}")
        st.write(f"**Age:** {s['age']}")
        st.write(f"**Gender:** {s['gender']}")
        st.write(f"**City:** {s['city']}")
        st.write(f"**Education:** {s['education_level']}")
        st.write(f"**Academic %:** {s['academic_percentage']}")

    with col2:
        st.markdown("#### Update Academic Info")
        new_pct = st.number_input("Academic Percentage", 0.0, 100.0, float(s['academic_percentage']))
        new_edu = st.selectbox("Education Level", ["Matric", "Intermediate", "Bachelor", "Master", "PhD"],
                               index=["Matric", "Intermediate", "Bachelor", "Master", "PhD"].index(s['education_level']) if s['education_level'] in ["Matric", "Intermediate", "Bachelor", "Master", "PhD"] else 0)
        new_city = st.text_input("City", s['city'] or "")

        if st.button("💾 Save Changes"):
            cursor.execute("""
                UPDATE Students
                SET academic_percentage=?, education_level=?, city=?
                WHERE student_id=?
            """, (new_pct, new_edu, new_city, student_id))
            conn.commit()
            st.success("Profile updated!")
