"""One generated catalogue for both browser modes."""

import json
from dataclasses import asdict
from functools import cache

from .catalog import CATALOG, SHARED
from .checks import address
from .rules import RULES
from .validation import LOCAL, PSL


@cache
def catalog_js() -> str:
    catalog = dict(
        rules={k: asdict(v) for k, v in RULES.items() if v.category == "url"},
        brands=address.BRANDS,
        official=CATALOG,
        shared=SHARED,
        aliases=address.ALIASES,
        common=sorted(address.COMMON),
        lures=sorted(address.LURES),
        themes=address.CONFIG["themes"],
        connectors=address.CONFIG["connectors"],
        short=address.SHORT,
        local=LOCAL,
        shapes={chr(key): value for key, value in address.CONFUSABLES.items()},
        suffixes=sorted(PSL._publicsuffix),
    )
    notice = "// Public Suffix List, MPL 2.0, https://publicsuffix.org/list/\n"
    return notice + "const catalog=" + json.dumps(catalog, separators=(",", ":")) + ";"
