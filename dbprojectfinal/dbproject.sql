
-- CareerPath Oracle —


CREATE DATABASE CareerPathOracle;

USE CareerPathOracle;

-- CORE TABLES


CREATE TABLE Students (
    student_id           INT PRIMARY KEY IDENTITY(1,1),
    name                 VARCHAR(100) NOT NULL,
    email                VARCHAR(100) UNIQUE NOT NULL,
    password             VARCHAR(255) NOT NULL,   -- store hashed in production
    age                  INT CHECK (age >= 15),
    gender               VARCHAR(20),
    academic_percentage  FLOAT CHECK (academic_percentage BETWEEN 0 AND 100),
    education_level      VARCHAR(50),
    city                 VARCHAR(50),
    profile_complete     BIT DEFAULT 0,
    registration_date    DATETIME DEFAULT GETDATE()
);

CREATE TABLE Skills (
    skill_id          INT PRIMARY KEY IDENTITY(1,1),
    skill_name        VARCHAR(100) UNIQUE NOT NULL,
    skill_category    VARCHAR(50),
    skill_description TEXT
);

CREATE TABLE Interests (
    interest_id       INT PRIMARY KEY IDENTITY(1,1),
    interest_name     VARCHAR(100) UNIQUE NOT NULL,
    interest_category VARCHAR(50)
);

CREATE TABLE Careers (
    career_id                   INT PRIMARY KEY IDENTITY(1,1),
    career_name                 VARCHAR(100) UNIQUE NOT NULL,
    career_field                VARCHAR(100),
    description                 TEXT,
    minimum_academic_percentage FLOAT,
    salary_range                VARCHAR(50),
    demand_level                VARCHAR(20) CHECK (demand_level IN ('Low','Medium','High','Very High'))
);

-- =============================================
-- RELATION TABLES
-- =============================================

CREATE TABLE Student_Skills (
    id                INT PRIMARY KEY IDENTITY(1,1),
    student_id        INT,
    skill_id          INT,
    proficiency_level VARCHAR(20) CHECK (proficiency_level IN ('Beginner','Intermediate','Advanced')),
    experience_years  INT DEFAULT 0,
    CONSTRAINT uq_student_skill UNIQUE (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)   REFERENCES Skills(skill_id)   ON DELETE CASCADE
);

CREATE TABLE Student_Interests (
    id          INT PRIMARY KEY IDENTITY(1,1),
    student_id  INT,
    interest_id INT,
    CONSTRAINT uq_student_interest UNIQUE (student_id, interest_id),
    FOREIGN KEY (student_id)  REFERENCES Students(student_id)  ON DELETE CASCADE,
    FOREIGN KEY (interest_id) REFERENCES Interests(interest_id) ON DELETE CASCADE
);

CREATE TABLE Career_Skills (
    id               INT PRIMARY KEY IDENTITY(1,1),
    career_id        INT,
    skill_id         INT,
    importance_level VARCHAR(20) CHECK (importance_level IN ('Low','Medium','High')),
    CONSTRAINT uq_career_skill UNIQUE (career_id, skill_id),
    FOREIGN KEY (career_id) REFERENCES Careers(career_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)  REFERENCES Skills(skill_id)  ON DELETE CASCADE
);

CREATE TABLE Career_Interests (
    id          INT PRIMARY KEY IDENTITY(1,1),
    career_id   INT,
    interest_id INT,
    CONSTRAINT uq_career_interest UNIQUE (career_id, interest_id),
    FOREIGN KEY (career_id)   REFERENCES Careers(career_id)    ON DELETE CASCADE,
    FOREIGN KEY (interest_id) REFERENCES Interests(interest_id) ON DELETE CASCADE
);

-- =============================================
-- SYSTEM TABLES
-- =============================================

CREATE TABLE Recommendations (
    recommendation_id   INT PRIMARY KEY IDENTITY(1,1),
    student_id          INT,
    career_id           INT,
    match_score         FLOAT CHECK (match_score BETWEEN 0 AND 100),
    recommendation_date DATETIME DEFAULT GETDATE(),
    status              VARCHAR(30),
    FOREIGN KEY (student_id) REFERENCES Students(student_id),
    FOREIGN KEY (career_id)  REFERENCES Careers(career_id)
);

CREATE TABLE Learning_Progress (
    progress_id  INT PRIMARY KEY IDENTITY(1,1),
    student_id   INT,
    skill_id     INT,
    progress_level INT CHECK (progress_level BETWEEN 0 AND 100),
    last_updated DATETIME DEFAULT GETDATE(),
    CONSTRAINT uq_progress UNIQUE (student_id, skill_id),
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)   REFERENCES Skills(skill_id)   ON DELETE CASCADE
);

CREATE TABLE Assessments (
    assessment_id   INT PRIMARY KEY IDENTITY(1,1),
    student_id      INT,
    skill_id        INT,
    score           FLOAT CHECK (score BETWEEN 0 AND 100),
    assessment_date DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id)   REFERENCES Skills(skill_id)   ON DELETE CASCADE
);

CREATE TABLE Reports (
    report_id      INT PRIMARY KEY IDENTITY(1,1),
    student_id     INT,
    report_type    VARCHAR(50),
    generated_date DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE
);

CREATE TABLE Report_Details (
    detail_id   INT PRIMARY KEY IDENTITY(1,1),
    report_id   INT,
    description VARCHAR(255),
    value       FLOAT,
    FOREIGN KEY (report_id) REFERENCES Reports(report_id) ON DELETE CASCADE
);

-- NEW: Audit log for recommendations
CREATE TABLE Recommendation_Audit (
    audit_id        INT PRIMARY KEY IDENTITY(1,1),
    student_id      INT,
    career_id       INT,
    old_score       FLOAT,
    new_score       FLOAT,
    changed_at      DATETIME DEFAULT GETDATE()
);



-- SEED: SKILLS (25 skills)

INSERT INTO Skills (skill_name, skill_category) VALUES
('Python',          'Technical'),
('SQL',             'Technical'),
('Machine Learning','Technical'),
('Data Analysis',   'Technical'),
('Statistics',      'Technical'),
('Deep Learning',   'Technical'),
('NLP',             'Technical'),
('Java',            'Technical'),
('C++',             'Technical'),
('Web Development', 'Technical'),
('HTML/CSS',        'Technical'),
('JavaScript',      'Technical'),
('React',           'Technical'),
('UI Design',       'Technical'),
('UX Research',     'Technical'),
('Cyber Security',  'Technical'),
('Networking',      'Technical'),
('Cloud Computing', 'Technical'),
('DevOps',          'Technical'),
('Git',             'Technical'),
('Problem Solving', 'Soft Skill'),
('Communication',   'Soft Skill'),
('Critical Thinking','Soft Skill'),
('Teamwork',        'Soft Skill'),
('Time Management', 'Soft Skill');

-- SEED: INTERESTS

INSERT INTO Interests (interest_name, interest_category) VALUES
('Technology',    'Field'),
('Business',      'Field'),
('Design',        'Field'),
('Data Science',  'Field'),
('Security',      'Field'),
('Cloud',         'Field'),
('Web',           'Field'),
('AI',            'Field'),
('Mobile Apps',   'Field'),
('Management',    'Field');

-- SEED: CAREERS (14 careers)

INSERT INTO Careers (career_name, career_field, description, minimum_academic_percentage, salary_range, demand_level) VALUES
('Data Scientist',           'IT',      'Analyze data and build predictive models',     80, '150000-300000', 'Very High'),
('Software Engineer',        'IT',      'Design and build software systems',            70, '100000-250000', 'Very High'),
('UI/UX Designer',           'Design',  'Design beautiful, usable interfaces',          65, '80000-180000',  'High'),
('AI Engineer',              'IT',      'Build and deploy AI/ML systems',               85, '200000-400000', 'Very High'),
('Data Analyst',             'IT',      'Analyze and visualize business data',          70, '90000-200000',  'High'),
('Cyber Security Expert',    'IT',      'Protect systems from digital threats',         75, '120000-250000', 'High'),
('Web Developer',            'IT',      'Build web applications and sites',             65, '80000-200000',  'High'),
('Frontend Developer',       'IT',      'Build user-facing web interfaces',             65, '80000-180000',  'High'),
('Backend Developer',        'IT',      'Build server-side systems and APIs',           70, '100000-220000', 'High'),
('Cloud Engineer',           'IT',      'Design and manage cloud infrastructure',       75, '130000-280000', 'Very High'),
('DevOps Engineer',          'IT',      'Bridge development and operations',            75, '120000-260000', 'Very High'),
('Machine Learning Engineer','IT',      'Build production ML systems',                  80, '180000-350000', 'Very High'),
('Business Analyst',         'Business','Bridge business needs and technology',         70, '90000-200000',  'Medium'),
('Project Manager',          'Management','Lead cross-functional tech projects',        65, '100000-220000', 'Medium');


-- SEED: CAREER SKILLS

INSERT INTO Career_Skills (career_id, skill_id, importance_level)
SELECT c.career_id, s.skill_id, v.importance_level
FROM (VALUES
  ('Data Scientist','Python','High'),
  ('Data Scientist','SQL','High'),
  ('Data Scientist','Machine Learning','High'),
  ('Data Scientist','Data Analysis','High'),
  ('Data Scientist','Statistics','Medium'),

  ('Data Analyst','SQL','High'),
  ('Data Analyst','Data Analysis','High'),
  ('Data Analyst','Statistics','High'),
  ('Data Analyst','Python','Medium'),

  ('AI Engineer','Python','High'),
  ('AI Engineer','Machine Learning','High'),
  ('AI Engineer','Deep Learning','High'),
  ('AI Engineer','NLP','Medium'),

  ('Machine Learning Engineer','Python','High'),
  ('Machine Learning Engineer','Machine Learning','High'),
  ('Machine Learning Engineer','Deep Learning','High'),
  ('Machine Learning Engineer','Statistics','Medium'),

  ('Software Engineer','Python','High'),
  ('Software Engineer','Java','High'),
  ('Software Engineer','C++','Medium'),
  ('Software Engineer','Git','Medium'),

  ('Web Developer','Web Development','High'),
  ('Web Developer','HTML/CSS','High'),
  ('Web Developer','JavaScript','High'),
  ('Web Developer','Git','Medium'),

  ('Frontend Developer','HTML/CSS','High'),
  ('Frontend Developer','JavaScript','High'),
  ('Frontend Developer','React','High'),
  ('Frontend Developer','UI Design','Medium'),

  ('Backend Developer','Python','High'),
  ('Backend Developer','SQL','High'),
  ('Backend Developer','Java','High'),
  ('Backend Developer','C++','Medium'),

  ('UI/UX Designer','UI Design','High'),
  ('UI/UX Designer','UX Research','High'),
  ('UI/UX Designer','HTML/CSS','Medium'),

  ('Cyber Security Expert','Cyber Security','High'),
  ('Cyber Security Expert','Networking','High'),
  ('Cyber Security Expert','Python','Medium'),

  ('Cloud Engineer','Cloud Computing','High'),
  ('Cloud Engineer','Python','Medium'),
  ('Cloud Engineer','Networking','Medium'),

  ('DevOps Engineer','Cloud Computing','High'),
  ('DevOps Engineer','DevOps','High'),
  ('DevOps Engineer','Git','High'),
  ('DevOps Engineer','Python','Medium'),

  ('Business Analyst','SQL','High'),
  ('Business Analyst','Communication','High'),
  ('Business Analyst','Problem Solving','High'),
  ('Business Analyst','Critical Thinking','Medium'),

  ('Project Manager','Communication','High'),
  ('Project Manager','Teamwork','High'),
  ('Project Manager','Time Management','High'),
  ('Project Manager','Problem Solving','Medium')
) AS v(career_name, skill_name, importance_level)
JOIN Careers c ON c.career_name = v.career_name
JOIN Skills  s ON s.skill_name  = v.skill_name
WHERE NOT EXISTS (
  SELECT 1 FROM Career_Skills cs
  WHERE cs.career_id = c.career_id AND cs.skill_id = s.skill_id
);

-- SEED: CAREER INTERESTS

INSERT INTO Career_Interests (career_id, interest_id)
SELECT c.career_id, i.interest_id
FROM (VALUES
  ('Data Scientist','Data Science'),
  ('Data Scientist','AI'),
  ('Data Scientist','Technology'),
  ('AI Engineer','AI'),
  ('AI Engineer','Technology'),
  ('Machine Learning Engineer','AI'),
  ('Machine Learning Engineer','Data Science'),
  ('Data Analyst','Data Science'),
  ('Data Analyst','Business'),
  ('Software Engineer','Technology'),
  ('Web Developer','Web'),
  ('Web Developer','Technology'),
  ('Frontend Developer','Web'),
  ('Frontend Developer','Design'),
  ('Backend Developer','Technology'),
  ('UI/UX Designer','Design'),
  ('UI/UX Designer','Web'),
  ('Cyber Security Expert','Security'),
  ('Cyber Security Expert','Technology'),
  ('Cloud Engineer','Cloud'),
  ('Cloud Engineer','Technology'),
  ('DevOps Engineer','Cloud'),
  ('DevOps Engineer','Technology'),
  ('Business Analyst','Business'),
  ('Business Analyst','Technology'),
  ('Project Manager','Management'),
  ('Project Manager','Business')
) AS v(career_name, interest_name)
JOIN Careers  c ON c.career_name  = v.career_name
JOIN Interests i ON i.interest_name = v.interest_name
WHERE NOT EXISTS (
  SELECT 1 FROM Career_Interests ci
  WHERE ci.career_id = c.career_id AND ci.interest_id = i.interest_id
);

-- SAMPLE STUDENT
INSERT INTO Students (name, email, password, age, gender, academic_percentage, education_level, city) VALUES
('Ali Khan',   'ali@gmail.com',   '123', 20, 'Male',   85, 'Bachelor',     'Lahore'),
('Sara Ahmed', 'sara@gmail.com',  '123', 22, 'Female', 90, 'Bachelor',     'Karachi'),
('Usman Ali',  'usman@gmail.com', '123', 19, 'Male',   75, 'Intermediate', 'Islamabad');




-- VIEW: Student Career Summary

CREATE VIEW Student_Career_View AS
SELECT
    s.name,
    s.academic_percentage,
    s.education_level,
    c.career_name,
    c.career_field,
    c.demand_level,
    c.salary_range,
    r.match_score,
    r.recommendation_date
FROM Recommendations r
JOIN Students s ON r.student_id = s.student_id
JOIN Careers  c ON r.career_id  = c.career_id;



-- VIEW: Top Demand Careers

CREATE VIEW Top_Demand_Careers AS
SELECT career_name, career_field, demand_level, salary_range
FROM Careers
WHERE demand_level IN ('High','Very High');

-- FUNCTION: Grade from score

CREATE FUNCTION dbo.GetGrade (@score FLOAT)
RETURNS VARCHAR(2)
AS
BEGIN
    RETURN (
        CASE
            WHEN @score >= 85 THEN 'A'
            WHEN @score >= 70 THEN 'B'
            WHEN @score >= 50 THEN 'C'
            ELSE 'F'
        END
    )
END;



-- FUNCTION: Career eligibility check

CREATE FUNCTION dbo.IsEligible (@student_id INT, @career_id INT)
RETURNS BIT
AS
BEGIN
    DECLARE @acad FLOAT, @min_acad FLOAT, @result BIT;
    SELECT @acad     = academic_percentage FROM Students WHERE student_id = @student_id;
    SELECT @min_acad = minimum_academic_percentage FROM Careers WHERE career_id = @career_id;
    SET @result = CASE WHEN @acad >= @min_acad THEN 1 ELSE 0 END;
    RETURN @result;
END;



-- STORED PROCEDURE: Add Recommendation

CREATE PROCEDURE AddRecommendation
    @student_id INT,
    @career_id  INT,
    @score      FLOAT
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM Recommendations WHERE student_id=@student_id AND career_id=@career_id)
        UPDATE Recommendations
        SET match_score = @score, recommendation_date = GETDATE(), status = 'AI Recommended'
        WHERE student_id = @student_id AND career_id = @career_id;
    ELSE
        INSERT INTO Recommendations (student_id, career_id, match_score, status)
        VALUES (@student_id, @career_id, @score, 'AI Recommended');
END;
GO

-- =============================================
-- TRIGGER: Auto-update Learning_Progress after Assessment
-- =============================================
CREATE TRIGGER trg_UpdateProgress
ON Assessments
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    MERGE Learning_Progress AS lp
    USING inserted AS i
        ON lp.student_id = i.student_id AND lp.skill_id = i.skill_id
    WHEN MATCHED THEN
        UPDATE SET progress_level = i.score, last_updated = GETDATE()
    WHEN NOT MATCHED THEN
        INSERT (student_id, skill_id, progress_level)
        VALUES (i.student_id, i.skill_id, i.score);
END;


-- TRIGGER: Audit log for Recommendation changes
CREATE TRIGGER trg_AuditRecommendation
ON Recommendations
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO Recommendation_Audit (student_id, career_id, old_score, new_score)
    SELECT d.student_id, d.career_id, d.match_score, i.match_score
    FROM deleted d JOIN inserted i
    ON d.student_id = i.student_id AND d.career_id = i.career_id;
END;



-- TEST QUERIES

SELECT * FROM Students;
SELECT * FROM Top_Demand_Careers;
SELECT name, dbo.GetGrade(academic_percentage) AS Grade FROM Students;
SELECT * FROM Student_Career_View;
