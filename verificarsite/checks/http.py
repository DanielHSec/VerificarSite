from ..network import Page
from ..rules import Finding, bi, failed, finding


def inspect(page: Page, chain: list[Page]) -> list[Finding]:
    return [
        finding("route", str(page.status))
        if 200 <= page.status < 300
        else failed("route", "response", str(page.status)),
        finding("tls", page.tls or bi("HTTP sem TLS.", "HTTP without TLS.")),
        finding(
            "hsts",
            page.header("strict-transport-security")[:180] or bi("Ausente", "Absent"),
        ),
    ]
