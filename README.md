
# SkillMatch AI – Intelligent Resume & Job Description Analyzer

## About the Project

SkillMatch AI is an AI-powered web application that analyzes resumes and compares them with job descriptions.

It identifies matching skills, missing skills, calculates an indicative match score, and provides recommendations to help users improve their resumes.

## Features

- Upload resume in PDF format
- Extract text from PDF resumes
- Identify technical and soft skills
- Compare resume skills with job requirements
- Calculate resume match score
- Display matched and missing skills
- Visualize skill coverage
- Generate downloadable PDF analysis reports
- Provide AI-based recommendations

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- PyMuPDF
- Scikit-learn
- NumPy
- Pandas
- ReportLab

## Project Structure

```text
SkillMatchAI/
│
├── app.py
├── analyzer.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── templates/
│   ├── index.html
│   ├── results.html
│   └── about.html
│
└── uploads/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/SkillMatchAI.git
```

### 2. Open Project Folder

```bash
cd SkillMatchAI
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run Application

```bash
python app.py
```

Open your browser:

http://127.0.0.1:5000

## How It Works

1. Upload a PDF resume.
2. Enter the job description.
3. The application extracts resume text.
4. The analyzer identifies relevant skills.
5. Resume skills are compared with job requirements.
6. A match score and skill coverage are calculated.
7. Results and recommendations are displayed.
8. Download the analysis report as a PDF.

## Disclaimer

The match score is an indicative comparison based on identified skills and text similarity. It does not predict hiring decisions or guarantee employment.

## Author

Developed as a Python and Machine Learning based web development project.
