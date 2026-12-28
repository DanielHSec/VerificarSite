"""Build the bilingual, static client. No user content enters this build."""

import base64
import hashlib
import json
from pathlib import Path
from shutil import copytree

from flask import render_template

from verificarsite.browser import ORIGINS, catalog_js
from verificarsite.web import app

from .sitecopy import GUIDES, PAGES, SITE

CSP = f"default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; manifest-src 'self'; worker-src 'self'; connect-src 'self' {ORIGINS}; base-uri 'none'; form-action 'none'"


def build(folder: Path) -> None:
    folder.mkdir(exist_ok=True, parents=True)
    static = folder / "static"
    copytree("verificarsite/static", static, dirs_exist_ok=True)
    (static / "catalog.js").write_text(catalog_js(), "utf-8")
    (static / "manifest.webmanifest").replace(folder / "manifest.webmanifest")
    (folder / ".nojekyll").touch()
    (folder / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + SITE + "sitemap.xml\n", "utf-8"
    )
    public_files = [static / "catalog.js", folder / "manifest.webmanifest"]
    for source in Path("verificarsite/static").iterdir():
        if (
            source.suffix in {".css", ".js", ".png", ".woff2", ".json"}
            and source.is_file()
        ):
            public_files.append(static / source.name)
    urls = []
    with app.app_context():
        for i, lang in enumerate(("pt-BR", "en")):
            for slug in [*PAGES, *GUIDES]:
                guide = GUIDES.get(slug)
                if guide:
                    kind = "message"
                    title, desc, _, _ = guide
                else:
                    kind, title, desc = PAGES[slug]
                rel = slug + "/" if slug else ""
                path = ("en/" if i else "") + rel
                prefix = "../" * path.count("/") or "./"
                urls.append(SITE + path)
                html = render_template(
                    "index.html",
                    mode="demo",
                    vt="off",
                    language=lang,
                    page=kind,
                    title=title[i],
                    description=desc[i],
                    prefix=prefix,
                    path=rel,
                    langdir="en/" if i else "",
                    canonical=SITE + path,
                    site=SITE,
                    guide=guide,
                    guides=GUIDES,
                    idx=i,
                    csp=CSP,
                )
                (folder / path).mkdir(exist_ok=True, parents=True)
                public_files.append(folder / path / "index.html")
                (folder / path / "index.html").write_text(
                    html.replace('"static/', '"' + prefix + "static/"), "utf-8"
                )
    (folder / "sitemap.xml").write_text(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join("<url><loc>" + url + "</loc></url>" for url in urls)
        + "</urlset>",
        "utf-8",
    )
    assets = {
        file.relative_to(folder).as_posix(): "sha256-"
        + base64.b64encode(hashlib.sha256(file.read_bytes()).digest()).decode()
        for file in sorted(public_files)
    }
    script = Path("scripts/worker.js").read_text()
    payload = json.dumps(assets, sort_keys=True)
    version = hashlib.sha256((payload + script).encode()).hexdigest()
    (folder / "sw.js").write_text(
        f'const VERSION="{version}",ASSETS={payload};\n' + script, "utf-8"
    )


if __name__ == "__main__":
    build(Path("dist/pages"))
