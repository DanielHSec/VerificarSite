"""Generate a self-contained static client without a submit form or backend."""

from pathlib import Path
from shutil import copytree

from flask import render_template

from verificarsite.browser import ORIGINS, catalog_js
from verificarsite.web import app


def build(folder: Path) -> None:
    folder.mkdir(exist_ok=True, parents=True)
    with app.app_context():
        html = render_template("index.html", mode="demo", vt="off")
    csp = f"default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; connect-src 'self' {ORIGINS}; base-uri 'none'; form-action 'none'"
    html = html.replace(
        "<head>", f'<head><meta http-equiv="Content-Security-Policy" content="{csp}">'
    )
    (folder / "index.html").write_text(html, "utf-8")
    copytree("verificarsite/static", folder / "static", dirs_exist_ok=True)
    (folder / "static/catalog.js").write_text(catalog_js(), "utf-8")
    (folder / ".nojekyll").touch()


if __name__ == "__main__":
    build(Path("dist/pages"))
