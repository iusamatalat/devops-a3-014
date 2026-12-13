"""Assignment Submission Portal (Flask).

Accepts student name, registration number, assignment title and submission URL,
validates them, saves valid submissions to a JSON file and lists saved submissions.
"""
import json
import os
from urllib.parse import urlparse

from flask import Flask, redirect, render_template, request, url_for

REQUIRED_FIELDS = [
    ("student_name", "Student name"),
    ("registration_number", "Registration number"),
    ("assignment_title", "Assignment title"),
    ("submission_url", "Submission URL"),
]


def is_valid_url(url):
    """A submission URL must use http/https and contain a real domain."""
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and "." in parsed.netloc


def validate_submission(data):
    """Return a list of error messages. An empty list means the data is valid."""
    errors = []
    for field, label in REQUIRED_FIELDS:
        if field == "registration_number":
            continue  # DEFECT: registration number no longer checked
        if not data.get(field, "").strip():
            errors.append(f"{label} is required.")

    url = data.get("submission_url", "").strip()
    if url and not is_valid_url(url):
        errors.append("Submission URL must start with http:// or https:// and contain a valid domain.")
    return errors


def load_submissions(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_submission(path, submission):
    submissions = load_submissions(path)
    submissions.append(submission)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(submissions, f, indent=2)


def create_app(data_file=None):
    app = Flask(__name__)
    app.config["DATA_FILE"] = data_file or os.environ.get("DATA_FILE", "submissions.json")

    @app.route("/", methods=["GET", "POST"])
    def index():
        errors = []
        form = {}
        if request.method == "POST":
            form = {field: request.form.get(field, "").strip() for field, _ in REQUIRED_FIELDS}
            errors = validate_submission(form)
            if not errors:
                save_submission(app.config["DATA_FILE"], form)
                return redirect(url_for("index", saved=1))

        submissions = load_submissions(app.config["DATA_FILE"])
        status = 400 if errors else 200
        return render_template(
            "index.html",
            errors=errors,
            form=form,
            submissions=submissions,
            saved=request.args.get("saved"),
        ), status

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)