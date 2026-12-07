pipeline {
    agent { label 'linux' }

    triggers {
        pollSCM('H/2 * * * *')   // SCM polling every ~2 minutes
    }

    environment {
        REPORT_RECEIVER_URL = "http://host.docker.internal:9000/receive"
        PYTHONUNBUFFERED    = "1"
    }

    stages {
        stage('Checkout') {
            steps {
                echo "Checking out source code..."
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "======================================"
                    echo "Job Name    : ${JOB_NAME}"
                    echo "Build Number: ${BUILD_NUMBER}"
                    echo "Agent Name  : ${NODE_NAME}"
                    echo "Workspace   : $(pwd)"
                    echo "======================================"
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python -m pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    pytest test_app.py \
                        --json-report \
                        --json-report-file=raw_test_report.json
                '''
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    python - <<'PYEOF'
import json, os
from datetime import datetime

with open("raw_test_report.json") as f:
    raw = json.load(f)

summary = raw.get("summary", {})

report = {
    "job_name": os.environ.get("JOB_NAME"),
    "build_number": os.environ.get("BUILD_NUMBER"),
    "agent_name": os.environ.get("NODE_NAME"),
    "timestamp": datetime.utcnow().isoformat() + "Z",
    "total_tests": summary.get("total", 0),
    "passed": summary.get("passed", 0),
    "failed": summary.get("failed", 0),
    "errors": summary.get("error", 0),
    "skipped": summary.get("skipped", 0),
    "duration_seconds": raw.get("duration", 0),
    "test_results": [
        {
            "test": t.get("nodeid"),
            "outcome": t.get("outcome"),
            "duration": t.get("call", {}).get("duration", 0),
        }
        for t in raw.get("tests", [])
    ],
}

with open("build_evidence.json", "w") as f:
    json.dump(report, f, indent=2)

print("Generated build_evidence.json")
print(json.dumps(report, indent=2))
PYEOF
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'build_evidence.json, raw_test_report.json',
                                 fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    echo "Sending report to ${REPORT_RECEIVER_URL}..."
                    curl -f -X POST \
                        -H "Content-Type: application/json" \
                        --data @build_evidence.json \
                        ${REPORT_RECEIVER_URL}
                '''
            }
        }
    }

    post {
        always {
            echo "Pipeline finished. Build #${BUILD_NUMBER} on ${NODE_NAME}"
        }
        success {
            echo "All stages passed!"
        }
        failure {
            echo "Pipeline failed. Check console logs."
        }
    }
}