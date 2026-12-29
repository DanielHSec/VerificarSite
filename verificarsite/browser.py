"""One generated catalogue for both browser modes."""

import json
from dataclasses import asdict
from functools import cache
from urllib.parse import urlsplit

from publicsuffixlist import PublicSuffixList

from .catalog import CATALOG, GENERIC_COMMERCE, GOVERNMENT_SUFFIXES, SHARED
from .checks import address
from .rules import RULES
from .validation import LOCAL, PSL

RDAP = {
    "br": "https://rdap.registro.br/",
    "com": "https://rdap.verisign.com/com/v1/",
    "net": "https://rdap.verisign.com/net/v1/",
    "org": "https://rdap.publicinterestregistry.org/rdap/",
    "app": "https://pubapi.registry.google/rdap/",
    "dev": "https://pubapi.registry.google/rdap/",
}
DOH = "https://dns.google/resolve"
ORIGINS = " ".join(
    sorted({"https://" + urlsplit(u).netloc for u in [DOH, *RDAP.values()]})
)


@cache
def catalog_js() -> str:
    catalog = dict(
        rules={
            k: asdict(v)
            for k, v in RULES.items()
            if v.category == "url" or k == "registration"
        },
        brands=address.BRANDS,
        official=CATALOG,
        shared=SHARED,
        agencies=address.CONFIG["public_agencies"],
        aliases=address.ALIASES,
        common=sorted(address.COMMON),
        governmentSuffixes=GOVERNMENT_SUFFIXES,
        genericCommerce=sorted(GENERIC_COMMERCE),
        placeNames=address.CONFIG["place_names"],
        lures=sorted(address.LURES),
        themes=address.CONFIG["themes"],
        connectors=address.CONFIG["connectors"],
        short=address.SHORT,
        local=LOCAL,
        shapes={chr(key): value for key, value in address.CONFUSABLES.items()},
        suffixes=sorted(PSL._publicsuffix),
        private=sorted(
            PSL._publicsuffix - PublicSuffixList(only_icann=True)._publicsuffix
        ),
        rdap=RDAP,
        dns=DOH,
    )
    notice = "// Public Suffix List, MPL 2.0, https://publicsuffix.org/list/\n"
    return notice + "const catalog=" + json.dumps(catalog, separators=(",", ":")) + ";"
