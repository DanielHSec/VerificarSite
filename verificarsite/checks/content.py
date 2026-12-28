from html.parser import HTMLParser

from ..network import Page
from ..rules import Finding, bi, failed, finding


class Parser(HTMLParser):
    refresh = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            self.refresh = True


def inspect(page: Page) -> list[Finding]:
    if (
        not 200 <= page.status < 300
        or not page.header("content-type").lower().startswith("text/html")
        or not page.body
    ):
        return [failed("refresh", "http")]
    parser = Parser()
    parser.feed(page.body.decode("utf-8", "replace"))
    parser.close()
    return [
        finding(
            "refresh",
            "meta refresh" if parser.refresh else bi("Ausente", "Absent"),
            "sinal" if parser.refresh else "ok",
        )
    ]
