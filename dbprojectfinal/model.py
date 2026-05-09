import pyodbc
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# =========================
# DB CONNECTION
# =========================
def get_connection():
    return pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=DESKTOP-G4N5BH3\\SQLEXPRESS;'
        'DATABASE=CareerPathOracle;'
        'Trusted_Connection=yes;'
    )

# =========================
# LOAD DATA
# =========================
def load_data(conn):
    skills       = pd.read_sql("SELECT * FROM Skills", conn)
    careers      = pd.read_sql("SELECT * FROM Careers", conn)
    career_skills= pd.read_sql("SELECT * FROM Career_Skills", conn)
    interests    = pd.read_sql("SELECT * FROM Interests", conn)
    career_ints  = pd.read_sql("SELECT * FROM Career_Interests", conn)
    return skills, careers, career_skills, interests, career_ints

# =========================
# IMPORTANCE WEIGHTS
# =========================
IMPORTANCE_WEIGHTS = {
    'High'  : 3.0,
    'Medium': 1.5,
    'Low'   : 0.5,
}

PROFICIENCY_WEIGHTS = {
    'Advanced'    : 1.0,
    'Intermediate': 0.65,
    'Beginner'    : 0.3,
}

# =========================
# BUILD WEIGHTED CAREER MATRIX
# =========================
def build_career_matrix(skills, careers, career_skills):
    skill_list = skills['skill_id'].tolist()
    matrix = []

    for _, career in careers.iterrows():
        vector = [0.0] * len(skill_list)
        cs = career_skills[career_skills['career_id'] == career['career_id']]
        for _, row in cs.iterrows():
            if row['skill_id'] in skill_list:
                idx = skill_list.index(row['skill_id'])
                vector[idx] = IMPORTANCE_WEIGHTS.get(row['importance_level'], 1.0)
        matrix.append(vector)

    return pd.DataFrame(matrix, index=careers['career_id'])

# =========================
# BUILD STUDENT VECTOR (weighted by proficiency)
# =========================
def get_student_vector(student_id, skills, conn):
    student_skills = pd.read_sql(f"""
        SELECT skill_id, proficiency_level
        FROM Student_Skills
        WHERE student_id = {student_id}
    """, conn)

    skill_list = skills['skill_id'].tolist()
    vector = [0.0] * len(skill_list)

    for _, row in student_skills.iterrows():
        if row['skill_id'] in skill_list:
            idx = skill_list.index(row['skill_id'])
            vector[idx] = PROFICIENCY_WEIGHTS.get(row['proficiency_level'], 0.5)

    return vector

# =========================
# INTEREST SCORE
# =========================
def get_interest_score(student_id, careers, career_ints, conn):
    student_ints = pd.read_sql(f"""
        SELECT interest_id FROM Student_Interests
        WHERE student_id = {student_id}
    """, conn)
    student_set = set(student_ints['interest_id'].tolist())

    scores = {}
    for _, career in careers.iterrows():
        cid = career['career_id']
        ci  = set(career_ints[career_ints['career_id'] == cid]['interest_id'].tolist())
        if ci:
            scores[cid] = len(student_set & ci) / len(ci)
        else:
            scores[cid] = 0.0
    return scores

# =========================
# ACADEMIC ELIGIBILITY CHECK
# =========================
def get_academic_percentage(student_id, conn):
    row = pd.read_sql(f"""
        SELECT academic_percentage FROM Students
        WHERE student_id = {student_id}
    """, conn)
    if row.empty:
        return 0.0
    return float(row.iloc[0]['academic_percentage'])

# =========================
# MAIN RECOMMEND FUNCTION
# =========================
def recommend(student_id, top_n=10):
    conn = get_connection()

    skills, careers, career_skills, interests, career_ints = load_data(conn)

    career_matrix  = build_career_matrix(skills, careers, career_skills)
    student_vector = get_student_vector(student_id, skills, conn)
    interest_scores= get_interest_score(student_id, careers, career_ints, conn)
    academic_pct   = get_academic_percentage(student_id, conn)

    # Cosine similarity for skill match
    if sum(student_vector) == 0:
        skill_similarities = [0.0] * len(careers)
    else:
        skill_similarities = cosine_similarity([student_vector], career_matrix)[0]

    results = []
    for i, (_, career) in enumerate(careers.iterrows()):
        cid  = career['career_id']
        name = career['career_name']

        skill_score    = float(skill_similarities[i]) * 100
        interest_score = interest_scores.get(cid, 0.0) * 100
        min_acad       = career.get('minimum_academic_percentage', 0) or 0

        # Academic eligibility penalty
        acad_score = 100.0
        if academic_pct < min_acad:
            gap = min_acad - academic_pct
            acad_score = max(0, 100 - gap * 2)

        # Weighted composite score
        final_score = (skill_score * 0.55) + (interest_score * 0.30) + (acad_score * 0.15)
        final_score = min(final_score, 100.0)

        results.append({
            'career_id'     : cid,
            'career_name'   : name,
            'final_score'   : round(final_score, 2),
            'skill_score'   : round(skill_score, 2),
            'interest_score': round(interest_score, 2),
            'acad_score'    : round(acad_score, 2),
        })

    results.sort(key=lambda x: x['final_score'], reverse=True)
    conn.close()
    return results[:top_n]


# =========================
# SKILL GAP ANALYSIS
# =========================
def get_skill_gaps(student_id, career_id):
    conn = get_connection()

    student_skills = pd.read_sql(f"""
        SELECT skill_id FROM Student_Skills WHERE student_id = {student_id}
    """, conn)
    student_set = set(student_skills['skill_id'].tolist())

    career_skills_needed = pd.read_sql(f"""
        SELECT cs.skill_id, s.skill_name, cs.importance_level
        FROM Career_Skills cs
        JOIN Skills s ON cs.skill_id = s.skill_id
        WHERE cs.career_id = {career_id}
    """, conn)

    gaps = []
    for _, row in career_skills_needed.iterrows():
        if row['skill_id'] not in student_set:
            gaps.append({
                'skill_name'      : row['skill_name'],
                'importance_level': row['importance_level'],
            })

    conn.close()
    return gaps
