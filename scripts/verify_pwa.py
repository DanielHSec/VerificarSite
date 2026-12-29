"""Install and launch the built PWA in a disposable Linux Chrome profile."""

import argparse
import json
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from .pages import build
from .sitecopy import SITE


@contextmanager
def preview():
    with (
        TemporaryDirectory() as folder,
        ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=folder)
        ) as server,
    ):
        path = urlsplit(SITE).path
        root = Path(folder, path.strip("/"))
        build(root)
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{path}"
        finally:
            server.shutdown()


def verify_regressions(app):
    """Run B and C regressions through automatic input detection offline."""
    cases = json.loads(Path("docs/avaliacao-120-b.json").read_text())["errors"]
    assert len(cases) == 7
    expected = {
        "inicio": "Atenção",
        "internacional": "Não dá para confirmar só pelo endereço",
        "positivas": "Risco alto",
        "negativas": "Não dá para confirmar só pelo texto",
    }
    for group, _, raw, _ in cases:
        app.fill("#url", raw)
        app.click("#submit")
        expect(app.locator("#result h1")).to_have_text(expected[group])
        app.click("#back")
    print("Offline: 7/7 historical errors fixed", flush=True)
    errors = json.loads(Path("docs/avaliacao-121-c.json").read_text())["errors"]
    assert len(errors) == 13
    for group, _, raw, _ in errors:
        app.fill("#url", raw)
        app.click("#submit")
        heading = app.locator("#result h1")
        if group in {"empresa", "internacional"}:
            expect(heading).to_have_text(expected["internacional"])
        elif group == "negativas":
            expect(heading).to_have_text(expected["negativas"])
        elif group in {"inicio", "fim", "hifen", "tema", "positivas"}:
            expect(heading).to_be_visible()
            assert heading.inner_text() in {"Atenção", "Risco alto"}
        else:
            raise AssertionError(group)
        app.click("#back")
    print("Offline: 13/13 additional decisions verified", flush=True)


def verify(url):
    with TemporaryDirectory() as profile, sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            profile,
            channel="chrome",
            headless=False,
            no_viewport=True,
            args=["--no-default-browser-check"],
        )
        try:
            page = ctx.pages[0]
            page.goto(url)
            page.wait_for_selector("html[data-installed=true]", state="attached")
            session = ctx.new_cdp_session(page)
            identity = {"manifestId": url}
            session.send("PWA.install", {**identity, "installUrlOrBundleUrl": url})
            print(
                "Installed",
                url,
                session.send("PWA.getOsAppState", identity),
                flush=True,
            )
            try:
                # Chromium's automated install can default to a browser tab.
                # Open an app window in the ephemeral runner profile.
                session.send(
                    "PWA.changeAppUserSettings",
                    {**identity, "displayMode": "standalone"},
                )
                with ctx.expect_page() as launched:
                    session.send("PWA.launch", identity)
                app = launched.value
                app.wait_for_url(url)
                assert app.evaluate("matchMedia('(display-mode: standalone)').matches")
                # Inspect the status text without compiling a JS string under CSP.
                expect(app.locator("#ready")).to_have_text(
                    "Pronto para uso offline neste dispositivo.", timeout=30000
                )
                ctx.set_offline(True)
                app.reload()
                app.fill(
                    "#url",
                    "Correios: sua encomenda foi taxada. Regularize em correiosrastreio.com/ab",
                )
                app.click("#submit")
                assert app.inner_text("#result h1") == "Risco alto"
                app.click("button.pick")
                app.click("#submit")
                assert app.inner_text("#result h1") == "Risco alto"
                print("Standalone offline: both decisions verified", flush=True)
                app.click("#back")
                verify_regressions(app)
            finally:
                ctx.set_offline(False)
                session.send("PWA.uninstall", identity)
        finally:
            ctx.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--published", action="store_true")
    if parser.parse_args().published:
        verify(SITE)
    else:
        with preview() as url:
            verify(url)
