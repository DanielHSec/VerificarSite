import pytest

from verificarsite.checks.address import inspect
from verificarsite.rules import failed, finding, report
from verificarsite.validation import parse


@pytest.mark.parametrize(
    "name",
    [
        "itau.com.br",
        "bradesco.com.br",
        "santander.com.br",
        "bb.com.br",
        "nubank.com.br",
        "gmail.com",
        "google.pt",
        "office.com",
        "bancodobrasil.com.br",
    ],
)
def test_official_blocked(name):
    t = parse(name)
    data = report(
        t,
        inspect(t)
        + [failed("route", "robots", "403"), failed("sensitive", "response")],
        [dict(origin=t.origin, status=403)],
    )
    assert (
        data["official"]["source"].startswith("https://")
        and data["official"]["verified"]
    )
    assert data["label"]["pt"].startswith("Endereço oficial")
    assert data["coverage"]["failed"]
    assert (
        report(t, inspect(t) + [finding("certificate", "18", "sinal")], [])["verdict"]
        == "attention"
    )


@pytest.mark.parametrize(
    "name",
    [
        "sites.google.com",
        "docs.google.com",
        "forms.gle",
        "abc.github.io",
        "abc.vercel.app",
        "office.com.pagina.test",
        "user@office.com",
    ],
)
def test_no_approval(name):
    t = parse(name)
    assert not report(t, inspect(t), [])["official"]


def test_escape():
    t = parse("office.com")
    for chain in [
        [dict(origin=t.origin, status=301)],
        [
            dict(origin=t.origin, status=302),
            dict(origin="https://other.test", status=200),
        ],
    ]:
        assert not report(t, inspect(t), chain)["official"]
