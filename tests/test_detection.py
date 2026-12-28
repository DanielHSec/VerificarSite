import asyncio
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from verificarsite.checks import registry
from verificarsite.checks.address import inspect
from verificarsite.rules import failed, finding, report
from verificarsite.validation import parse

URLS = json.loads(Path("tests/fixtures/regressoes12.json").read_text())["urls"]


@pytest.mark.parametrize("i", range(len(URLS)))
def test_regression(i):
    t = parse(URLS[i])
    r = report(t, inspect(t), [])
    assert bool(r["score"]) == (i < 18)
    if i >= 26:
        assert r["official"]


@pytest.mark.parametrize(
    "name",
    [
        "beneficio.test",
        "sacarfgts.test",
        "multa-cnh.test",
        "valoresareceber.test",
        "contanubanksegura.test",
    ],
)
def test_age(name):
    t = parse(name)
    items = inspect(t)
    assert report(t, items, [])["score"] >= 40
    assert (
        report(t, items + [finding("registration", "29", "sinal")], [])["verdict"]
        == "high"
    )


def test_missing_date_and_partial():
    t = parse("teste.com.br")
    with patch.object(
        registry, "data", return_value={"ldhName": t.domain, "events": []}
    ):
        item = asyncio.run(registry.registration(t.domain))
    assert item.state == "falhou"
    for x in [item, failed("body", "size")]:
        r = report(
            t,
            inspect(t) + [x, finding("route", "200")],
            [dict(origin=t.origin, status=200)],
        )
        assert r["coverage"]["failed"] and r["verdict"] == "clear"


def test_official_suffix_is_not_a_competing_brand():
    from verificarsite.checks.http import redirects
    from verificarsite.network import Page

    t = parse("office.com")
    pages = [
        Page(t, 301),
        Page(parse("www.office.com"), 301),
        Page(parse("m365.cloud.microsoft"), 200),
    ]
    assert not redirects(pages)
    r = report(
        t, inspect(t), [dict(origin=p.target.origin, status=p.status) for p in pages]
    )
    assert r["official"]["brand"] == "Microsoft"
    other = parse("pix-nubank.cloud.microsoft")
    assert any(x.weight for x in inspect(other))
