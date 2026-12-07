# Midterm Jenkins CI

A small Flask application with pytest checks, a Jenkins pipeline, and an HTTP
receiver for Jenkins build results.

## Run locally

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
python app.py
```

The app serves `/` and `/health` on `http://localhost:5000`.

## Run the Jenkins services

Start Jenkins and the report receiver:

```powershell
docker compose up --build
```

Open Jenkins at `http://localhost:8080`. Get the initial administrator password
with:

```powershell
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Complete the Jenkins setup wizard and create a **Permanent Agent** with the
name and label `python-agent`. Set its launch method to **Launch agent by
connecting it to the controller** and save it. Copy the agent secret shown by
Jenkins, then start the agent from another terminal:

```powershell
$env:JENKINS_AGENT_SECRET = "<secret shown by Jenkins>"
docker compose --profile agent up --build agent
```

If you use a different agent name, set `JENKINS_AGENT_NAME` to that name and
update the `agent` label in `Jenkinsfile` to match.

Create a Pipeline job in Jenkins, configure it to use this repository, and set
its definition to **Pipeline script from SCM** with the `Jenkinsfile` path.
Run the job; the JUnit results are published in Jenkins and each build result
is posted to `http://localhost:5001/reports`. The receiver's health check is
available at `http://localhost:5001/health`.
how are you