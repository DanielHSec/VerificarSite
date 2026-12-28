"""Bounded local batches, always in input order. Never export raw URLs to CSV."""

import asyncio
import csv
import io
from pathlib import Path
from typing import Any

from .engine import analyze


async def load(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise ValueError
    with path.open("rb") as file:
        data = file.read(45001)
    lines = [s.strip() for s in data.decode("utf-8-sig").splitlines() if s.strip()]
    if (
        len(data) > 45000
        or not 1 <= len(lines) <= 20
        or any(len(s) > 2048 for s in lines)
    ):
        raise ValueError
    slots = asyncio.Semaphore(2)

    async def run(raw: str) -> dict[str, Any]:
        async with slots:
            try:
                return await analyze(raw)
            except ValueError:
                return {"error": {"code": "url"}}
            except Exception:
                return {"error": {"code": "internal"}}

    return list(await asyncio.gather(*(run(s) for s in lines)))


def cell(value: str) -> str:
    return (
        "'" + value
        if value.lstrip().startswith(("=", "+", "-", "@"))
        or value.startswith(("\r", "\t", "\n"))
        else value
    )


def csv_text(rows: list[dict[str, Any]]) -> str:
    output = io.StringIO(newline="")
    w = csv.writer(output, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writerow(["row", "domain", "verdict", "score", "error"])
    for i, row in enumerate(rows, 1):
        w.writerow(
            cell(str(s))
            for s in [
                i,
                row.get("domain", ""),
                row.get("verdict", ""),
                row.get("score", ""),
                row.get("error", {}).get("code", ""),
            ]
        )
    return output.getvalue()
