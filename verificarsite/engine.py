import asyncio
from typing import Any

from .checks import address, content, dns, http, registry, reputation
from .network import TOTAL, Failure, Page, fetch
from .rules import Finding, bi, failed, finding, report
from .validation import parse

PAGE_CHECKS = (*http.CODES, *content.CODES, "security")


async def visit(
    url: str, chain: list[Page], answers: dict[str, list[str]], completed: list[Finding]
) -> list[Finding]:
    try:
        page = await fetch(url, chain, answers=answers)
    except Failure as exc:
        detail = str(exc.args[1]) if len(exc.args) > 1 else ""
        failed_items = [failed(code, exc.args[0], detail) for code in PAGE_CHECKS]
        if exc.args[0] == "certificate":
            reasons = {
                "10": bi(
                    "Expirado segundo o relógio local",
                    "Expired according to local clock",
                ),
                "18": bi("Certificado autoassinado", "Self-signed certificate"),
                "62": bi("Nome incorreto", "Hostname mismatch"),
                "64": bi("IP incorreto", "IP mismatch"),
                "9": bi(
                    "Ainda não válido. Confira o relógio.",
                    "Not yet valid. Check local clock.",
                ),
            }
            reason = reasons.get(
                detail,
                bi(
                    "Cadeia de confiança não confirmada.",
                    "Trust chain could not be verified.",
                ),
            )
            failed_items.insert(
                0,
                finding(
                    "certificate",
                    reason,
                    "sinal" if detail in {"10", "18", "62", "64"} else "informativo",
                ),
            )
        return failed_items
    completed.extend(http.inspect(page))
    completed.extend(content.inspect(page))
    if page.partial:
        completed.append(failed("body", "size"))
    if page.target.scheme == "https":
        completed.append(await http.security(page.target.origin))
    else:
        completed.append(failed("security", "blocked"))
    return completed


async def analyze(raw: str) -> dict[str, Any]:
    t = parse(raw)
    items = address.inspect(t)
    chain: list[Page] = []
    answers: dict[str, list[str]] = {}
    if t.blocked:
        codes = () if t.literal else ("A", "AAAA", *dns.TYPES, "registration")
        items.extend(failed(k, "blocked") for k in (*codes, *PAGE_CHECKS))
    else:
        contacts: list[Finding] = []
        jobs: dict[str, asyncio.Task[Finding]] = {}
        if not t.literal:
            jobs = {k: asyncio.create_task(dns.record(t.domain, k)) for k in dns.TYPES}
            jobs["registration"] = asyncio.create_task(
                registry.registration(t.domain, contacts)
            )
            if reputation.enabled():
                jobs["reputation"] = asyncio.create_task(reputation.lookup(t.domain))
        completed: list[Finding] = []
        site = asyncio.create_task(visit(t.url, chain, answers, completed))
        _, pending = await asyncio.wait([*jobs.values(), site], timeout=TOTAL)
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        if not t.literal:
            for kind in ("A", "AAAA"):
                items.append(
                    dns.summary(kind, answers[kind])
                    if kind in answers
                    else failed(kind, "dns")
                )
        items.extend(
            failed(k, "timeout") if v in pending else v.result()
            for k, v in jobs.items()
        )
        items.extend(contacts)
        if site in pending:
            done = {f.id for f in completed}
            items.extend(completed)
            items.extend(failed(k, "timeout") for k in PAGE_CHECKS if k not in done)
        else:
            items.extend(site.result())
        seen = {f.id for f in items if f.weight}
        items.extend(f for f in http.redirects(chain) if f.id not in seen)
    return report(
        t,
        items,
        [
            {"origin": p.target.origin, "domain": p.target.domain, "status": p.status}
            for p in chain
        ],
    )
