import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

import idna

from ..rules import Finding, bi, finding
from ..validation import Target, under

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
        "1": "i",
    }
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


CONFIG = json.loads(
    Path(__file__).parents[1].joinpath("brands.json").read_text("utf-8")
)
BRANDS = {
    key: tuple(urlsplit(url).netloc.removeprefix("www.") for url in urls)
    for key, urls in CONFIG["sources"].items()
}
ALIASES = {
    alias: key for key in BRANDS for alias in (key, *CONFIG["aliases"].get(key, []))
}
COMMON = set(CONFIG["common"])
LURES = set(CONFIG["lures"])


def owners(host: str) -> set[str]:
    return {k for k, v in BRANDS.items() if under(host, v)}


def skeleton(word: str) -> str:
    return (
        compact(word.translate(CONFUSABLES))
        .replace("rn", "m")
        .replace("vv", "w")
        .replace("l", "i")
        .replace("1", "i")
    )


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.lower(), re.UNICODE)


def brand_signal(t: Target, name: str) -> list[Finding]:
    parts = tokens(name)
    candidates = {word: compact(word) for word in parts}
    # Only complete adjacent words can form a compound brand.
    for index in range(len(parts)):
        for size in (2, 3, 4):
            combined = "".join(parts[index : index + size])
            if compact(combined) in ALIASES:
                candidates[combined] = compact(combined)
    terms = {compact(w) for w in tokens(name + " " + unquote(t.path))}
    lure = next(iter(sorted(terms & LURES)), "")
    recognized = owners(t.host)
    matches = []
    for word, normalized in candidates.items():
        shape = skeleton(word)
        for alias, key in ALIASES.items():
            if key in recognized:
                continue
            similar = shape == skeleton(alias)
            masked = similar and word != alias
            if (
                (alias in COMMON or len(alias) < 4)
                and not lure
                and not (masked and len(alias) >= 4)
            ):
                continue
            if masked:
                matches.append((3, key, "homograph"))
            elif word == alias:
                matches.append((2, key, "brand"))
            elif (
                len(alias) >= 5
                and len(normalized) >= 4
                and alias not in COMMON
                and nearby(alias, normalized)
            ):
                matches.append((1, key, "typo"))
    if not matches:
        return [
            finding(
                "brand",
                bi(
                    f"Sem imitação reconhecida em {t.domain}",
                    f"No recognized imitation in {t.domain}",
                ),
                "ok",
            )
        ]
    _, brand, code = max(matches)
    result = [finding(code, f"{t.host} ≠ {BRANDS[brand][0]}", "sinal")]
    if lure:
        result.append(finding("lure", brand + " + " + lure, "sinal"))
    return result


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
    return out if t.literal else out + brand_signal(t, name)
