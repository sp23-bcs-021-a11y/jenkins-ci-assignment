from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from datetime import datetime

REPORTS_DIR = "received_reports"
os.makedirs(REPORTS_DIR, exist_ok=True)


class ReportHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/receive":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid JSON")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(
            REPORTS_DIR, f"report_{timestamp}.json"
        )
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)

        print(f"[RECEIVED] Report saved: {filename}")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"status":"received"}')


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 9000), ReportHandler)
    print("Report receiver running on port 9000...")
    server.serve_forever()