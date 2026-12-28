"""Generate a self-contained static client without a submit form or backend."""

import json
from dataclasses import asdict
from pathlib import Path
from shutil import copytree

from flask import render_template

from verificarsite.checks import address
from verificarsite.rules import RULES
from verificarsite.validation import LOCAL, PSL
from verificarsite.web import app


def build(folder: Path) -> None:
    folder.mkdir(exist_ok=True, parents=True)
    with app.app_context():
        html = render_template("index.html", mode="demo", vt="off")
    csp = "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'"
    html = html.replace(
        "<head>", f'<head><meta http-equiv="Content-Security-Policy" content="{csp}">'
    )
    (folder / "index.html").write_text(html, "utf-8")
    copytree("verificarsite/static", folder / "static", dirs_exist_ok=True)
    catalog = dict(
        rules={k: asdict(v) for k, v in RULES.items() if v.category == "url"},
        brands=address.BRANDS,
        aliases=address.ALIASES,
        common=sorted(address.COMMON),
        lures=sorted(address.LURES),
        short=address.SHORT,
        local=LOCAL,
        shapes={chr(key): value for key, value in address.CONFUSABLES.items()},
        suffixes=sorted(PSL._publicsuffix),
    )
    notice = "// Public Suffix List, MPL 2.0, https://publicsuffix.org/list/\n"
    (folder / "static/catalog.js").write_text(
        notice + "const catalog=" + json.dumps(catalog, separators=(",", ":")) + ";",
        "utf-8",
    )
    (folder / ".nojekyll").touch()


if __name__ == "__main__":
    build(Path("dist/pages"))
