"""Exercise the real Flask API in Chromium over loopback, with no external sites."""

import json
import os
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from scripts.pages import build
from verificarsite.web import app, recent


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        yield b
        b.close()


@pytest.fixture
def server():
    recent.clear()
    srv = make_server("127.0.0.1", 0, app)
    thread = Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{srv.server_port}/"
    srv.shutdown()
    srv.server_close()


def tab(page, selector):
    for _ in range(70):
        if page.evaluate("(sel)=>document.activeElement.matches(sel)", selector):
            return
        page.keyboard.press("Tab")
    pytest.fail("Keyboard cannot reach " + selector)


@pytest.mark.parametrize("width", [360, 1440])
@pytest.mark.parametrize("english", [False, True])
def test_keyboard_download(browser, server, width, english):
    page = browser.new_page(
        viewport={"width": width, "height": 800}, reduced_motion="reduce"
    )
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(server)
    assert page.evaluate("document.documentElement.scrollWidth") == width
    if english:
        tab(page, "#lang")
        page.keyboard.press("Enter")
        tab(page, "#theme")
        page.keyboard.press("Enter")
    tab(page, "#url")
    raw = "https://nubank.pix-confirmacao.test"
    page.keyboard.type(raw)
    page.keyboard.press("Enter")
    page.locator("#result h1").wait_for(timeout=3000)
    assert page.locator("#result h1").inner_text() == (
        "High risk" if english else "Risco alto"
    )
    assert page.locator(".host mark").inner_text() == "pix-confirmacao.test"
    assert page.evaluate("document.documentElement.scrollWidth") == width
    tab(page, "summary")
    page.keyboard.press("Enter")
    assert page.locator("details[open]").count() == 1
    tab(page, "#save")
    with page.expect_download(timeout=3000) as dl:
        page.keyboard.press("Enter")
    saved = json.loads(dl.value.path().read_text("utf-8"))
    cli = subprocess.run(
        [sys.executable, "-m", "verificarsite.cli", "--json", raw],
        capture_output=True,
        text=True,
    )
    assert cli.returncode == 3 and saved == json.loads(cli.stdout)
    tab(page, "#back")
    page.keyboard.press("Enter")
    assert page.locator("#url").is_visible()
    page.keyboard.type("127.1")
    page.keyboard.press("Enter")
    page.wait_for_selector("#error:not(:empty)", timeout=3000)
    assert not errors
    page.close()


def test_no_markup_injection(browser, server):
    page = browser.new_page()
    page.goto(server)
    result = page.request.post(
        server + "api/v1/analises", data={"url": "site.test"}
    ).json()
    result["findings"][0]["evidence"]["pt"] = "<img src=x onerror=alert(1)>"
    page.route("**/api/v1/analises", lambda route: route.fulfill(json=result))
    page.fill("#url", "site.test")
    page.click("#submit")
    page.wait_for_selector("#result h1")
    assert page.locator("#result img").count() == 0
    assert "<img " in page.locator("#result").text_content()
    page.close()


def test_static_only(browser, tmp_path):
    build(tmp_path)
    with ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(tmp_path))
    ) as srv:
        Thread(target=srv.serve_forever, daemon=True).start()
        page = browser.new_page()
        requests = []
        page.on("request", lambda r: requests.append(r.url))
        origin = f"http://127.0.0.1:{srv.server_port}/"
        page.goto(origin)
        assert page.locator("form,input:not([type=file])").count() == 0
        assert not page.locator("option[value=similar]").count()
        for i, level in enumerate(["high", "attention", "clear"]):
            page.click(f'[data-demo="{i}"]')
            page.wait_for_selector(f'#result[data-level="{level}"]', timeout=3000)
            page.click("#back")
        from pathlib import Path

        from verificarsite.checks.address import inspect
        from verificarsite.rules import report
        from verificarsite.validation import parse

        page.evaluate("loadLexical()")
        for file in ("cases", "calibration/fit", "calibration/holdout"):
            fixture = json.loads(Path("tests/fixtures/" + file + ".json").read_text())
            urls = sum(fixture.values(), [])
            expected = []
            for raw in urls:
                target = parse(raw)
                data = report(target, inspect(target), [])
                expected.append(
                    [
                        data["domain"],
                        data["score"],
                        sorted(f["id"] for f in data["findings"] if f["weight"]),
                    ]
                )
            results = page.evaluate(
                """urls=>urls.map(s=>{const data=readers.get("url")(s);return [data.domain,data.score,data.findings.filter(f=>f.weight).map(f=>f.id).sort()]})""",
                urls,
            )
            assert results == expected
        for raw, kind in [
            ("nubank-pix.test", "url"),
            ("Pague agora o Pix", "message"),
            (Path("tests/fixtures/tools/static.txt").read_text(), "pix"),
            (
                Path("tests/fixtures/tools/boletos.txt").read_text().splitlines()[0],
                "boleto",
            ),
            ("From: pessoa@teste.test", "mail"),
        ]:
            page.fill("#url", raw)
            page.click("#submit")
            page.wait_for_selector("#result h1", timeout=3000)
            from jsonschema import validate

            assert page.evaluate("current.kind") == kind
            validate(
                page.evaluate("current"),
                json.loads(Path("docs/tools-v2.schema.json").read_text()),
            )
            page.click("#back")
        assert all(url.startswith(origin) and "/api/" not in url for url in requests)
        page.close()
        srv.shutdown()


def test_message_private(browser, server):
    page = browser.new_page(viewport={"width": 360, "height": 800})
    posts = []
    page.on("request", lambda r: posts.append(r.url) if r.method == "POST" else None)
    page.set_default_timeout(2500)
    page.goto(server)
    page.fill(
        "#url",
        "URGENTE! Pague o Pix agora ou sua conta será bloqueada. Informe o CPF. https://teste.test/abc e https://outra.test",
    )
    assert page.locator("#detected").inner_text().endswith("Mensagem")
    page.click("#submit")
    page.wait_for_selector("#result .pick")
    assert page.locator("#result .pick").count() == 2
    assert "Risco alto" in page.inner_text("#result")
    page.click("#lang")
    assert "High risk" in page.inner_text("#result")
    page.locator(".pick").first.click()
    assert page.input_value("#url") == "https://teste.test/abc"
    assert posts == []
    page.click("#submit")
    page.wait_for_selector("#result h1", timeout=3000)
    assert posts == [server + "api/v1/analises"]
    page.click("#back")
    page.select_option("#kind", "message")
    for bad in ("", "  ", "a" * 32001):
        page.fill("#url", bad)
        page.click("#submit")
        assert page.inner_text("#error")
    page.fill(
        "#url",
        "<svg/onload=alert(1)> "
        + " ".join("https://site.test/" + str(i) for i in range(13)),
    )
    page.click("#submit")
    assert page.locator(".pick").count() == 10
    assert "Partial" in page.inner_text("#result")
    assert not page.locator("#result svg").count()
    page.close()


def test_pix_qr(browser, server):
    from pathlib import Path

    page = browser.new_page()
    page.set_default_timeout(2500)
    page.goto(server)
    base = Path("tests/fixtures/tools")
    requests = []
    page.on(
        "request",
        lambda r: (
            requests.append(r.url)
            if r.method == "POST" or not r.url.startswith(server)
            else None
        ),
    )
    code = (base / "static.txt").read_text().strip()
    page.fill("#url", code)
    page.click("#submit")
    assert "LOJA DEMO" in page.inner_text("#result")
    assert "12,34" in page.inner_text("#result")
    page.click("#back")
    for bad in [code[:-1], code + "00", "000201" + "9" * 1025]:
        page.fill("#url", bad)
        page.click("#submit")
        assert page.inner_text("#error")
    page.fill("#url", code.replace("DEMO", "DEME"))
    page.click("#submit")
    assert "CRC" in page.inner_text("#result") and "Atenção" in page.inner_text(
        "#result"
    )
    page.click("#back")
    page.fill("#url", (base / "dynamic.txt").read_text())
    page.click("#submit")
    assert "Dinâmico" in page.inner_text("#result") and "parcial" in page.inner_text(
        "#result"
    )
    page.click("#back")
    page.set_input_files("#qr", base / "static.txt")
    page.wait_for_selector("#error:not(:empty)")
    page.set_input_files("#qr", base / "qr.png")
    expect(page.locator("#url")).to_have_value("https://entrega.test/abc")
    assert not requests
    page.close()


def test_boleto(browser, server):
    from pathlib import Path

    page = browser.new_page()
    page.goto(server)
    rows = Path("tests/fixtures/tools/boletos.txt").read_text().splitlines()
    for i, row in enumerate(rows):
        page.fill("#url", row)
        page.click("#submit")
        result = page.inner_text("#result")
        assert "conferem" in result
        if not i:
            assert (
                "22/02/2025" in result
                and "03/07/2000" in result
                and "Banco do Brasil" in result
            )
        if i in (0, 1, 3):
            assert "12,34" in result
        else:
            assert "Referência" in result
        page.click("#back")
        offset = 32 if i == 0 else 3
        page.fill(
            "#url", row[:offset] + str((int(row[offset]) + 1) % 10) + row[offset + 1 :]
        )
        page.click("#submit")
        assert "Atenção" in page.inner_text("#result")
        page.click("#back")
    for bad in ["0" * 47, "8" * 44, "1" * 150]:
        page.select_option("#kind", "boleto")
        page.fill("#url", bad)
        page.click("#submit")
        assert page.inner_text("#error")
    page.close()


def test_mail(browser, server):
    page = browser.new_page()
    page.set_default_timeout(3000)
    page.goto(server)
    posts = []
    page.on("request", lambda r: posts.append(r.url) if r.method == "POST" else None)
    page.set_input_files("#eml", "tests/fixtures/tools/test.eml")
    expect(page.locator("#detected")).to_contain_text("E-mail")
    assert "dGVzdGU" not in page.input_value("#url")
    page.click("#submit")
    result = page.inner_text("#result")
    for term in (
        "origem.test",
        "outro.test",
        "envio.test",
        "cotacao.pdf",
        "fail",
        "servidor do destinatário",
    ):
        assert term in result
    assert "dGVzdGU" not in result
    page.click("#back")
    page.select_option("#kind", "mail")
    for raw in ["From: lixo", "From: a@loja.test\nFrom: b@x.test", "a" * 64001]:
        page.fill("#url", raw)
        page.click("#submit")
        assert page.inner_text("#error")
    page.fill(
        "#url",
        "From: remetente@loja.test\n\nAuthentication-Results: false.test; spf=pass",
    )
    page.click("#submit")
    assert "parcial" in page.inner_text("#result") and "pass" not in page.inner_text(
        "#result"
    )
    assert not posts
    page.close()


def test_kit(browser, server):
    page = browser.new_page()
    page.goto(server)
    page.fill("#url", "https://nubank-pix.test/x?secret=token")
    page.click("#submit")
    page.wait_for_selector("#result h1", timeout=3000)
    assert page.locator("#draft").count() == 1
    draft = page.input_value("#draft")
    assert "nubank-pix.test" in draft and "secret" not in draft and "token" not in draft
    assert not page.locator("#result form,#result a[href^='mailto:']").count()
    page.close()


def test_quiz(browser, server):
    page = browser.new_page(viewport={"width": 360, "height": 800})
    page.set_default_timeout(2500)
    page.goto(server)
    page.click("#train")
    for i in range(20):
        assert f"{i + 1}/20" in page.inner_text("#game")
        assert page.evaluate("document.documentElement.scrollWidth") == 360
        page.click("#suspect")
        assert page.locator("#why").inner_text()
        assert page.locator("#suspect").is_disabled()
        page.click("#next")
    assert "/20" in page.input_value("#points")
    page.click("#quit")
    assert page.locator("#url").is_visible()
    page.close()


def test_own_brand(browser, server):
    page = browser.new_page()
    page.goto(server)
    page.select_option("#kind", "similar")
    page.fill("#url", "minhaloja.test")
    page.click("#submit")
    page.wait_for_selector("#result h1", timeout=3000)
    assert "reservado" in page.inner_text("#result")
    page.close()


def test_scope(browser, server):
    page = browser.new_page()
    page.goto(server)
    assert page.evaluate('localReport("message",[]).verdict') == "unknown"
    page.fill("#url", "Veja https://nubank-pix.test e https://outro.test")
    page.click("#submit")
    page.wait_for_selector("#result .pick", timeout=3000)
    assert (
        page.locator(".pick").count() == 2
        and page.evaluate("current.verdict") == "high"
    )
    assert "verificações concluídas" not in page.inner_text("#result")
    page.close()


def test_payment_scope(browser, server):
    import binascii
    from pathlib import Path

    page = browser.new_page()
    page.goto(server)
    base = Path("tests/fixtures/tools")
    text = (base / "static.txt").read_text().strip()
    accented = text[:-4].replace("5909LOJA DEMO", "5904JOÃO")
    code = accented + format(binascii.crc_hqx(accented.encode(), 65535), "04X")
    for k, v in [
        ("pix", text + "\n"),
        ("pix", code),
        ("boleto", (base / "boletos.txt").read_text().splitlines()[0]),
    ]:
        result = page.evaluate("([k,v])=>readers.get(k)(v)", [k, v])
        assert result["label"]["pt"] == "Código íntegro. Confira quem vai receber"
        assert result["verdict"] == "unknown"
        if v == code:
            assert "pix.charset" in result["coverage"]["failed"]
    page.close()


def test_real_regressions(browser, server):
    from pathlib import Path

    from verificarsite.checks.address import inspect
    from verificarsite.rules import report
    from verificarsite.validation import parse

    samples = json.loads(Path("tests/fixtures/regressoes12.json").read_text())
    page = browser.new_page()
    page.goto(server)
    page.evaluate("loadLexical()")
    for i, s in enumerate(samples["msgs"]):
        result = page.evaluate("s=>message(s)", s)
        assert bool(result["score"]) == (i == 0 or i >= 5), s
        if i == 7:
            assert not result["links"] and "0800" in result["contacts"]
    for s in samples["urls"] + [
        "m365.cloud.microsoft",
        "sites.google.com",
        "docs.google.com",
        "abc.vercel.app",
        "abc.github.io",
        "forms.gle",
        "correiosrastreio.com/ab",
    ]:
        target = parse(s)
        r = report(target, inspect(target), [])
        data = page.evaluate("s=>lexical(s)", s)
        assert [r["score"], r["domain"], r["official"]] == [
            data["score"],
            data["domain"],
            data["official"],
        ], s
    page.close()


@pytest.fixture
def static_site(tmp_path):
    build(tmp_path)
    with ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(tmp_path))
    ) as srv:
        Thread(target=srv.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{srv.server_port}/"
        srv.shutdown()


@pytest.mark.parametrize("mode", ["ok", "quota", "malformed", "timeout", "unsupported"])
def test_consent(browser, static_site, mode):
    from datetime import UTC, datetime, timedelta

    page = browser.new_page(service_workers="block")
    sent = []

    def answer(route):
        request = route.request
        sent.append(request.url)
        if mode == "timeout":
            return route.abort("timedout")
        if "dns.google" in request.url:
            payload = {
                "Status": 0,
                "Question": [{"name": "example.com.", "type": 1}],
                "Answer": [{"type": 1, "data": "192.0.2.1"}],
            }
        else:
            payload = {
                "ldhName": "EXAMPLE.COM",
                "events": [
                    {
                        "eventAction": "registration",
                        "eventDate": (
                            datetime.now(UTC) - timedelta(days=7)
                        ).isoformat(),
                    }
                ],
            }
        route.fulfill(
            status=429 if mode == "quota" else 200,
            json={} if mode == "malformed" else payload,
            headers={"Access-Control-Allow-Origin": "*"},
        )

    page.route(
        "**/*",
        lambda route: (
            route.continue_()
            if route.request.url.startswith(static_site)
            else answer(route)
        ),
    )
    page.goto(static_site)
    page.fill(
        "#url",
        "https://nubank.example."
        + ("test" if mode == "unsupported" else "com")
        + "/private?k=abc",
    )
    page.click("#submit")
    page.wait_for_selector("#result h1", timeout=3000)
    assert page.evaluate("current.score") == 40 and sent == []
    assert page.locator("#age").count()
    page.click("#age")
    if mode == "unsupported":
        assert sent == [] and "possível" in page.inner_text("#result")
    else:
        assert "IP" in page.inner_text("#result") and sent == []
        page.click("#consent")
        page.wait_for_selector("#result[data-scope=metadata]", timeout=3500)
        assert sorted(sent) == [
            "https://dns.google/resolve?name=example.com&type=A&edns_client_subnet=0.0.0.0%2F0",
            "https://rdap.verisign.com/com/v1/domain/example.com",
        ]
        assert page.evaluate("current.score") == (60 if mode == "ok" else 40)
        if mode != "ok":
            assert page.evaluate("current.coverage.failed.length") > 0
    page.close()


def test_mobile_public(browser, static_site):
    page = browser.new_page(viewport={"width": 360, "height": 720})
    page.set_default_timeout(4000)
    assets = []
    page.on("request", lambda r: assets.append(r.url))
    page.goto(static_site)
    assert page.locator('link[rel="manifest"]').count()
    assert not any(u.endswith(("catalog.js", "jsqr.min.js")) for u in assets)
    page.fill(
        "#url",
        "Correios: sua encomenda foi taxada. Regularize em correiosrastreio.com/ab",
    )
    page.click("#submit")
    page.wait_for_selector("#result h1")
    assert "Risco alto" in page.inner_text("#result")
    assert page.locator(".pick").first.bounding_box()["y"] < 615
    assert page.locator("#reason").is_visible()
    text = page.evaluate("safeSummary(current)")
    assert (
        "correiosrastreio[.]com" in text
        and "/ab" not in text
        and "Regularize" not in text
    )
    page.close()


def test_install_share(browser, static_site):
    from pathlib import Path

    manifest = json.loads(Path("verificarsite/static/manifest.webmanifest").read_text())
    assert manifest["share_target"]["method"] == "POST"
    page = browser.new_page()
    page.set_default_timeout(5000)
    page.goto(static_site)
    page.wait_for_selector('html[data-installed="true"]', state="attached")
    page.reload()
    page.context.set_offline(True)
    page.goto(static_site + "en/pix/")
    assert (
        page.input_value("#kind") == "pix"
        and page.locator("html").get_attribute("lang") == "en"
    )
    response = page.evaluate(
        """async()=>{let f=new FormData();f.append('text','Secreto123 <svg onload=alert(1)>');let r=await fetch('../../receive',{method:'POST',body:f});return [r.status,r.headers.get('Cache-Control'),await r.text()]}"""
    )
    assert (
        response[:2] == [200, "no-store"]
        and "Secreto123" not in response[2]
        and 'name="incoming"' in response[2]
    )
    assert page.evaluate(
        """async()=>{for(const name of await caches.keys())for(const r of await(await caches.open(name)).keys())if(r.method!=='GET'||r.url.includes('receive')||r.url.includes('?'))return false; return true}"""
    )
    page.context.set_offline(False)
    page.close()


def test_real_share_navigation(browser, static_site):
    page = browser.new_page()
    page.set_default_timeout(6000)
    page.goto(static_site)
    page.wait_for_selector("html[data-installed=true]", state="attached")
    page.goto("about:blank")
    page.set_content(
        '<form method="post" enctype="multipart/form-data"><textarea name="text"></textarea></form>'
    )
    with page.expect_navigation() as nav:
        page.evaluate(
            """url=>{const f=document.forms[0]; f.action=url;f.elements.text.value="Exemplo 34 <b>abc</b>";f.submit()}""",
            static_site + "receive",
        )
    assert nav.value.from_service_worker
    assert page.url == static_site
    assert page.input_value("#url") == "Exemplo 34 <b>abc</b>"
    assert not page.locator("meta[name=incoming]").count()
    assert not page.locator("#result h1").count()
    page.close()


def test_offline_prepare_after_early_load(browser, static_site):
    page = browser.new_page()
    page.set_default_timeout(6000)
    page.goto(static_site)
    page.wait_for_selector("html[data-installed=true]", state="attached")
    page.reload()
    page.evaluate("loadLexical()")
    page.evaluate(
        """async()=>{for(const key of await caches.keys()){const cache=await caches.open(key);await cache.delete(new URL('static/catalog.js',location.href));}}"""
    )
    page.click("details:has(#offline) summary")
    page.click("#offline")
    page.wait_for_selector("#ready:not(:empty)")
    assert page.evaluate(
        "async()=>Boolean(await caches.match(new URL('static/catalog.js',location.href)))"
    )
    page.context.set_offline(True)
    page.reload()
    page.fill("#url", "escola.test")
    page.click("#submit")
    page.wait_for_selector("#result h1")
    assert "confirmar" in page.inner_text("#result")
    page.context.set_offline(False)
    page.close()


def test_reject_bad_shares(browser, static_site):
    page = browser.new_page()
    page.set_default_timeout(6000)
    page.goto(static_site)
    page.wait_for_selector("html[data-installed=true]", state="attached")
    page.reload()
    page.context.set_offline(True)
    status = page.evaluate("""async()=>{
    const results=[];
    for(const value of ["","a".repeat(32001),new Blob(["file"]),"b".repeat(150000)]){
     const body=new FormData();body.append("text",value);
     results.push((await fetch("receive",{method:"POST",body})).status);
    }
    results.push((await fetch("other",{method:"POST",body:"ignore"})).status);
    return results;
    }""")
    assert status == [400, 400, 400, 400, 405]
    page.context.set_offline(False)
    page.close()


def test_message_regression_a(browser, server):
    from pathlib import Path

    page = browser.new_page()
    page.goto(server)
    page.evaluate("loadLexical()")
    cases = json.loads(Path("docs/avaliacao-120.json").read_text())["errors"]
    messages = [
        (s, group == "positivas")
        for group, _, s, _ in cases
        if group in ("positivas", "negativas")
    ]
    messages.extend(
        [
            ("Nunca passe senha. Mas envie o token aqui para o suporte.", True),
            ("Seu investimento não garante rentabilidade.", False),
            ("Mãe, troquei o telefone e a fatura já foi paga.", False),
            ("Seu pedido foi entregue. Pagamento confirmado.", False),
            ("Desconfie de dinheiro fácil. O banco nunca pede código.", False),
        ]
    )
    missed = [
        s
        for s, expected in messages
        if bool(page.evaluate("s=>message(s).score", s)) != expected
    ]
    page.close()
    assert not missed


def test_language_name_matches_visible_label(browser, static_site):
    page = browser.new_page()
    for route, code in [("", "EN"), ("en/", "PT")]:
        page.goto(static_site + route)
        button = page.locator("#lang")
        expect(button).to_have_text(code)
        assert button.get_attribute("aria-label").startswith(code + " ")
    page.close()


def test_regression_b(browser, static_site):
    from pathlib import Path

    cases = json.loads(Path("docs/avaliacao-120-b.json").read_text())["errors"]
    assert len(cases) == 7
    page = browser.new_page(service_workers="block")
    page.goto(static_site)
    page.evaluate("loadLexical()")
    vectors = [
        (
            "message" if group in {"positivas", "negativas"} else "url",
            raw,
            {"inicio": "brand", "positivas": "center"}.get(group),
        )
        for group, _, raw, _ in cases
    ] + [
        ("url", "santander.xx", None),
        ("url", "pix.santander.es", "brand"),
        ("url", "santanderr.es", "typo"),
        ("url", "santander.es.outro.test", "brand"),
        ("url", "santander.github.io", "brand"),
        ("url", "atendeserasa.test", "brand"),
        ("url", "claro-empresas.test", None),
        ("message", "Notamos uma movimentação atípica. Ligue agora.", "center"),
        ("message", "Operação incomum no seu cartão, disque 0800.", "center"),
        ("message", "Vi uma compra estranha ontem.", None),
        ("message", "A ligação estava estranha. Fiz uma compra na feira.", None),
        ("message", "O valor do cartão está no extrato. Ligue amanhã.", None),
        ("message", "Ganhei uma medalha avaliando redações.", None),
        ("message", "Ganhei um livro! Ganhe R$ 300 por dia curtindo fotos.", "jobs"),
        ("message", "Ganhe dinheiro fazendo avaliações online.", "jobs"),
        ("message", "Ganhei dinheiro avaliando produtos. Chame no Telegram.", "jobs"),
    ]
    errors = []
    for kind, raw, expected in vectors:
        result = page.evaluate("([kind,s])=>readers.get(kind)(s)", [kind, raw])
        signals = {f["id"] for f in result["findings"] if f["weight"]}
        if expected:
            ok = expected in signals and result["verdict"] in {"attention", "high"}
        else:
            ok = not signals and result["verdict"] == "unknown"
        if not ok or result["official"]:
            errors.append((raw, expected, signals))
    page.close()
    assert not errors, errors


def test_offline_decisions_b(browser, static_site):
    from scripts.verify_pwa import verify_regressions

    page = browser.new_page(viewport={"width": 360, "height": 800})
    page.goto(static_site)
    page.wait_for_selector("html[data-installed=true]", state="attached")
    page.click("details:has(#offline) summary")
    page.click("#offline")
    expect(page.locator("#ready")).to_have_text(
        "Pronto para uso offline neste dispositivo."
    )
    page.context.set_offline(True)
    page.reload()
    verify_regressions(page)
    page.close()


def test_message_context_c(browser, static_site):
    from pathlib import Path

    cases = json.loads(Path("docs/avaliacao-121-c.json").read_text())["errors"]
    assert len(cases) == 13
    vectors = [
        (raw, group == "positivas")
        for group, _, raw, _ in cases
        if group in ("positivas", "negativas")
    ] + [
        ("Já paguei a tarifa do pacote, está tudo certo.", False),
        ("O pagamento da multa foi confirmado.", False),
        ("Sua multa foi quitada via Pix.", False),
        ("Consegui pagar a multa pelo celular.", False),
        ("Paguei a multa. Acesse o link para pagar outra taxa.", True),
        ("Vou compartilhar minha tela no curso.", False),
        ("Tô compartilhando a tela na aula de hoje.", False),
        ("Você pode compartilhar a tela com o suporte?", True),
        ("Preciso da sua senha para atualizar o aplicativo.", True),
        ("Preciso trocar minha senha no banco.", False),
        ("Suporte, preciso da sua ajuda com o aplicativo.", False),
        ("Preciso do seu código por SMS para recuperar a conta.", True),
        ("Poderia compartilhar sua tela com nosso técnico?", True),
        (
            "A taxa foi paga. Para receber a encomenda, precisa pagar outra tarifa.",
            True,
        ),
        ("O banco nunca pede seu token, mesmo que seu cartão seja clonado.", False),
        ("Cartão clonado! Disque o número da nossa central.", True),
        ("Meu cartão foi clonado no fim de semana.", False),
        ("Não há rendimento garantido em aplicações de risco.", False),
        ("Invista com rendimento garantido. Fale com nossa equipe.", True),
        ("Prazo até 12h para pagar o imposto do pacote.", True),
    ]
    page = browser.new_page(service_workers="block")
    page.goto(static_site)
    page.evaluate("loadLexical()")
    errors = [
        raw
        for raw, expected in vectors
        if bool(page.evaluate("s=>message(s).score", raw)) != expected
    ]
    page.close()
    assert not errors, errors
