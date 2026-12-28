"""A lexical regression sample, never a measure of real-world prevalence."""

import json
from pathlib import Path

from verificarsite.checks.address import inspect
from verificarsite.validation import parse


def measure(threshold: int) -> dict[str, int]:
    cases = json.loads(Path("tests/fixtures/cases.json").read_text("utf-8"))
    totals = {"TP": 0, "FP": 0, "TN": 0, "FN": 0}
    for group, urls in cases.items():
        for url in urls:
            alert = sum(f.weight for f in inspect(parse(url))) >= threshold
            totals[
                ("T" if alert == (group == "malicious") else "F")
                + ("P" if alert else "N")
            ] += 1
    return totals


if __name__ == "__main__":
    for threshold in (1, 60):
        print(threshold, measure(threshold))
