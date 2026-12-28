import asyncio
from typing import Any

from .checks import address, content, dns, http, registry
from .network import TOTAL, Failure, Page, fetch
from .rules import Finding, failed, report
from .validation import parse

PAGE_CHECKS = ("route", "tls", "hsts", "refresh")


async def visit(url: str, chain: list[Page]) -> list[Finding]:
    try:
        page = await fetch(url, chain)
        return http.inspect(page, chain) + content.inspect(page)
    except Failure as exc:
        detail = str(exc.args[1]) if len(exc.args) > 1 else ""
        return [failed(code, exc.args[0], detail) for code in PAGE_CHECKS]


async def analyze(raw: str) -> dict[str, Any]:
    t = parse(raw)
    items = address.inspect(t)
    chain: list[Page] = []
    dns_types = () if t.literal else ("A", "AAAA")
    if t.blocked:
        items.extend(
            failed(k, "blocked") for k in (*dns_types, "registration", *PAGE_CHECKS)
        )
    else:
        jobs = {
            kind: asyncio.create_task(dns.record(t.host, kind)) for kind in dns_types
        }
        if not t.literal:
            jobs["registration"] = asyncio.create_task(registry.registration(t.domain))
        site = asyncio.create_task(visit(t.url, chain))
        _, pending = await asyncio.wait([*jobs.values(), site], timeout=TOTAL)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        items.extend(
            failed(k, "timeout") if v in pending else v.result()
            for k, v in jobs.items()
        )
        items.extend(
            [failed(k, "timeout") for k in PAGE_CHECKS]
            if site in pending
            else site.result()
        )
    return report(
        t,
        items,
        [
            {"origin": p.target.origin, "domain": p.target.domain, "status": p.status}
            for p in chain
        ],
    )
