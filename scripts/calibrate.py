"""Replay URL and normalized evidence only. Impressions never reach the network."""

import argparse
import json
from collections import Counter
from pathlib import Path

from verificarsite.checks import address, content, http
from verificarsite.network import Page
from verificarsite.rules import failed, report
from verificarsite.validation import parse

ROOT = Path("tests/fixtures/calibration")


def replay(raw: str, case: dict) -> dict:
    target = parse(raw)
    final = parse(case["redirect"]) if "redirect" in case else target
    body = "<title>" + case.get("title", "Portal") + "</title>" + case.get("markup", "")
    page = Page(final, 200, {"content-type": ["text/html"]}, body.encode(), "TLSv1.3")
    chain = [Page(target, 301), page] if target != final else [page]
    items = address.inspect(target) + content.inspect(page) + http.redirects(chain)
    if "failure" in case:
        items.append(failed(case["failure"], "timeout"))
    return report(target, items, [])


def measure(split: str) -> dict:
    cases = json.loads((ROOT / (split + ".json")).read_text("utf-8"))
    records = json.loads((ROOT / "evidence.json").read_text("utf-8"))
    totals = {}
    for kind, urls in cases.items():
        totals[kind] = dict(
            Counter(replay(raw, records.get(raw, {}))["verdict"] for raw in urls)
        )
    return totals


def passed(data: dict) -> bool:
    good, bad = data["legitimate"], data["imitation"]
    return (
        not good.get("high")
        and 20 * good.get("attention", 0) <= sum(good.values())
        and 100 * (bad.get("attention", 0) + bad.get("high", 0))
        >= 85 * sum(bad.values())
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=["fit", "holdout"])
    args = parser.parse_args()
    data = measure(args.split)
    print(args.split, data)
    if args.split == "holdout" and not passed(data):
        raise SystemExit(1)
