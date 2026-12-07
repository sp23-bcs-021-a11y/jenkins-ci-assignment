from flask import Flask, request, redirect, render_template_string
import json
import os
import re

app = Flask(__name__)

DATA_FILE = "submissions.json"

# Ensure data file exists
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)


def load_submissions():
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_submission(entry):
    data = load_submissions()
    data.append(entry)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def is_valid_url(url):
    pattern = re.compile(
        r'^(https?://)([\w\-]+\.)+[\w\-]+(/[\w\-./?%&=]*)?$'
    )
    return bool(pattern.match(url))


FORM_HTML = """
<!DOCTYPE html>
<html>
<head><title>Assignment Submission Portal</title></head>
<body>
    <h2>Assignment Submission Portal</h2>
    {% if error %}<p style="color:red">{{ error }}</p>{% endif %}
    <form method="POST" action="/submit">
        <label>Student Name:</label><br>
        <input type="text" name="name" required><br><br>

        <label>Registration Number:</label><br>
        <input type="text" name="reg_no" required><br><br>

        <label>Assignment Title:</label><br>
        <input type="text" name="title" required><br><br>

        <label>Submission URL:</label><br>
        <input type="text" name="url" required><br><br>

        <button type="submit">Submit</button>
    </form>
    <hr>
    <h3>Saved Submissions</h3>
    <ul>
    {% for s in submissions %}
        <li><b>{{ s.name }}</b> ({{ s.reg_no }}) - {{ s.title }} - 
        <a href="{{ s.url }}" target="_blank">{{ s.url }}</a></li>
    {% endfor %}
    </ul>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(
        FORM_HTML, submissions=load_submissions(), error=None
    )


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    reg_no = request.form.get("reg_no", "").strip()
    title = request.form.get("title", "").strip()
    url = request.form.get("url", "").strip()

    # Validation
    if not name or not reg_no or not title or not url:
        return render_template_string(
            FORM_HTML, submissions=load_submissions(),
            error="All fields are required!"
        )

    if not is_valid_url(url):
        return render_template_string(
            FORM_HTML, submissions=load_submissions(),
            error="Invalid submission URL! Must start with http:// or https://"
        )

    save_submission({
        "name": name,
        "reg_no": reg_no,
        "title": title,
        "url": url
    })

    return redirect("/")


@app.route("/submissions")
def submissions():
    return load_submissions()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)