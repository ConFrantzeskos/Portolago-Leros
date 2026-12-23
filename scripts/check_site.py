"""Check the public study offline using only the Python standard library."""

import csv
import filecmp
from collections import Counter
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = "https://confrantzeskos.github.io/Portolago-Leros/"
LANGS = {"en": BASE, "el": BASE + "el.html", "it": BASE + "it.html", "x-default": BASE}
LOCALES = {"el": "el_GR", "it": "it_IT", "en": "en_GB"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.url = BASE if path.name == "index.html" else BASE + path.name
        self.ids = set()
        self.links = []
        self.alternates = {}
        self.meta = {}
        self.tags = Counter()
        self.svg_depth = 0
        self.lang = self.canonical = ""
        self.text = path.read_text(encoding="utf-8")
        self.feed(self.text)
        self.close()
        self.title = unescape(re.search(r"<title>(.*?)</title>", self.text)[1])
        data = re.search(r'<script type="application/ld\+json">(.*?)</script>', self.text, re.S)
        self.graph = json.loads(data[1])["@graph"]

    def handle_starttag(self, tag, attrs):
        # The titles of individual map symbols are SVG tooltips.
        if tag == "svg":
            self.svg_depth += 1
        if tag != "title" or not self.svg_depth:
            self.tags[tag] += 1
        a = dict(attrs)
        if tag == "html":
            self.lang = a["lang"]
        if tag == "link" and a.get("rel") == "alternate":
            self.alternates[a["hreflang"]] = a["href"]
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]
        if tag == "meta":
            self.meta[a.get("property") or a.get("name")] = a.get("content")
        if "id" in a:
            require(a["id"] not in self.ids, f"Duplicate id in {self.path}: {a['id']}")
            self.ids.add(a["id"])
        if tag == "img":
            require(a.get("alt"), f"Missing image description in {self.path}")
        for attr in ("href", "poster", "src"):
            if attr in a:
                self.links.append(urljoin(self.url, a[attr]))

    def handle_endtag(self, tag):
        if tag == "svg":
            self.svg_depth -= 1

    def check(self, pages):
        require(self.svg_depth == 0, f"Unclosed SVG in {self.path}")
        lang = self.path.stem if self.path.stem in ("el", "it") else "en"
        node = next(item for item in self.graph if item.get("url") == self.url and
                    item["@type"] in ("WebPage", "CollectionPage", "Article"))
        require(self.tags["title"] == self.tags["h1"] == 1, f"Check headings in {self.path}")
        require(self.lang == node["inLanguage"] == lang and self.meta["og:locale"] == LOCALES[lang],
                f"Check language in {self.path}")
        if self.url in LANGS.values():
            require(self.alternates == LANGS, f"Missing translation link in {self.path}")
        require(self.title == self.meta["og:title"] == node["name"], f"Title mismatch in {self.path}")
        require(self.meta["description"] == node["description"], f"Description mismatch in {self.path}")
        require(self.url == self.canonical == self.meta["og:url"], f"Check URL in {self.path}")
        for target in self.links + [self.meta["og:image"], node["image"]]:
            require(target.startswith("https://"), f"Check URL in {self.path}: {target}")
            if not target.startswith(BASE):
                continue
            ref = urlsplit(target[len(BASE):])
            name = ref.path or "index.html"
            require((DOCS / name).is_file(), f"Missing file linked from {self.path}: {target}")
            if ref.fragment and name in pages:
                require(ref.fragment in pages[name].ids, f"Missing section: {target}")


def check_catalogue(page):
    with (DOCS / "bibliography.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    entries = re.findall(r'<li><a href="([^"]+)">([^<]+)</a>', page.text)
    require(Counter((unescape(u), unescape(t)) for u, t in entries) ==
            Counter((r["url"], r["title"]) for r in rows), "CSV and catalogue entries differ")
    require(f"{len(rows)} entries" in page.meta["description"], "Check the catalogue count")
    print(len(rows), "bibliography entries")


def check_film(page, sitemap):
    movie = next(item for item in page.graph if item["@type"] == "VideoObject")
    source = ROOT / "film/Mercato_di_Portolago_720p.mp4"
    target = DOCS / "mercato-di-portolago.mp4"
    require(filecmp.cmp(source, target, shallow=False), "Website and project films differ")
    require(sitemap.findtext(".//{*}content_loc") == movie["contentUrl"] == BASE + target.name,
            "Video URLs differ")
    timeline = (ROOT / "pipeline/chapters.txt").read_text(encoding="utf-8")
    markers = re.findall(r"START=(\d+)\s+END=(\d+)\s+title=\d+\s+([^\n]+)", timeline)
    require(len(markers) == len(movie["hasPart"]) == 10, "Check the chapter count")
    for clip, (start, end, name) in zip(movie["hasPart"], markers):
        require(clip["startOffset"] * 1000 == int(start) and clip["endOffset"] * 1000 == int(end)
                and clip["name"] == name and clip["url"] in page.links, f"Check chapter {name}")
    print(len(markers), "film chapters")


def main():
    pages = {p.name: Page(p) for p in DOCS.glob("*.html")}
    sitemap = ElementTree.parse(DOCS / "sitemap.xml")
    require(Counter(n.text for n in sitemap.findall("{*}url/{*}loc")) ==
            Counter(p.url for p in pages.values()), "Check the sitemap")
    require(len({p.title for p in pages.values()}) == len(pages), "Duplicate title")
    for page in pages.values():
        page.check(pages)
    for svg in DOCS.glob("*.svg"):
        ElementTree.parse(svg)
    check_catalogue(pages["sources.html"])
    check_film(pages["film.html"], sitemap)
    print(len(pages), "pages checked, including links, languages, metadata and sitemap")


if __name__ == "__main__":
    main()
