
import os
import uuid
import secrets
from io import BytesIO

from flask import (
    Flask, render_template, request,
    session, send_file
)
from werkzeug.utils import secure_filename

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    HRFlowable
)

from analyzer import extract_text_from_pdf, analyze_resume


app = Flask(__name__)

# Secure secret key
app.secret_key = (
    os.environ.get("SECRET_KEY") or secrets.token_hex(32)
)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}
MAX_FILE_SIZE = 5 * 1024 * 1024

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    uploaded_file = request.files.get("resume")

    job_description = request.form.get(
        "job_description", ""
    ).strip()

    if not uploaded_file or uploaded_file.filename == "":
        return render_template(
            "index.html",
            error="Please upload your resume PDF."
        )

    if not allowed_file(uploaded_file.filename):
        return render_template(
            "index.html",
            error="Only PDF files are allowed."
        )

    if not job_description:
        return render_template(
            "index.html",
            error="Please enter the job description."
        )

    filename = secure_filename(uploaded_file.filename)

    if not filename:
        return render_template(
            "index.html",
            error="Invalid filename."
        )

    unique_filename = str(uuid.uuid4()) + ".pdf"

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        unique_filename
    )

    try:
        uploaded_file.save(file_path)

        resume_text = extract_text_from_pdf(file_path)

        result = analyze_resume(
            resume_text,
            job_description
        )

        session["analysis_result"] = result

        return render_template(
            "results.html",
            result=result
        )

    except Exception:
        return render_template(
            "index.html",
            error="Unable to analyze this PDF. Please try another PDF."
        )

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@app.route("/download-report")
def download_report():

    result = session.get("analysis_result")

    if not result:
        return render_template(
            "index.html",
            error="Please analyze a resume before downloading a report."
        )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#2563EB"),
        fontSize=22,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1D4ED8"),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = styles["BodyText"]

    content = []

    content.append(
        Paragraph("SkillMatch AI", title_style)
    )

    content.append(
        Paragraph("Resume Analysis Report", styles["Heading2"])
    )

    content.append(Spacer(1, 10))

    content.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.lightgrey
        )
    )

    content.append(Spacer(1, 12))

    content.append(
        Paragraph(
            f"<b>Resume Match Score:</b> {float(result['score']):.2f}%",
            body_style
        )
    )

    content.append(
        Paragraph(
            f"<b>Resume Skills:</b> {len(result['resume_skills'])}",
            body_style
        )
    )

    content.append(
        Paragraph(
            f"<b>Matched Skills:</b> {len(result['matched_skills'])}",
            body_style
        )
    )

    content.append(
        Paragraph(
            f"<b>Missing Skills:</b> {len(result['missing_skills'])}",
            body_style
        )
    )

    sections = [
        ("Matched Skills", result["matched_skills"]),
        ("Skills to Improve", result["missing_skills"]),
        ("Skills Found in Resume", result["resume_skills"]),
        ("AI Recommendations", result["recommendations"])
    ]

    for heading, items in sections:

        content.append(
            Paragraph(heading, heading_style)
        )

        if items:
            for item in items:

                safe_item = (
                    str(item)
                    .replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )

                content.append(
                    Paragraph("• " + safe_item, body_style)
                )

        else:
            content.append(
                Paragraph("No items identified.", body_style)
            )

    content.append(Spacer(1, 18))

    content.append(
        Paragraph(
            "<b>Disclaimer:</b> This score is an indicative comparison "
            "based on identified skills and text similarity. "
            "It does not predict hiring decisions.",
            body_style
        )
    )

    document.build(content)

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="SkillMatch_AI_Report.pdf",
        mimetype="application/pdf"
    )


@app.errorhandler(413)
def file_too_large(error):
    return render_template(
        "index.html",
        error="File is too large. Maximum size is 5 MB."
    ), 413


if __name__ == "__main__":

    # Debug mode is OFF by default.
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"

    app.run(debug=debug_mode)
