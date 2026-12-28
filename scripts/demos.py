"""Generate recorded synthetic demonstrations. Run from project root as a module."""

import json
from pathlib import Path

from verificarsite.checks import address, content, dns, http
from verificarsite.network import Page
from verificarsite.rules import bi, failed, finding, report
from verificarsite.validation import parse


def build(site: dict) -> dict:
    t = parse(site["host"])
    chain = [Page(t, site["status"])]
    if "final" in site:
        chain.append(Page(parse(site["final"]), 200))
    page = chain[-1]
    page.headers = {
        "content-type": ["text/html"],
        "x-content-type-options": ["nosniff"],
        "strict-transport-security": ["max-age=31536000"],
    }
    page.tls = (
        f"TLSv1.3 · Demo CA · {page.target.host} · 2026-01-01 GMT – 2027-01-01 GMT"
    )
    body = f"<title>{site['title']}</title>"
    if "form" in site:
        body += f'<form action="{site["form"]}"><input type=password></form>'
    page.body = body.encode()
    items = address.inspect(t)
    items.extend(
        dns.summary(k, {"A": ["192.0.2.14"], "NS": ["ns1.demo.test."]}.get(k, []))
        for k in ("A", "AAAA", *dns.TYPES)
    )
    age = site["age"]
    items.append(
        failed("registration", "timeout")
        if site.get("timeout")
        else finding(
            "registration",
            bi(f"{age} dias", f"{age} days"),
            "sinal" if age < 30 else "informativo",
        )
    )
    items += (
        http.inspect(page)
        + content.inspect(page)
        + [finding("security", "HTTP 404")]
        + http.redirects(chain)
    )
    return report(
        t,
        items,
        [
            {"origin": p.target.origin, "status": p.status, "domain": p.target.domain}
            for p in chain
        ],
        demo=True,
    )


def fixtures() -> list[dict]:
    return [
        build(s)
        for s in json.loads(Path("tests/fixtures/sites.json").read_text("utf-8"))
    ]


if __name__ == "__main__":
    Path("verificarsite/static/demos.json").write_text(
        json.dumps(fixtures(), ensure_ascii=False, indent=2) + "\n", "utf-8"
    )
