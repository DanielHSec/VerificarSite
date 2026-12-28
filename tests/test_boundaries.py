"""A is now calibration. Avoid matching provider labels, keep checking tenants."""

import json
from pathlib import Path

import pytest

from verificarsite.checks.address import inspect
from verificarsite.rules import report
from verificarsite.validation import parse

PREVIOUS = json.loads(Path("docs/avaliacao-120.json").read_text())["errors"]


@pytest.mark.parametrize(
    "raw,alarm",
    [
        (s, errors == ["unknown"])
        for group, _, s, errors in PREVIOUS
        if group not in ("positivas", "negativas")
    ]
    + [
        ("bradesco-login.github.io", True),
        ("www.detran.pe.gov.br.site.test", True),
        ("conta-nubank.gov.br", True),
        ("github-login.example.test", True),
        ("arquivo.github.io", False),
        ("repositorio.sites.google.com", False),
        ("servico.sefaz.rj.gov.br", False),
        ("taxa-fgts.web.app", True),
    ],
)
def test_boundaries(raw, alarm):
    t = parse(raw)
    r = report(t, inspect(t), [])
    assert (r["verdict"] in {"attention", "high"}) == alarm
    if raw.endswith(("github.io", "sites.google.com", "web.app")):
        assert not r["official"]
