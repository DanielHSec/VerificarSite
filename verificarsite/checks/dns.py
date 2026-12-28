from ..network import Failure, query
from ..rules import Finding, bi, failed, finding

TYPES = ("NS", "MX", "CAA", "SPF", "DMARC", "DNSSEC")


async def record(host: str, kind: str) -> Finding:
    name = "_dmarc." + host if kind == "DMARC" else host
    rr = {"DNSSEC": "DS", "SPF": "TXT", "DMARC": "TXT"}.get(kind, kind)
    try:
        records = await query(name, rr)
    except Failure as exc:
        return failed(kind, exc.args[0])
    if kind in ("SPF", "DMARC"):
        prefix = "v=spf1" if kind == "SPF" else "v=dmarc1"
        records = [r for r in records if r.strip('"').lower().startswith(prefix)]
    return summary(kind, records)


def summary(kind: str, records: list[str]) -> Finding:
    return finding(kind, ", ".join(records)[:500] or bi("Sem registro.", "No record."))
