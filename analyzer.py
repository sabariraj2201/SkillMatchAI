
import re
import pymupdf

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Skill names and their alternative forms
SKILL_ALIASES = {
    "Python": ["python"],
    "Java": ["java"],
    "C": ["c programming", "c language"],
    "C++": ["c++", "cpp"],
    "JavaScript": ["javascript", "js"],
    "HTML": ["html"],
    "CSS": ["css"],
    "React": ["react", "reactjs"],
    "Flask": ["flask"],
    "Django": ["django"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb"],
    "Git": ["git"],
    "GitHub": ["github"],
    "REST API": ["rest api", "restful api"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "dl"],
    "NLP": ["nlp", "natural language processing"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "Docker": ["docker"],
    "Linux": ["linux"],
    "Excel": ["excel", "ms excel"],
    "Power BI": ["power bi"],
    "Communication": ["communication"],
    "Problem Solving": ["problem solving", "problem-solving"]
}


def extract_text_from_pdf(file_path):
    """Extract text from an uploaded PDF resume."""

    document = pymupdf.open(file_path)

    try:
        text = ""

        for page in document:
            text += page.get_text() + "\n"

        if not text.strip():
            raise ValueError("No readable text found in the PDF.")

        return text

    finally:
        document.close()


def extract_skills(text):
    """Identify skills using their names and alternative forms."""

    found_skills = []
    text = text.lower()

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(alias)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, text):
                found_skills.append(skill)
                break

    return found_skills


def analyze_resume(resume_text, job_description):
    """Compare resume skills with job requirements."""

    resume_skills = extract_skills(resume_text)
    required_skills = extract_skills(job_description)

    matched_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
    ]

    try:
        documents = [resume_text, job_description]

        vectorizer = TfidfVectorizer(stop_words="english")

        tfidf_matrix = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2]
        )[0][0]

        similarity_score = float(similarity * 100)

    except ValueError:
        similarity_score = 0.0

    if required_skills:

        skill_score = (
            len(matched_skills) / len(required_skills)
        ) * 100

        final_score = (
            skill_score * 0.70
            + similarity_score * 0.30
        )

    else:
        final_score = similarity_score

    recommendations = []

    if missing_skills:
        recommendations.append(
            "Consider learning these skills: "
            + ", ".join(missing_skills)
        )

    if not resume_skills:
        recommendations.append(
            "Add relevant technical skills to your resume."
        )

    if not recommendations:
        recommendations.append(
            "Your resume covers the identified job skills. "
            "Keep your projects and experience updated."
        )

    return {
        "score": round(float(final_score), 2),
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "recommendations": recommendations
    }
