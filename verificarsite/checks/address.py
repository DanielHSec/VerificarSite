import re
import unicodedata

import idna

from ..catalog import ALIASES as ALIASES
from ..catalog import BRANDS as BRANDS
from ..catalog import COMMON as COMMON
from ..catalog import CONFIG as CONFIG
from ..catalog import GENERIC_COMMERCE, GOVERNMENT_SUFFIXES, infrastructure_suffix
from ..catalog import LURES as LURES
from ..catalog import owners as owners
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


THEMES = set(CONFIG["themes"])
WORDS = THEMES | LURES | set(CONFIG["connectors"])
FORMS = {alias: skeleton(alias) for alias in ALIASES}


def split_known(token: str) -> list[str] | None:
    # Require full coverage. Walk backwards so a failed suffix is visited only once.
    parts: dict[int, list[str]] = {len(token): []}
    for start in reversed(range(len(token))):
        for end in range(len(token), start, -1):
            if end in parts and token[start:end] in WORDS:
                parts[start] = [token[start:end], *parts[end]]
                break
    return parts.get(0)


def brand_signal(t: Target, name: str) -> list[Finding]:
    suffix = infrastructure_suffix(t.host)
    if suffix:
        name = ".".join(name.split(".")[: -(suffix.count(".") + 1)])
    labels = tokens(name)
    candidates = set(labels)
    for i in range(len(labels)):
        for n in (2, 3, 4):
            joined = "".join(labels[i : i + n])
            if joined in ALIASES or joined in THEMES:
                candidates.add(joined)
    terms: set[str] = set()
    for word in candidates:
        terms.update(split_known(compact(word)) or [])
    official_gov = under(t.host, GOVERNMENT_SUFFIXES)
    if official_gov:
        terms -= {"gov", "govbr"}
    recognized = owners(t.host)
    if under(t.host, ("gov.br",)):
        # A local public agency can share the government's namespace.
        recognized.update(CONFIG["public_agencies"])
    # A place name alone under a two-letter TLD can refer to a municipality.
    # Never apply this to a tenant label, a lookalike or a lure.
    root, _, tld = t.host.removeprefix("www.").partition(".")
    place = (
        root
        if not suffix
        and root in CONFIG["place_names"]
        and re.fullmatch("[a-z]{2}", tld)
        else None
    )
    matches = []
    for word in sorted(candidates):
        shape = skeleton(word)
        normalized = compact(word)
        for alias, key in ALIASES.items():
            if key in recognized:
                continue
            common = alias in COMMON or len(alias) < 4
            masked = shape == FORMS[alias] and word != alias
            context = terms.copy()
            if masked:
                rank = 3
            elif word == alias:
                rank = 2
            elif (
                not common
                and len(alias) >= 5
                and len(normalized) == len(alias) + 1
                and nearby(alias, normalized)
            ):
                # A trailing or leading extra letter also contains the full alias.
                rank = 1
            elif alias in normalized:
                start = normalized.index(alias)
                before = split_known(normalized[:start])
                after = split_known(normalized[start + len(alias) :])
                if before is None or after is None:
                    continue
                context.update(before + after)
                rank = 2
            elif (
                not common
                and len(alias) >= 5
                and len(normalized) >= 4
                and ("-" not in name or terms & LURES)
                and nearby(alias, normalized)
            ):
                rank = 1
            else:
                continue
            # Generic retail terms are weak context for dictionary words.
            if common:
                context -= GENERIC_COMMERCE
            lure = min(context & LURES, default="")
            if word == alias == place and not lure:
                continue
            if common and not lure and not (masked and len(alias) >= 4):
                continue
            matches.append((rank, key, lure))
    if matches:
        rank, brand, lure = max(matches)
        code = ("", "typo", "brand", "homograph")[rank]
        result = [finding(code, f"{t.host} ≠ {BRANDS[brand][0]}", "sinal")]
        if lure:
            result.append(finding("lure", brand + " + " + lure, "sinal"))
        return result
    if (
        not official_gov
        and not recognized
        and (
            terms & THEMES
            or (
                terms
                & {"encomenda", "entrega", "pacote", "pedido", "encomendas", "pacotes"}
                and terms
                & {
                    "taxada",
                    "taxado",
                    "taxadas",
                    "taxados",
                    "retida",
                    "retido",
                    "taxa",
                    "taxas",
                    "tributacao",
                    "alfandega",
                    "liberacao",
                    "importacao",
                }
            )
        )
    ):
        return [finding("theme", t.host, "sinal")]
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
