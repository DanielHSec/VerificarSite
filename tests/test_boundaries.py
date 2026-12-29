"""A is now calibration. Avoid matching provider labels, keep checking tenants."""

import json
import re
import unicodedata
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


def test_disjoint_frozen_sets():
    import hashlib

    seen = set()
    hosts = set()
    texts = set()
    for group in ["avaliacao", "avaliacao-b", "avaliacao-c"]:
        folder = Path("tests/fixtures") / group
        paths = set()
        for line in folder.with_suffix(".sha256").read_text().splitlines():
            digest, raw = line.split()
            file = Path(raw)
            paths.add(file)
            assert hashlib.sha256(file.read_bytes()).hexdigest() == digest
        assert paths == {
            folder / f for f in ("enderecos.json", "positivas.txt", "negativas.txt")
        }
        values = list(json.loads((folder / "enderecos.json").read_text()).values())
        assert len(values) == 12 and all(len(v) >= 15 for v in values)
        for rows in values:
            for raw in rows:
                host = parse(raw).host.removeprefix("www.")
                if group == "avaliacao-c":
                    assert host not in hosts
                hosts.add(host)
        for name in ["positivas.txt", "negativas.txt"]:
            messages = (folder / name).read_text().splitlines()
            assert len(messages) == 60
            for msg in messages:
                text = re.sub(r"\W", "", unicodedata.normalize("NFKC", msg).casefold())
                if group == "avaliacao-c":
                    assert text and text not in texts
                texts.add(text)
            values.append(messages)
        for rows in values:
            for row in rows:
                key = " ".join(row.casefold().split())
                assert key and key not in seen
                seen.add(key)


@pytest.mark.parametrize(
    "raw, verdict",
    [
        ("bradescoatende.test", "attention"),
        ("serasalimpar.test", "attention"),
        ("sicoobempresas.test", "attention"),
        ("instagramrecurso.test", "attention"),
        ("www.santander.es", "clear"),
        ("santander.es", "clear"),
        ("www.santander.xx", "clear"),
        ("santander.es.fora.test", "attention"),
        ("santander.vercel.app", "attention"),
        ("santanderr.es", "attention"),
        ("login.santander.es", "high"),
        ("santanderpix.es", "high"),
        ("serasarecursos.test", "attention"),
        ("empresasbradesco.test", "attention"),
        ("atendeinstagramseguro.test", "high"),
        ("recurso-caixa.test/pagamento", "clear"),
        ("claro-empresas.test", "clear"),
        ("arquivoempresasteste.test", "clear"),
    ],
)
def test_context_b(raw, verdict):
    t = parse(raw)
    result = report(t, inspect(t), [])
    # Only compare the lexical score. The browser stays neutral for zero points.
    assert result["official"] is None
    assert result["verdict"] == verdict
