"""Frozen evaluation with historical regression gates. URLs are strings, never navigation targets."""

import argparse
import hashlib
import json
import os
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright

from verificarsite.catalog import BRANDS
from verificarsite.checks.address import inspect
from verificarsite.rules import report
from verificarsite.validation import parse

from .pages import build

ROOT = Path("tests/fixtures/avaliacao")
ATTACK = {"inicio", "fim", "hifen", "subdominio", "visual", "tema", "hospedagem"}
BENIGN = {"empresa", "governo", "noticia", "internacional", "compartilhado"}
COLLECT = """([kind,rows])=>rows.map(raw=>{
 try{
 const result=readers.get(kind)(raw);
 render(result,false);
 const title=document.querySelector('#result h1');
 const color=getComputedStyle(title).color;
 const green=getComputedStyle(document.documentElement).getPropertyValue('--clear').trim();
 const ref=document.createElement("span");ref.style.color=green;
 return {decision:result.verdict,green:!result.official&&(color===ref.style.color||result.verdict==='clear'),
 vector:[result.domain,result.score,result.findings.filter(x=>x.weight).map(x=>x.id).sort(),result.official]};
 }catch{return {decision:'error',green:false,vector:null}}
})"""


def evaluate(page, root=ROOT):
    for line in root.with_suffix(".sha256").read_text().splitlines():
        digest, path = line.split()
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    groups = json.loads((root / "enderecos.json").read_text())
    assert set(groups) == ATTACK | BENIGN and all(
        len(rows) >= 15 for rows in groups.values()
    )
    assert len({s for rows in groups.values() for s in rows}) == sum(
        map(len, groups.values())
    )
    groups["catalogo"] = sorted({v for domains in BRANDS.values() for v in domains})
    for key in ("positivas", "negativas"):
        groups[key] = (root / (key + ".txt")).read_text().splitlines()
        assert len(set(groups[key])) == len(groups[key]) == 60
    assert not set(groups["positivas"]) & set(groups["negativas"])
    page.evaluate("loadLexical()")
    counts = {}
    passed = True
    problems = []
    total = Counter()
    for key, rows in groups.items():
        positive = key in ATTACK or key == "positivas"
        kind = "message" if key in ("positivas", "negativas") else "url"
        answers = page.evaluate(COLLECT, [kind, rows])
        assert len(answers) == len(rows)
        tally = Counter(r["decision"] for r in answers)
        n = len(rows)
        alarms = tally["attention"] + tally["high"]
        counts[key] = [
            n,
            tally["high"],
            tally["attention"],
            n - alarms if positive else alarms,
        ]
        for i, (raw, r) in enumerate(zip(rows, answers, strict=True), 1):
            errors = []
            if r["decision"] == "error":
                errors.append("leitura")
            if r["green"]:
                total["green"] += 1
                errors.append("verde")
            if (r["decision"] in {"attention", "high"}) != positive:
                errors.append(r["decision"])
            if kind == "url":
                t = parse(raw)
                py = report(t, inspect(t), [])
                vector = [
                    py["domain"],
                    py["score"],
                    sorted(f["id"] for f in py["findings"] if f["weight"]),
                    py["official"],
                ]
                if (
                    key in BENIGN
                    and py["official"]
                    and r["decision"] in {"attention", "high"}
                ):
                    errors.append("oficial")
                    passed = False
                if vector != r["vector"]:
                    errors.append("paridade")
                    passed = False
            if errors:
                problems.append([key, i, raw, errors])
        passed &= tally["error"] == 0
        if key in ATTACK:
            passed &= 10 * alarms >= 7 * n
            total["attack"] += n
            total["detected"] += alarms
        elif key in BENIGN:
            total["benign"] += n
            total["high"] += tally["high"]
            total["attention"] += tally["attention"]
        elif key == "catalogo":
            passed &= alarms == 0
        elif key == "positivas":
            passed &= alarms * 100 >= 80 * n
        else:
            passed &= alarms * 10 <= n
    passed &= (
        total["green"] == 0
        and total["high"] * 100 <= total["benign"]
        and total["attention"] * 20 <= total["benign"]
        and total["detected"] * 100 >= total["attack"] * 85
    )
    return dict(passed=passed, counts=counts, errors=problems, total=dict(total))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", choices=["a", "b", "c", "d"], default="a")
    args = parser.parse_args()
    root = ROOT if args.sample == "a" else ROOT.with_name(f"avaliacao-{args.sample}")
    with (
        TemporaryDirectory() as directory,
        sync_playwright() as p,
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Quiet, directory=directory)
        ) as srv,
    ):
        build(Path(directory))
        Thread(target=srv.serve_forever, daemon=True).start()
        origin = f"http://127.0.0.1:{srv.server_port}/"
        browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page(service_workers="block")
        page.route(
            "**/*",
            lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort(),
        )
        page.goto(origin)
        result = evaluate(page, root)
        browser.close()
        srv.shutdown()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if not result["passed"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
