import asyncio
import json
from unittest.mock import patch

import pytest

from scripts.demos import fixtures
from verificarsite.checks import address, content, http, registry, reputation
from verificarsite.engine import analyze
from verificarsite.network import Failure, Page
from verificarsite.validation import parse


def test_recorded():
    assert fixtures() == json.load(
        open("verificarsite/static/demos.json", encoding="utf-8")
    )
    assert [d["verdict"] for d in fixtures()] == ["high", "attention", "clear"]


@pytest.mark.parametrize(
    "raw,rule",
    [
        ("аррӏе.com", "homograph"),
        ("аpple.test", "mixed"),
        ("nunbank.test", "typo"),
        ("pix.nubank.test", "lure"),
        ("gov.br.test", "brand"),
        ("bit.ly", "short"),
        ("8.8.8.8", "ip"),
        ("site.test/%2520", "encoded"),
        ("site.test:8080", "port"),
    ],
)
def test_rules(raw, rule):
    assert any(f.id == rule and f.weight for f in address.inspect(parse(raw)))


def test_psl_boundaries():
    assert parse("login.banco.com.br").domain == "banco.com.br"
    assert parse("blog.loja.github.io").domain == "loja.github.io"
    for raw in [
        "www.itau.com.br/pix",
        "nubank.com.br",
        "www.gov.br",
        "www.correios.com.br",
        "www.google.com",
    ]:
        assert sum(f.weight for f in address.inspect(parse(raw))) == 0


@pytest.mark.parametrize(
    "body",
    [
        "<form action='//outro.test'><input type=password>",
        "<base href='https://outro.test'><form action='/pay'><input autocomplete=cc-number>",
        "<form action='http://site.test'><input name=cvv>",
        "<form id=f><button formaction='https://x.test'>ok</button></form><input form=f type=password>",
    ],
)
def test_form(body):
    page = Page(parse("site.test"), 200, {"content-type": ["text/html"]}, body.encode())
    assert any(f.id == "sensitive" and f.weight == 65 for f in content.inspect(page))


def test_content_and_hygiene():
    page = Page(
        parse("http://site.test"),
        200,
        {
            "content-type": ["text/html"],
            "set-cookie": ["name=secret; Secure; HttpOnly"],
        },
        b"<iframe hidden></iframe><meta http-equiv=Refresh><title>Itau</title>",
    )
    assert {f.id for f in content.inspect(page) if f.weight} == {
        "refresh",
        "title",
        "hidden",
    }
    assert "secret" not in str(http.inspect(page))
    assert all(f.weight == 0 for f in http.inspect(page))
    assert {f.id for f in http.redirects([Page(parse("other.test"), 301), page])} == {
        "downgrade",
        "changed",
    }


def test_rdap_br_and_bootstrap():
    with patch.object(
        registry,
        "data",
        return_value={
            "ldhName": "empresa.com.br",
            "events": [
                {"eventAction": "registration", "eventDate": "2000-01-01T00:00:00Z"}
            ],
        },
    ) as get:
        assert asyncio.run(registry.registration("empresa.com.br")).weight == 0
        get.assert_awaited_once_with("https://rdap.registro.br/domain/empresa.com.br")
    with patch.object(
        registry,
        "data",
        side_effect=[{"services": [[["com"], ["https://rdap.test/"]]]}, {}],
    ) as get:
        assert asyncio.run(registry.registration("site.com")).state == "falhou"
        assert get.await_args.args == ("https://rdap.test/domain/site.com",)


def test_downstream_outage():
    with (
        patch("verificarsite.network.query", side_effect=Failure("dns")),
        patch("verificarsite.checks.dns.query", side_effect=Failure("dns")),
    ):
        for host, verdict in [
            ("site.com.br", "unknown"),
            ("nubank-pix.com.br", "high"),
        ]:
            data = asyncio.run(analyze(host))
            assert data["verdict"] == verdict
            assert {"A", "AAAA", "registration", "tls", "sensitive"} <= set(
                data["coverage"]["failed"]
            )


def test_healthy_fixture_and_rdap_outage():
    async def mock_query(host, kind):
        return ["93.184.216.34"] if kind == "A" else []

    async def exchange(target, ip, key):
        if target.path.endswith("security.txt"):
            return Page(target, 404)
        if target.host == "rdap.registro.br":
            return Page(
                target,
                200,
                body=b'{"ldhName":"escola.com.br","events":[{"eventAction":"registration","eventDate":"2005-01-01T11:00:00Z"}]}',
            )
        return Page(
            target,
            200,
            {"content-type": ["text/html"]},
            b"<title>Home</title>",
            tls="TLSv1.3",
        )

    with (
        patch("verificarsite.network.query", mock_query),
        patch("verificarsite.checks.dns.query", mock_query),
        patch("verificarsite.network.exchange", exchange),
    ):
        assert asyncio.run(analyze("escola.com.br"))["verdict"] == "clear"
        with patch.object(registry, "data", side_effect=Failure("timeout")):
            data = asyncio.run(analyze("escola.com.br"))
            assert data["verdict"] == "unknown" and data["coverage"]["failed"] == [
                "registration"
            ]


def test_reputation_opt_in(monkeypatch):
    assert not reputation.enabled()
    monkeypatch.setenv("VT_API_KEY", "fixture")
    assert not reputation.enabled()
    monkeypatch.setenv("VERIFICARSITE_VT", "personal")
    assert reputation.enabled()
    page = Page(
        parse("api.test"),
        200,
        body=b'{"data":{"attributes":{"last_analysis_stats":{"malicious":2,"harmless":10}}}}',
    )
    with patch.object(reputation, "fetch", return_value=page) as fetch:
        assert asyncio.run(reputation.lookup("site.test")).weight == 45
        fetch.assert_awaited_once_with(
            "https://www.virustotal.com/api/v3/domains/site.test",
            follow=False,
            key="fixture",
        )


def test_schema():
    from pathlib import Path

    from jsonschema import Draft202012Validator

    schema = json.loads(Path("docs/report-v1.schema.json").read_text("utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    for result in [*fixtures(), asyncio.run(analyze("site.test"))]:
        validator.validate(result)


def test_slow_optional_check_keeps_completed_evidence(monkeypatch):
    monkeypatch.setattr("verificarsite.engine.TOTAL", 0.05)

    async def slow(origin):
        await asyncio.sleep(2)

    page = Page(
        parse("https://8.8.8.8"),
        200,
        {"content-type": ["text/html"]},
        b'<form action="http://pay.test"><input type=password>',
        "TLSv1.3",
    )
    with (
        patch("verificarsite.engine.fetch", return_value=page),
        patch.object(http, "security", slow),
    ):
        data = asyncio.run(analyze("https://8.8.8.8"))
        assert data["coverage"]["failed"] == ["security"]
        assert data["verdict"] == "high"


def test_hostile_terminal_characters():
    page = Page(parse("site.test"), 200, {"referrer-policy": ["\x1b[31m\u202eevil"]})
    evidence = next(f.evidence["pt"] for f in http.inspect(page) if f.id == "referrer")
    assert "\x1b" not in evidence and "\u202e" not in evidence


def test_partial_html_retains_positive_evidence():
    page = Page(
        parse("https://8.8.8.8"),
        200,
        {"content-type": ["text/html"]},
        b'<form action="https://outro.test"><input type=password></form>',
        "TLSv1.3",
        True,
    )
    from verificarsite.rules import finding

    with (
        patch("verificarsite.engine.fetch", return_value=page),
        patch.object(http, "security", return_value=finding("security", "404")),
    ):
        result = asyncio.run(analyze(page.target.url))
        assert result["verdict"] == "high" and result["coverage"]["failed"] == ["body"]
        assert any(
            f["id"] == "tls" and f["evidence"]["pt"] == "TLSv1.3"
            for f in result["findings"]
        )


def test_only_abuse_contacts():
    fields = [["email", {}, "text", "user@private.test"]]
    person = {"roles": ["registrant"], "vcardArray": ["vcard", fields]}
    abuse = {
        "roles": ["abuse"],
        "vcardArray": ["vcard", [["email", {}, "text", "abuse@provider.test"]]],
    }
    assert registry.abuse_contact({"entities": [person]}) is None
    assert (
        registry.abuse_contact({"entities": [{"entities": [abuse]}]})
        == "abuse@provider.test"
    )
    fields[0][3] = "abuse@provider.test\r\nBcc: address@another.test"
    person["roles"] = ["abuse"]
    assert registry.abuse_contact({"entities": [person]}) is None
    assert registry.abuse_contact({"entities": [None, {"vcardArray": 1}]}) is None
