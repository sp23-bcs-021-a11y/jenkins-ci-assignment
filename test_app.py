import json
import os
import pytest
from app import app, DATA_FILE


@pytest.fixture
def client():
    # Fresh data file for each test
    with open(DATA_FILE, "w") as f:
        json.dump([], f)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Assignment Submission Portal" in res.data


def test_valid_submission_saves(client):
    res = client.post("/submit", data={
        "name": "Ali Khan",
        "reg_no": "REG-123",
        "title": "CI Assignment",
        "url": "https://github.com/ali/ci-assignment"
    }, follow_redirects=True)
    assert res.status_code == 200

    with open(DATA_FILE) as f:
        data = json.load(f)
    assert len(data) == 1
    assert data[0]["name"] == "Ali Khan"


def test_missing_field_rejected(client):
    res = client.post("/submit", data={
        "name": "",
        "reg_no": "REG-123",
        "title": "CI Assignment",
        "url": "https://github.com/ali/ci"
    }, follow_redirects=True)
    assert b"All fields are required" in res.data


def test_invalid_url_rejected(client):
    res = client.post("/submit", data={
        "name": "Ali",
        "reg_no": "REG-123",
        "title": "CI",
        "url": "not-a-url"
    }, follow_redirects=True)
    assert b"Invalid submission URL" in res.data


def test_submissions_endpoint(client):
    client.post("/submit", data={
        "name": "Sara",
        "reg_no": "REG-456",
        "title": "Test",
        "url": "https://example.com/repo"
    })
    res = client.get("/submissions")
    data = res.get_json()
    assert len(data) == 1
    assert data[0]["reg_no"] == "REG-456"