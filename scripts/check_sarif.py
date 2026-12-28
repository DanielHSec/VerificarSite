"""Block releases on unresolved CodeQL findings, even when upload succeeds."""

import json
import sys
from pathlib import Path


def check(folder: Path) -> None:
    reports = list(folder.rglob("*.sarif"))
    if not reports:
        raise SystemExit("Missing SARIF reports")
    violations = set()
    for file in reports:
        for run in json.loads(file.read_text("utf-8"))["runs"]:
            for result in run.get("results", []):
                violations.add(result["ruleId"])
    if violations:
        raise SystemExit(f"CodeQL findings: {sorted(violations)}")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
