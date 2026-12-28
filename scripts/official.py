"""Manual observation of nine documented origins. Never accepts input URLs."""

import asyncio

from verificarsite.engine import analyze

DOMAINS = (
    "gmail.com",
    "google.pt",
    "office.com",
    "bancodobrasil.com.br",
    "itau.com.br",
    "bradesco.com.br",
    "santander.com.br",
    "bb.com.br",
    "nubank.com.br",
)


async def run() -> None:
    for domain in DOMAINS:
        result = await analyze("https://" + domain + "/")
        print(
            "official-run",
            domain,
            result["verdict"],
            result["score"],
            bool(result["official"]),
            ",".join(str(p["status"]) for p in result["chain"]) or "-",
            ",".join(f["id"] for f in result["findings"] if f["weight"]) or "-",
            ",".join(result["coverage"]["failed"]) or "-",
            flush=True,
        )
        await asyncio.sleep(7)


if __name__ == "__main__":
    asyncio.run(run())
