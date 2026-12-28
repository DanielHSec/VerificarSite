import json
import re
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


async def registration(domain: str, contacts: list[Finding] | None = None) -> Finding:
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
        if contacts is not None and (mail := abuse_contact(result)):
            contacts.append(finding("abuse", mail))
        raw = next(
            (
                e.get("eventDate")
                for e in result.get("events", [])
                if e.get("eventAction") == "registration"
            ),
            None,
        )
        if not raw:
            return failed("registration_date", "registry")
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


def abuse_contact(record: dict, depth: int = 0) -> str | None:
    """Read only explicit abuse-role mailboxes. Ignore registrant contacts."""
    entities = record.get("entities")
    if depth > 2 or not isinstance(entities, list):
        return None
    for obj in entities[:30]:
        if not isinstance(obj, dict):
            continue
        roles, card = obj.get("roles"), obj.get("vcardArray")
        if (
            isinstance(roles, list)
            and "abuse" in roles
            and isinstance(card, list)
            and len(card) == 2
            and card[0] == "vcard"
            and isinstance(card[1], list)
        ):
            for row in card[1][:40]:
                if (
                    isinstance(row, list)
                    and len(row) == 4
                    and row[0] == "email"
                    and isinstance(row[3], str)
                    and re.fullmatch(
                        r"[A-Za-z0-9_.+-]{1,64}@[A-Za-z0-9.-]{1,180}\.[A-Za-z]{2,24}",
                        row[3],
                    )
                ):
                    return row[3]
        if nested := abuse_contact(obj, depth + 1):
            return nested
    return None
