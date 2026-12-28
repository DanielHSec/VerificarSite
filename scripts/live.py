"""Manual single pass over the pinned legitimate sample. Never accepts a URL."""

import asyncio
import json
import os
from pathlib import Path

from verificarsite.engine import analyze


async def main() -> None:
    if os.getenv("CI") or os.getenv("VERIFICARSITE_VT"):
        raise SystemExit("Use apenas localmente, sem reputação externa.")
    for split in ("fit", "holdout"):
        path = Path("tests/fixtures/calibration", split + ".json")
        for raw in json.loads(path.read_text("utf-8"))["legitimate"]:
            result = await analyze(raw)
            print(
                json.dumps(
                    [result["host"], result["verdict"], result["coverage"]["failed"]]
                ),
                flush=True,
            )
            await asyncio.sleep(6)


if __name__ == "__main__":
    asyncio.run(main())
