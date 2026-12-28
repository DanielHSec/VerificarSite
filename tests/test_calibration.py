import asyncio
from unittest.mock import patch

import pytest

from verificarsite.checks import address, content, http
from verificarsite.engine import visit
from verificarsite.network import Failure, Page
from verificarsite.rules import failed, finding, report
from verificarsite.validation import parse


@pytest.mark.parametrize(
    "host",
    "santander.com amazon.co.uk amazon.de mercadopago.com paypal.me office.com pt.wikipedia.org/wiki/Nubank gov.br correios.com.br paypal.com youtube.com g1.globo.com serasa.com.br outlook.com itauna.mg.gov.br/boleto pineapple.com/login nubank.com.br nu.com.br wikipedia.org picpay.com sp.gov.br".split(),
)
def test_context(host):
    t = parse(host)
    page = Page(
        t,
        200,
        {"content-type": ["text/html"]},
        b"<title>Nubank</title><iframe hidden></iframe><meta http-equiv=refresh>",
    )
    r = report(
        t,
        address.inspect(t)
        + content.inspect(page)
        + [finding("changed", "a", "sinal"), failed("security", "timeout")],
        [],
    )
    assert r["verdict"] == "clear" and r["coverage"]["failed"] == ["security"]


@pytest.mark.parametrize(
    "host",
    "picpay-resgate.com bancointer-atualizar.com sicoob-token.com serasa-limpanome.com receitafederal-cpf.com meuinss-beneficio.com whatsapp-premio.com faceb00k.com shopee-premios.com ltau.com.br rnicrosoft.com".split(),
)
def test_address_only(host):
    t = parse(host)
    assert report(t, address.inspect(t), [])["verdict"] in ("attention", "high")


def test_single_cause():
    t = parse("nubank.test")
    assert (
        report(t, address.inspect(t) + [finding("title", "nubank", "sinal")], [])[
            "score"
        ]
        == 40
    )
    assert not http.redirects(
        [Page(parse("amazon.de"), 302), Page(parse("amazon.co.uk"), 200)]
    )


@pytest.mark.parametrize("code,points", [(10, 25), (18, 25), (62, 25), (20, 0), (9, 0)])
def test_certificates(code, points):
    t = parse("https://8.8.8.8")
    with patch("verificarsite.engine.fetch", side_effect=Failure("certificate", code)):
        items = asyncio.run(visit(t.url, [], {}, []))
    assert report(t, items, [])["score"] == points
    assert any(f.id == "certificate" for f in items)


def test_403():
    p = Page(parse("demo.test"), 403)
    assert "bloqueou" in http.inspect(p)[0].evidence["pt"]
