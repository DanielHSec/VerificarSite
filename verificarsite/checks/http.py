from ..network import Failure, Page, fetch
from ..rules import Finding, bi, failed, finding
from . import address

HEADERS = {
    "hsts": "strict-transport-security",
    "csp": "content-security-policy",
    "nosniff": "x-content-type-options",
    "referrer": "referrer-policy",
}
CODES = ("route", "tls", *HEADERS, "framing", "cookies")
ABSENT = bi("Ausente", "Absent")


def redirects(chain: list[Page]) -> list[Finding]:
    items: list[Finding] = []
    seen: set[str] = set()
    for prev, page in zip(chain, chain[1:]):
        if (
            prev.target.domain != page.target.domain
            and "changed" not in seen
            and not (
                address.owners(prev.target.host) & address.owners(page.target.host)
            )
        ):
            items.append(
                finding(
                    "changed", prev.target.domain + " → " + page.target.domain, "sinal"
                )
            )
            seen.add("changed")
        if (
            prev.target.scheme == "https"
            and page.target.scheme == "http"
            and "downgrade" not in seen
        ):
            items.append(
                finding(
                    "downgrade",
                    prev.target.origin + " → " + page.target.origin,
                    "sinal",
                )
            )
            seen.add("downgrade")
        if page.target.host != prev.target.host:
            for f in address.inspect(page.target):
                if f.weight and f.id not in seen:
                    items.append(f)
                    seen.add(f.id)
    return items


def inspect(page: Page) -> list[Finding]:
    out = [
        finding("route", str(page.status))
        if 200 <= page.status < 300
        else failed(
            "route", "robots" if page.status == 403 else "response", str(page.status)
        ),
        finding("tls", page.tls or bi("HTTP sem TLS.", "HTTP without TLS.")),
    ]
    for code, header in HEADERS.items():
        value = page.header(header)
        if code == "csp":
            value = ", ".join(
                p.strip().split()[0][:40] for p in value.split(";") if p.strip()
            )
        out.append(finding(code, value[:180] or ABSENT))
    frame = page.header("x-frame-options")[:80]
    if "frame-ancestors" in page.header("content-security-policy").lower():
        frame += " CSP frame-ancestors"
    out.append(finding("framing", frame.strip() or ABSENT))
    cookies = [
        {x.strip().split("=", 1)[0].lower() for x in cookie.split(";")[1:]}
        for cookie in page.headers.get("set-cookie", [])
    ]
    attrs = " · ".join(
        f"{name} {sum(name.lower() in attrs for attrs in cookies)}/{len(cookies)}"
        for name in ("Secure", "HttpOnly", "SameSite")
    )
    out.append(finding("cookies", attrs if cookies else ABSENT))
    return out


async def security(origin: str) -> Finding:
    try:
        page = await fetch(origin + "/.well-known/security.txt", follow=False)
        if page.partial:
            raise Failure("size")
        if page.status == 404:
            return finding("security", "HTTP 404")
        if page.status != 200 or not page.header("content-type").lower().startswith(
            "text/plain"
        ):
            return failed("security", "response", str(page.status))
        contact = any(
            line.lower().startswith(b"contact:") for line in page.body.splitlines()
        )
        return finding(
            "security",
            "Contact" if contact else bi("Sem campo Contact.", "No Contact field."),
        )
    except Failure as exc:
        return failed("security", exc.args[0])
