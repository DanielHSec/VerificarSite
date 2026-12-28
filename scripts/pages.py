"""Generate a self-contained static demo without a submit form or backend."""

from pathlib import Path
from shutil import copytree

from flask import render_template

from verificarsite.web import app


def build(folder: Path) -> None:
    folder.mkdir(exist_ok=True, parents=True)
    with app.app_context():
        html = render_template("index.html", mode="demo", vt="off")
    start = html.index('<form id="analyze"')
    end = html.index("</form>", start) + len("</form>")
    html = html[:start] + html[end:]
    (folder / "index.html").write_text(html, "utf-8")
    copytree("verificarsite/static", folder / "static", dirs_exist_ok=True)
    (folder / ".nojekyll").touch()


if __name__ == "__main__":
    build(Path("dist/pages"))
