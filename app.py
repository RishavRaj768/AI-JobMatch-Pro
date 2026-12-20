from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from pypdf import PdfReader
import os


app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "ai-jobmatch-pro-dev-secret-key"
)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB


# All skills used for resume analysis
RECOMMENDED_SKILLS = [
    "Python", "Flask", "SQL", "MySQL", "HTML",
    "CSS", "JavaScript", "React", "Git", "GitHub",
    "Machine Learning", "Data Analysis", "REST API",
    "Java", "C++"
]


# Detect skills from resume text
def analyze_resume(text):
    found_skills = []

    for skill in RECOMMENDED_SKILLS:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    return found_skills


# Calculate resume skill match score
def calculate_resume_score(skills):
    found = {skill.lower() for skill in skills}

    matched = sum(
        1 for skill in RECOMMENDED_SKILLS
        if skill.lower() in found
    )

    return round((matched / len(RECOMMENDED_SKILLS)) * 100)


# Suggest missing skills
def suggest_missing_skills(skills):
    recommended_skills = [
        "Python", "Flask", "SQL", "HTML",
        "CSS", "JavaScript", "Git", "REST API"
    ]

    found = {skill.lower() for skill in skills}

    return [
        skill for skill in recommended_skills
        if skill.lower() not in found
    ]


# Create skill match breakdown
def get_skill_breakdown(skills):
    found = {skill.lower() for skill in skills}

    breakdown = []

    for skill in RECOMMENDED_SKILLS:
        breakdown.append({
            "name": skill,
            "matched": skill.lower() in found
        })

    return breakdown


# Job roles and required skills
JOB_ROLES = [
    {
        "title": "Python Backend Developer",
        "skills": ["Python", "Flask", "SQL", "REST API", "Git"]
    },
    {
        "title": "Full Stack Developer",
        "skills": ["Python", "HTML", "CSS", "JavaScript", "SQL"]
    },
    {
        "title": "Flask Developer",
        "skills": ["Python", "Flask", "SQL", "REST API", "GitHub"]
    },
    {
        "title": "Data Analyst",
        "skills": ["Python", "SQL", "MySQL", "Data Analysis"]
    },
    {
        "title": "Machine Learning Engineer",
        "skills": ["Python", "Machine Learning", "Data Analysis", "SQL"]
    },
    {
        "title": "Java Developer",
        "skills": ["Java", "SQL", "Git", "REST API"]
    }
]


# Recommend jobs based on detected resume skills
def recommend_jobs(skills):
    found = {skill.lower() for skill in skills}
    recommendations = []

    for job in JOB_ROLES:
        matched_skills = [
            skill for skill in job["skills"]
            if skill.lower() in found
        ]

        if matched_skills:
            recommendations.append({
                "title": job["title"],
                "matched_skills": matched_skills,
                "total_matched": len(matched_skills)
            })

    recommendations.sort(
        key=lambda job: job["total_matched"],
        reverse=True
    )

    return recommendations


# Calculate missing skills for each job
def get_job_skill_gaps(skills):
    found = {skill.lower() for skill in skills}
    skill_gaps = []

    for job in JOB_ROLES:
        matched = [
            skill for skill in job["skills"]
            if skill.lower() in found
        ]

        missing = [
            skill for skill in job["skills"]
            if skill.lower() not in found
        ]

        if matched:
            skill_gaps.append({
                "title": job["title"],
                "missing_skills": missing,
                "matched_count": len(matched),
                "missing_count": len(missing)
            })

    return skill_gaps


# Personalized Learning Roadmap Data

LEARNING_DATA = {

    "Python Development": {
        "duration": "8 Days",
        "topics": [
            "Python Fundamentals & Data Structures",
            "Functions, Lambda & Decorators",
            "Object-Oriented Programming (OOP)",
            "Exception Handling & File Management",
            "Modules, Packages & Virtual Environments",
            "Iterators, Generators & Closures",
            "Multithreading, Multiprocessing & Asyncio",
            "Unit Testing, Debugging & Best Practices"
        ],
        "resource": "https://docs.python.org/3/tutorial/"
    },

    "Frontend Development": {
        "duration": "12 Days",
        "topics": [
            "HTML5 & Semantic Web Elements",
            "CSS3 Selectors, Flexbox & Grid",
            "Responsive Web Design & Media Queries",
            "JavaScript ES6+ Fundamentals",
            "DOM Manipulation & Event Handling",
            "Promises, Async/Await & Fetch API",
            "React Components, Props & Hooks",
            "React Router & API Integration"
        ],
        "resource": "https://react.dev/learn"
    },

    "Backend Development": {
        "duration": "15 Days",
        "topics": [
            "HTTP Protocol & Server Architecture",
            "Flask Fundamentals & Application Structure",
            "Django Fundamentals & MVT Architecture",
            "Blueprints, Routing & Application Factory",
            "REST API Development & CRUD Operations",
            "Authentication, Authorization & JWT",
            "ORM, Database Integration & Validation",
            "Testing, Docker & Backend Deployment"
        ],
        "resource": "https://flask.palletsprojects.com/"
    },

    "MySQL & Database": {
        "duration": "10 Days",
        "topics": [
            "Database Fundamentals & DBMS",
            "Tables, Data Types & Constraints",
            "CRUD Operations & Advanced SQL Queries",
            "Joins, Subqueries & Common Table Expressions",
            "Aggregate Functions & GROUP BY",
            "Window Functions & Ranking",
            "Stored Procedures, Views & Triggers",
            "Indexing, Transactions & Query Optimization"
        ],
        "resource": "https://dev.mysql.com/doc/"
    },

    "Data Analysis": {
        "duration": "12 Days",
        "topics": [
            "Data Analysis Fundamentals & Excel",
            "Python for Data Analysis",
            "NumPy Arrays & Advanced Operations",
            "Pandas DataFrames & Data Manipulation",
            "Data Cleaning & Preprocessing",
            "Exploratory Data Analysis (EDA)",
            "Statistics & Hypothesis Testing",
            "Matplotlib, Seaborn & Power BI Dashboards"
        ],
        "resource": "https://pandas.pydata.org/docs/"
    },

    "AI/ML Development": {
        "duration": "15 Days",
        "topics": [
            "AI, Machine Learning & Deep Learning Fundamentals",
            "Mathematics & Statistics for Machine Learning",
            "NumPy, Pandas & Data Preprocessing",
            "Feature Engineering & Feature Selection",
            "Supervised Learning Algorithms",
            "Unsupervised Learning Algorithms",
            "Model Training, Evaluation & Optimization",
            "Scikit-learn & Machine Learning Deployment"
        ],
        "resource": "https://scikit-learn.org/stable/tutorial/"
    }

}



# Generate Personalized Learning Roadmap

def generate_learning_roadmap(missing_skills=None):

    roadmap = []

    for skill, data in LEARNING_DATA.items():

        roadmap.append({
            "skill": skill,
            "duration": data["duration"],
            "topics": data["topics"],
            "resource": data["resource"]
        })

    return roadmap


# Check allowed file extension
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# Home page

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")
@app.route("/")

def home():
    return render_template("index.html")

@app.route("/jobs")
def jobs():

    resume_skills = request.args.get("skills", "")

    resume_skills = [
        skill.strip()
        for skill in resume_skills.split(",")
        if skill.strip()
    ]

    return render_template(
        "jobs.html",
        resume_skills=resume_skills
    )

# Resume upload and analysis
@app.route("/upload-resume", methods=["GET", "POST"])
def upload_resume():

    if request.method == "POST":

        if "resume" not in request.files:
            return "No file selected.", 400

        file = request.files["resume"]

        if file.filename == "":
            return "Please select a PDF file.", 400

        if not allowed_file(file.filename):
            return "Only PDF files are allowed.", 400

        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        filename = secure_filename(file.filename)
        if not filename:
            return "Invalid filename.", 400

        pdf_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(pdf_path)

        try:
            reader = PdfReader(pdf_path)

            if reader.is_encrypted:
                return "This PDF is password-protected.", 400

            resume_text = ""

            for page in reader.pages:
                resume_text += page.extract_text() or ""

        except Exception:
            return (
                "Could not read this PDF. Please try another file.",
                400
            )

        if not resume_text.strip():
            return (
                "Could not extract text from this PDF. "
                "Please try a text-based PDF.",
                400
            )

        # Analyze resume
        skills = analyze_resume(resume_text)

        # Calculate resume score
        score = calculate_resume_score(skills)

        # Find missing skills
        missing_skills = suggest_missing_skills(skills)

        # Generate skill breakdown
        skill_breakdown = get_skill_breakdown(skills)

        # Recommend jobs
        job_recommendations = recommend_jobs(skills)

        # Calculate job-wise skill gaps
        job_skill_gaps = get_job_skill_gaps(skills)

        # Collect missing skills from all recommended jobs
        roadmap_skills = list(dict.fromkeys(
            skill
            for job in job_skill_gaps
            for skill in job["missing_skills"]
        ))

        # Generate learning roadmap
        learning_roadmap = generate_learning_roadmap(roadmap_skills)

        return render_template(
            "analysis.html",
            skills=skills,
            resume_text=resume_text,
            score=score,
            missing_skills=missing_skills,
            skill_breakdown=skill_breakdown,
            job_recommendations=job_recommendations,
            job_skill_gaps=job_skill_gaps,
            learning_roadmap=learning_roadmap
        )

    return render_template("upload.html")

if __name__ == "__main__":
    app.run(
        debug=False,
        use_reloader=False,
        host="127.0.0.1",
        port=5000
    )