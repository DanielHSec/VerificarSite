"""Optional personal use only. Never submit URLs, follow redirects or log keys."""

import json
import os

from ..network import VT, Failure, fetch
from ..rules import Finding, failed, finding


def enabled() -> bool:
    return bool(os.getenv("VT_API_KEY")) and os.getenv("VERIFICARSITE_VT") == "personal"


async def lookup(domain: str) -> Finding:
    try:
        page = await fetch(
            VT + "/api/v3/domains/" + domain, follow=False, key=os.environ["VT_API_KEY"]
        )
        if page.partial:
            raise Failure("size")
        if page.status != 200:
            return failed("reputation", "quota" if page.status == 429 else "response")
        stats = json.loads(page.body)["data"]["attributes"]["last_analysis_stats"]
        malicious = int(stats["malicious"])
        total = sum(stats.values())
        if total <= 0 or malicious < 0 or malicious > total:
            raise ValueError
        return finding(
            "reputation",
            f"VirusTotal · {malicious}/{total}",
            "sinal" if malicious else "informativo",
        )
    except Failure as exc:
        return failed("reputation", exc.args[0])
    except (
        ValueError,
        KeyError,
        AttributeError,
        TypeError,
        OverflowError,
        RecursionError,
    ):
        return failed("reputation", "response")
