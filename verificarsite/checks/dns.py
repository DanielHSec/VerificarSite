from ..network import Failure, query
from ..rules import Finding, bi, failed, finding


async def record(host: str, kind: str) -> Finding:
    try:
        records = await query(host, kind)
    except Failure as exc:
        return failed(kind, exc.args[0])
    return finding(kind, ", ".join(records)[:500] or bi("Sem registro.", "No record."))
