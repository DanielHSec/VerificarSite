"""Source-backed identities. Shared content cannot inherit the platform's status."""

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .validation import Target, under

CONFIG = json.loads(Path(__file__).parent.joinpath("brands.json").read_text("utf-8"))
BRANDS = {
    key: tuple(urlsplit(url).netloc.removeprefix("www.") for url in urls)
    for key, urls in CONFIG["sources"].items()
}
ALIASES = {
    alias: key for key in BRANDS for alias in (key, *CONFIG["aliases"].get(key, []))
}
COMMON = set(CONFIG["common"])
LURES = set(CONFIG["lures"])


def owners(host: str) -> set[str]:
    return {k for k, v in BRANDS.items() if under(host, v)}


SHARED = tuple(CONFIG["shared"])
CATALOG = {
    domain: {
        "brand": CONFIG["names"].get(key, key.capitalize()),
        "source": CONFIG["references"].get(domain, source),
        "verified": CONFIG["catalog_review"],
    }
    for key, domains in BRANDS.items()
    for domain, source in zip(domains, CONFIG["sources"][key], strict=True)
    if urlsplit(source).path in ("", "/")
}


def official_suffix(host: str) -> str:
    return max((name for name in CATALOG if under(host, (name,))), key=len, default="")


def recognize(target: Target, chain: list[dict[str, Any]]) -> dict[str, str] | None:
    if target.blocked or (chain and chain[-1]["status"] in {301, 302, 303, 307, 308}):
        return None
    match = None
    for host in [
        target.host,
        *(urlsplit(hop["origin"]).hostname or "" for hop in chain),
    ]:
        if under(host, SHARED):
            return None
        domain = official_suffix(host)
        if not domain or (match and match["brand"] != CATALOG[domain]["brand"]):
            return None
        match = match or CATALOG[domain]
    return match
