import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.pages import build


def test_build_only_declared_assets(tmp_path):
    (tmp_path / "extraneous.json").write_text('{"private":true}')
    build(tmp_path)
    worker = (tmp_path / "sw.js").read_text()
    assert "extraneous.json" not in worker
    assert "catalog.js" in worker
    urls = ET.parse(tmp_path / "sitemap.xml").findall(".//{*}loc")
    assert len({x.text for x in urls}) == 22
    titles = []
    for file in tmp_path.glob("**/index.html"):
        text = file.read_text()
        tags = re.findall(r"<title>(.*?)</title>", text)
        assert len(tags) == 1
        titles += tags
        assert 'hreflang="en"' in text and 'hreflang="pt-BR"' in text
        assert 'rel="canonical"' in text and 'property="og:image"' in text
        assert "unsafe-inline" not in text and "https:;" not in text
        assert 'src="https:' not in text
    assert len(set(titles)) == 22
    manifest = json.loads((tmp_path / "manifest.webmanifest").read_text())
    for icon in manifest["icons"]:
        assert Path(tmp_path, icon["src"]).is_file()


def test_manifest_in_project_subdirectory(tmp_path):
    from urllib.parse import urljoin

    from scripts.sitecopy import SITE

    build(tmp_path)
    manifest = json.loads((tmp_path / "manifest.webmanifest").read_text())
    assert (
        urljoin(SITE, manifest["start_url"]) == urljoin(SITE, manifest["scope"]) == SITE
    )
    assert urljoin(urljoin(SITE, "/"), manifest["id"]) == SITE
    assert urljoin(SITE, manifest["share_target"]["action"]) == SITE + "receive"
