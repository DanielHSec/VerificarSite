"""Parse a bounded static document. No subresources or actions are fetched."""

import re
from html.parser import HTMLParser
from urllib.parse import urljoin

from ..network import Page
from ..rules import Finding, bi, failed, finding
from ..validation import parse, under
from .address import BRANDS, compact, tokens

CODES = ("refresh", "hidden", "title", "sensitive")
NO = bi("Não observado no HTML.", "Not observed in HTML.")


class Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refresh = self.hidden = self.in_title = False
        self.title = ""
        self.base = ""
        self.form = ""
        self.actions: dict[str, str] = {}
        self.sensitive: set[str] = set()
        self.overrides: dict[str, set[str]] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "").strip() for k, v in attrs}
        if tag == "title":
            self.in_title = True
        if tag == "base" and "href" in a and not self.base:
            self.base = a["href"]
        if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
            self.refresh = True
        if tag == "iframe":
            style = "".join(a.get("style", "").lower().split())
            if (
                "hidden" in a
                or "display:none" in style
                or "visibility:hidden" in style
                or "0" in (a.get("height"), a.get("width"))
            ):
                self.hidden = True
        if tag == "form":
            self.form = a.get("id") or "@" + str(len(self.actions))
            self.actions[self.form] = a.get("action", "")
        owner = a.get("form") or self.form
        if tag in ("button", "input") and owner and "formaction" in a:
            self.overrides.setdefault(owner, set()).add(a["formaction"])
        if tag == "input" and owner:
            hint = " ".join(
                a.get(k, "") for k in ("autocomplete", "id", "name")
            ).lower()
            if a.get("type", "").lower() == "password" or re.search(
                "cc-(number|csc|exp)|card.?number|cartao|cvv|cvc", hint
            ):
                self.sensitive.add(owner)

    def handle_data(self, data: str) -> None:
        if self.in_title and len(self.title) < 2048:
            self.title += data[:2048]

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if tag == "form":
            self.form = ""

    def forms(self, page: Page) -> Finding:
        if len(self.sensitive) > 64:
            return failed("sensitive", "size")
        invalid = False
        checked = 0
        for key in sorted(self.sensitive):
            if key not in self.actions:
                invalid = True
                continue
            for action in sorted({self.actions[key]} | self.overrides.get(key, set())):
                checked += 1
                if checked > 128:
                    return failed("sensitive", "size")
                try:
                    if not action:
                        dest = page.target
                    else:
                        base = urljoin(page.target.url, self.base)
                        joined = urljoin(base, action)
                        if not joined.lower().startswith(("http://", "https://")):
                            raise ValueError
                        dest = parse(joined)
                except ValueError:
                    invalid = True
                    continue
                if (
                    dest.scheme == "http"
                    or dest.domain != page.target.domain
                    or dest.credentials
                ):
                    return finding(
                        "sensitive", page.target.host + " → " + dest.origin, "sinal"
                    )
        if invalid:
            return failed("sensitive", "http")
        return finding(
            "sensitive",
            bi(
                f"{checked} destinos sem desvio observado",
                f"{checked} destinations without observed mismatch",
            ),
            "ok",
        )


def inspect(page: Page) -> list[Finding]:
    if (
        not 200 <= page.status < 300
        or page.header("content-type").split(";")[0].strip().lower() != "text/html"
        or not page.body
    ):
        return [failed(code, "http") for code in CODES]
    parser = Parser()
    try:
        parser.feed(page.body.decode("utf-8", "replace"))
        parser.close()
    except (AssertionError, ValueError, RecursionError):
        return [failed(code, "http") for code in CODES]
    brand = next(
        (
            b
            for b, domains in BRANDS.items()
            if b in {compact(w) for w in tokens(parser.title)}
            and not under(page.target.host, domains)
        ),
        "",
    )
    return [
        finding(
            "refresh",
            "meta refresh" if parser.refresh else NO,
            "sinal" if parser.refresh else "ok",
        ),
        finding(
            "hidden",
            "iframe" if parser.hidden else NO,
            "sinal" if parser.hidden else "ok",
        ),
        finding(
            "title",
            brand + " · " + page.target.host if brand else NO,
            "sinal" if brand else "ok",
        ),
        parser.forms(page),
    ]
