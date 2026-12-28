import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

import idna

from ..rules import Finding, bi, finding
from ..validation import Target, under

SOURCES = json.loads(
    Path(__file__).parents[1].joinpath("brands.json").read_text("utf-8")
)["sources"]
BRANDS = {
    key: tuple(urlsplit(url).netloc.removeprefix("www.") for url in urls)
    for key, urls in SOURCES.items()
}
SHORT = (
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "cutt.ly",
    "is.gd",
    "lnkd.in",
    "goo.gl",
    "rebrand.ly",
    "shorturl.at",
)
CONFUSABLES = str.maketrans(
    {
        "а": "a",
        "е": "e",
        "і": "i",
        "о": "o",
        "р": "p",
        "с": "c",
        "у": "y",
        "х": "x",
        "ӏ": "l",
        "ѕ": "s",
        "ν": "v",
        "ο": "o",
        "α": "a",
        "ρ": "p",
        "0": "o",
        "1": "l",
    }
)
LURE = re.compile(
    r"pix|boleto|fatura|rastreio|rastrear|pagamento|resgate|login|entrega|taxa|senha|atualiza"
)


def compact(value: str) -> str:
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", value.casefold()))


def nearby(a: str, b: str) -> bool:
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1 or a == b:
        return False
    for i, c in enumerate(a):
        if b[i] != c:
            if len(a) < len(b):
                return a[i:] == b[i + 1 :]
            return a[i + 1 :] == b[i + 1 :] or (
                a[i : i + 2] == b[i : i + 2][::-1] and a[i + 2 :] == b[i + 2 :]
            )
    return True


def inspect(t: Target) -> list[Finding]:
    out = []
    if t.credentials:
        out.append(finding("credentials", "…@" + t.host, "sinal"))
    if t.port not in (80, 443):
        out.append(finding("port", str(t.port), "sinal"))
    if t.literal:
        out.append(finding("ip", t.host, "sinal"))
    if under(t.host, SHORT):
        out.append(finding("short", t.domain, "sinal"))
    count = len(re.findall(r"%[0-9a-f]{2}", t.path, re.I))
    if count >= 8 or re.search(r"%25[0-9a-f]{2}", t.path, re.I):
        out.append(
            finding("encoded", bi(f"{count} sequências", f"{count} escapes"), "sinal")
        )
    name = t.host if t.literal else idna.decode(t.host)
    out.append(finding("idn", t.host, "informativo" if name != t.host else "ok"))
    for label in name.split("."):
        scripts = {unicodedata.name(c, "").split(" ")[0] for c in label if c.isalpha()}
        if len(scripts & {"CYRILLIC", "GREEK", "LATIN"}) > 1:
            out.append(finding("mixed", t.host, "sinal"))
            break
    labels = name.split(".")
    words = set(re.split(r"[-.]", name))
    flat = compact(name)
    match = LURE.search(flat + unquote(t.path).lower())
    for brand, domains in BRANDS.items():
        if under(t.host, domains):
            continue
        code = ""
        if any(
            compact(label.translate(CONFUSABLES)) == brand and compact(label) != brand
            for label in labels
        ):
            code = "homograph"
        elif (
            brand in words
            or (brand in flat and (match or brand in ("govbr", "bancodobrasil")))
            or (compact(name.split(".")[0]) == brand)
        ):
            code = "brand"
        elif len(brand) >= 5 and any(nearby(brand, w) for w in words if len(w) >= 4):
            code = "typo"
        if code:
            out.append(finding(code, f"{t.host} ≠ {domains[0]}", "sinal"))
            if match:
                out.append(finding("lure", brand + " + " + match.group(), "sinal"))
            break
    if not any(f.id in ("brand", "typo", "homograph") for f in out):
        out.append(
            finding(
                "brand",
                bi(
                    f"Sem imitação reconhecida em {t.domain}",
                    f"No recognized imitation in {t.domain}",
                ),
                "ok",
            )
        )
    return out
