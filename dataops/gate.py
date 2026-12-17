import json
from pathlib import Path

def gate(report):
    return (report.get("reconciliation_passed") is True
            and report["raw_rows"] == report["accepted_rows"] + report["rejected_rows"]
            and report["raw_rows"] > 0
            and report["rejected_rows"] / report["raw_rows"] <= 0.05)

if __name__ == "__main__":
    report = json.loads(Path("output/quality_report.json").read_text())
    if not gate(report):
        raise SystemExit("Quality gate failed")
    print("Quality gate passed")
