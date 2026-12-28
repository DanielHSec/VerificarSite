import asyncio
import json
from unittest.mock import patch

import pytest

from verificarsite import batch, cli


def test_batch(tmp_path, capsys):
    path = tmp_path / "batch.txt"
    path.write_text("nubank-pix.test\n127.1\nloja.test\n")
    with (
        patch("sys.argv", ["verificarsite", "--lote", str(path), "--json"]),
        patch("verificarsite.network.query") as dns,
    ):
        assert cli.main() == 4
        rows = json.loads(capsys.readouterr().out)
        assert (
            rows[0]["verdict"] == "high"
            and rows[1] == {"error": {"code": "url"}}
            and rows[2]["verdict"] == "unknown"
        )
        dns.assert_not_called()
    for text in ["", ("a.test\n" * 21), "A" * 50000]:
        path.write_text(text)
        with pytest.raises(ValueError):
            asyncio.run(batch.load(path))


def test_concurrency(tmp_path):
    n = peak = 0

    async def check(raw):
        nonlocal n, peak
        n += 1
        peak = max(n, peak)
        await asyncio.sleep(0.02)
        n -= 1
        return {"domain": "=evil", "verdict": "attention", "score": 1}

    p = tmp_path / "lista"
    p.write_text("a.test\n" * 6)
    with patch("verificarsite.batch.analyze", side_effect=check):
        rows = asyncio.run(batch.load(p))
    assert peak == 2 and len(rows) == 6
    for s in ("=x", "+x", "-x", "@x", "\t=x", " =abc", "\r@x"):
        assert batch.cell(s).startswith("'")
    assert "'=evil" in batch.csv_text(rows)
