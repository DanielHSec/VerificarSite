import json
from datetime import UTC, datetime

from ..network import Failure, fetch
from ..rules import Finding, bi, failed, finding


async def data(url: str) -> dict:
    page = await fetch(url, follow=False)
    if page.partial:
        raise Failure("size")
    if page.status != 200:
        raise Failure("quota" if page.status == 429 else "registry")
    result = json.loads(page.body)
    if not isinstance(result, dict):
        raise Failure("response")
    return result


async def registration(domain: str) -> Finding:
    try:
        base = "https://rdap.registro.br/"
        if not domain.endswith(".br"):
            bootstrap = await data("https://data.iana.org/rdap/dns.json")
            suffix = domain.split(".")[-1]
            base = next(
                server
                for names, servers in bootstrap["services"]
                if suffix in names
                for server in servers
                if server.startswith("https://")
            )
        result = await data(base.rstrip("/") + "/domain/" + domain)
        if result["ldhName"].lower().rstrip(".") != domain:
            return failed("registration", "registry")
        raw = next(
            e["eventDate"]
            for e in result["events"]
            if e["eventAction"] == "registration"
        )
        age = (datetime.now(UTC) - datetime.fromisoformat(raw)).days
        if age < 0:
            return failed("registration", "registry")
        return finding(
            "registration",
            bi(f"{domain} · {age} dias", f"{domain} · {age} days"),
            "sinal" if age < 30 else "informativo",
        )
    except Failure as exc:
        return failed("registration", exc.args[0])
    except (
        ValueError,
        StopIteration,
        KeyError,
        TypeError,
        AttributeError,
        OverflowError,
        RecursionError,
    ):
        return failed("registration", "registry")
