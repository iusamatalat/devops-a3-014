import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app, load_submissions  # noqa: E402

VALID = {
    "student_name": "Usama Talat",
    "registration_number": "SP23-BCS-014",
    "assignment_title": "DevOps Assignment 3",
    "submission_url": "https://github.com/iusamatalat/devops-a3-014",
}


@pytest.fixture
def client_and_file(tmp_path):
    data_file = tmp_path / "submissions.json"
    app = create_app(str(data_file))
    app.config["TESTING"] = True
    return app.test_client(), str(data_file)


def test_valid_submission_is_saved(client_and_file):
    client, data_file = client_and_file
    response = client.post("/", data=VALID, follow_redirects=True)

    assert response.status_code == 200
    assert b"Submission saved successfully" in response.data
    saved = load_submissions(data_file)
    assert len(saved) == 1
    assert saved[0]["registration_number"] == "SP23-BCS-014"


def test_missing_registration_number_is_rejected(client_and_file):
    client, data_file = client_and_file
    data = dict(VALID, registration_number="")
    response = client.post("/", data=data)

    assert response.status_code == 400
    assert b"Registration number is required" in response.data
    assert load_submissions(data_file) == []


def test_invalid_url_is_rejected_and_not_saved(client_and_file):
    client, data_file = client_and_file
    data = dict(VALID, submission_url="not-a-valid-url")
    response = client.post("/", data=data)

    assert response.status_code == 400
    assert b"Submission URL must start with" in response.data
    assert load_submissions(data_file) == []
