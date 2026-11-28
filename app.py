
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
    HRFlowable, KeepInFrame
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

    # Compact A4 layout
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#2563EB"),
        fontSize=20,
        leading=23,
        alignment=1,
        spaceAfter=3
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=12,
        alignment=1,
        textColor=colors.HexColor("#475569"),
        spaceAfter=7
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#1D4ED8"),
        fontSize=10,
        leading=12,
        spaceBefore=5,
        spaceAfter=2
    )

    body_style = ParagraphStyle(
        "CompactBody",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=11,
        spaceAfter=2
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9,
        textColor=colors.HexColor("#475569")
    )

    content = []

    # Report title
    content.append(
        Paragraph("SkillMatch AI", title_style)
    )

    content.append(
        Paragraph("Resume Analysis Report", subtitle_style)
    )

    content.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#CBD5E1")
        )
    )

    content.append(Spacer(1, 7))

    # Summary
    content.append(
        Paragraph(
            f"<b>Resume Match Score:</b> "
            f"{float(result['score']):.2f}%",
            body_style
        )
    )

    content.append(
        Paragraph(
            f"<b>Total Resume Skills:</b> "
            f"{len(result['resume_skills'])} "
            f"&nbsp;&nbsp; "
            f"<b>Matched Skills:</b> "
            f"{len(result['matched_skills'])} "
            f"&nbsp;&nbsp; "
            f"<b>Skills to Improve:</b> "
            f"{len(result['missing_skills'])}",
            body_style
        )
    )

    # All report sections
    sections = [
        ("Matched Skills", result["matched_skills"]),
        ("Skills to Improve", result["missing_skills"]),
        ("Skills Found in Your Resume", result["resume_skills"]),
        ("AI Recommendations", result["recommendations"])
    ]

    for heading, items in sections:

        content.append(
            Paragraph(heading, heading_style)
        )

        if items:

            safe_items = []

            for item in items:
                safe_item = (
                    str(item)
                    .replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )

                safe_items.append(safe_item)

            content.append(
                Paragraph(
                    " &nbsp; | &nbsp; ".join(safe_items),
                    body_style
                )
            )

        else:
            content.append(
                Paragraph("No items identified.", body_style)
            )

    content.append(Spacer(1, 8))

    content.append(
        HRFlowable(
            width="100%",
            thickness=0.7,
            color=colors.HexColor("#CBD5E1")
        )
    )

    content.append(Spacer(1, 5))

    content.append(
        Paragraph(
            "<b>Disclaimer:</b> This score is an indicative "
            "comparison based on identified skills and text similarity. "
            "It does not predict hiring decisions.",
            small_style
        )
    )

    # Automatically shrink the complete report to fit one A4 page
    one_page_content = KeepInFrame(
        document.width,
        document.height,
        content,
        mode="shrink",
        hAlign="LEFT",
        vAlign="TOP"
    )

    document.build([one_page_content])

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
