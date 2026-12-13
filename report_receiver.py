"""Local report receiver. Run this on your own computer (outside Docker).

It listens on 0.0.0.0:5001 and saves every JSON report Jenkins sends to /report.
    python report_receiver.py
"""
import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)
SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "received_reports")


@app.post("/report")
def receive_report():
    report = request.get_json(silent=True)
    if report is None:
        return jsonify(error="Expected a JSON body"), 400

    os.makedirs(SAVE_DIR, exist_ok=True)
    build = report.get("build_number", "unknown")
    result = report.get("overall_result", "UNKNOWN")
    file_name = f"build-{build}-{result.lower()}.json"

    for name in (file_name, "latest_report.json"):
        with open(os.path.join(SAVE_DIR, name), "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    s = report.get("summary", {})
    print(f"[{datetime.now():%H:%M:%S}] Received report: job={report.get('job_name')} "
          f"build=#{build} result={result} total={s.get('total')} passed={s.get('passed')} "
          f"failed={s.get('failed')} -> saved as received_reports/{file_name}", flush=True)
    return jsonify(status="received", saved_as=file_name), 201


@app.get("/report")
def latest_report():
    path = os.path.join(SAVE_DIR, "latest_report.json")
    if not os.path.exists(path):
        return jsonify(message="No report received yet"), 404
    with open(path, encoding="utf-8") as f:
        return jsonify(json.load(f))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
