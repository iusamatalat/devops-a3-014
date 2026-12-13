"""Turn the pytest JUnit XML file into a JSON report with the real test results.

Usage: python3 generate_report.py reports/junit.xml reports/test-report.json
"""
import datetime
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

REGISTRATION = "sp23-bcs-014"


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def read_tests(junit_path):
    root = ET.parse(junit_path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    tests = []
    for suite in suites:
        for case in suite.findall("testcase"):
            status, message = "passed", ""
            if case.find("skipped") is not None:
                status = "skipped"
            for tag in ("failure", "error"):
                element = case.find(tag)
                if element is not None:
                    status = "failed" if tag == "failure" else "error"
                    message = (element.get("message") or "")[:300]
            tests.append({
                "name": case.get("name"),
                "file": case.get("classname"),
                "time_seconds": float(case.get("time", 0)),
                "status": status,
                "message": message,
            })
    return tests


def main():
    junit_path = sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "reports/test-report.json"

    tests = read_tests(junit_path) if os.path.exists(junit_path) else []
    count = lambda s: sum(1 for t in tests if t["status"] == s)  # noqa: E731
    summary = {
        "total": len(tests),
        "passed": count("passed"),
        "failed": count("failed"),
        "errors": count("error"),
        "skipped": count("skipped"),
    }
    ok = summary["total"] > 0 and summary["failed"] == 0 and summary["errors"] == 0

    report = {
        "student_registration": REGISTRATION,
        "job_name": os.environ.get("JOB_NAME", "local"),
        "build_number": os.environ.get("BUILD_NUMBER", "local"),
        "agent_name": os.environ.get("NODE_NAME", "local"),
        "git_commit": git_commit(),
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "overall_result": "PASSED" if ok else "FAILED",
        "summary": summary,
        "tests": tests,
    }

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Report written to {out_path}: {report['overall_result']} "
          f"({summary['passed']} passed, {summary['failed']} failed, {summary['errors']} errors)")


if __name__ == "__main__":
    main()
