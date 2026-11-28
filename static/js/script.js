
const form = document.getElementById("analyzeForm");
const resumeInput = document.getElementById("resume");
const jobDescription = document.getElementById("job_description");
const analyzeButton = document.getElementById("analyzeButton");


/* PDF File Validation */

resumeInput.addEventListener("change", function () {

    const file = this.files[0];

    if (!file) {
        return;
    }

    const fileName = file.name.toLowerCase();
    const fileSize = file.size;

    if (!fileName.endsWith(".pdf")) {
        alert("Please upload a PDF file only.");
        this.value = "";
        return;
    }

    if (fileSize > 5 * 1024 * 1024) {
        alert("File size must be less than 5 MB.");
        this.value = "";
        return;
    }

    if (fileSize === 0) {
        alert("The selected file is empty.");
        this.value = "";
        return;
    }

    console.log("PDF selected successfully:", file.name);

});


/* Form Submission */

form.addEventListener("submit", function (event) {

    const file = resumeInput.files[0];
    const description = jobDescription.value.trim();

    if (!file) {
        event.preventDefault();
        alert("Please select your resume PDF.");
        return;
    }

    if (!description) {
        event.preventDefault();
        alert("Please enter the job description.");
        return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        event.preventDefault();
        alert("Only PDF files are allowed.");
        return;
    }

    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analyzing Your Resume...";

});
