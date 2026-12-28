from ..rules import Finding, finding
from ..validation import Target


def inspect(t: Target) -> list[Finding]:
    out = []
    if t.credentials:
        out.append(finding("credentials", "…@" + t.host, "sinal"))
    if t.port not in (80, 443):
        out.append(finding("port", str(t.port), "sinal"))
    out.append(finding("idn", t.host, "informativo" if "xn--" in t.host else "ok"))
    return out
