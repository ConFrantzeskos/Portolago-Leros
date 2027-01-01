"""Build the one site: python site/build.py <live> <out>

live  the front page, essay, film and photographs as they stand on thefrant.com (python site/build.py --fetch <live> saves them)
out   the folder to look at and, once the owner has said yes, to upload

Every page comes from here, with one header, one footer and one set of facts:
  film/site/places.json          the nineteen buildings: names, architects, dates, text, sources
  film/site/index.html           the story, the thirteen places, the dates and how the pictures were made
  film/site/archive/list.csv     captions and sources of the archive pictures
  film/site/review/pictures      the pictures from the model
  site/words.json                everything the builder had to label
The words on the front page and in the essay are taken from the live page as they are. test_site.py proves it.
"""

import csv
import html
import json
import re
import os
import shutil
import sys
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import notes

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GUIDE = ROOT / "film" / "site"
REVIEW = GUIDE / "review"
EARLY = REVIEW / "pictures" / "early"
LARGE = REVIEW / "pictures" / "early-1600"
LIVE_AT = "https://thefrant.com/wp-content/uploads/mercato-di-portolago/"
OLD = "https://confrantzeskos.github.io/Portolago-Leros/"
W = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
E = html.escape

GROUPS = [
    ("square", "The square", ["market", "hotel", "cinema", "townhall", "querini"]),
    ("town", "Round the bend", ["school", "church", "customs"]),
    ("homes", "Homes", ["villas", "palazzine", "workers"]),
    ("base", "The base", ["barracks", "hospital", "regina", "gonia"]),
    ("paper", "Lost, or never built", ["balilla", "club", "ginnasio", "airmen"]),
]
ORDER = [k for g in GROUPS for k in g[2]]
MENU = [("story.html", "Story"), ("buildings.html", "Buildings"), ("map.html", "Map"), ("visit.html", "Visit"), ("films.html", "Films"), ("archive.html", "Archive")]
CHAPTERS = ["lake", "lire", "curve", "paper", "rank", "day", "war", "lakki", "august"]
INDOORS = set("""villas-north-hall villas-north-living villas-north-kitchen villas-north-bedroom villas-north-bath villas-coffee balilla-horse barracks-ward church-tabernacle querini-coffee school-copybook
    cinema-hall cinema-balcony cinema-stage cinema-foyer hotel-hearth hotel-bedroom hotel-desk hotel-salone hotel-lobby hotel-restaurant school-hall
    school-stair school-chairs school-oratory school-ring school-door school-court townhall-stair townhall-hall townhall-council townhall-pharmacy church-altar church-apse
    church-rail church-nave customs-hall customs-landing barracks-dormitory barracks-corridor barracks-beds hospital-hall hospital-stair hospital-floor hospital-rail
    regina-hall regina-passage gonia-nave villas-a-living villas-a-dining palazzine-3-living palazzine-3-passage workers-2-kitchen market-ring market-stalls market-court
    market-stair club-stair ginnasio-gallery""".split())

# Where an address of the old guide lives now.
PLACE = {"16": "market", "17": "hotel", "18": "school", "19": "church", "20": "hospital", "21": "barracks", "22": "townhall", "22W": "townhall", "23": "customs", "24": "regina",
         "25": "gonia", "03": "villas", "06": "palazzine", "11": "workers", "X4": "club", "D3": "balilla", "F1": "dogana", "F2": "lepida", "F3": "merikia", "F4": "ascolto", "D6": "cimitero", "D7": "cappella"}
INSIDE = {w["key"] for w in json.loads((HERE / "inside.json").read_text(encoding="utf-8"))["walks"] if (HERE / "walks" / w["file"]).exists()}       # buildings with a baked inside
OLD_PAGES = {"": "index.html", "#town1938": "films.html", "architecture.html": "market.html", "architecture.html#ground-plan": "buildings/market.html#plans", "battle-of-leros.html": "battle.html",
             "buildings.html": "buildings.html", "buildings.html#officers": "buildings/villas.html", "drawings.html": "archive.html#drawings", "drawings.html#survey": "map.html",
             "buildings.html#plate-17": "buildings/cinema.html", "drawings.html#listening": "buildings/ascolto.html", "film.html": "films.html", "maps.html": "map.html", "maps.html#bay": "map.html",
             "sources.html": "books.html", "sources.html#war": "books.html", "island.html": "map.html#3d", "buildings.html#lakki": "buildings.html"}


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


GUIDE_HTML = (GUIDE / "index.html").read_text(encoding="utf-8")
PLACES = {p["key"]: p for p in json.loads((GUIDE / "places.json").read_text(encoding="utf-8"))["places"]}


def caption_index(records):
    result = {}
    for line, record in enumerate(records, 2):
        name = record["file"]
        if name in result:
            raise ValueError(f"archive/list.csv line {line} repeats {name}")
        result[name] = record
    return result


CAPTIONS = caption_index(rows(GUIDE / "archive" / "list.csv"))
HELD = {}
for r in rows(GUIDE / "data" / "pictures.csv"):
    HELD.setdefault(r["site"], []).append(r["file"])
SHAPE = json.loads((HERE / "shape.json").read_text(encoding="utf-8"))
SITES = SHAPE["places"]


def section_of(id_):
    a = re.search(rf'<section [^>]*id="{id_}"', GUIDE_HTML).start()
    b = re.search(r"\n<section |\n</article>|\n</main>", GUIDE_HTML[a + 5:])
    return GUIDE_HTML[a:a + 5 + b.start()]


def island():
    """The thirteen places on the rest of Leros, read from the guide until film/site/island.json has them."""
    out, district, part = {}, "", section_of("island")
    figures = re.finditer(r'<p class="district">(.*?)</p>|<figure class="spot.*?</figcaption></figure>', part, re.S)
    named = iter(SHAPE["island"])
    for m in figures:
        if m[1]:
            district = html.unescape(m[1])
            continue
        f = m[0]
        key, en, at, by, model = next(named)
        cap = f[f.index("<figcaption>"):]
        words = re.search(r"</h3>(.*?)(?:<div class=\"aside\">|<p class=\"credit\">|</figcaption>)", cap, re.S)[1]
        text = [x for x in re.findall(r"<p(?: class=\"(\w+)\")?>(.*?)</p>", words, re.S)]
        pair = re.search(r'<div class="pair-frame".*?</div>', f, re.S)
        slide = None
        if pair:
            two = re.findall(r'src="(island/[\w-]+?)-900\.jpg"[^>]*alt="([^"]*)"', pair[0])
            slide = (two, html.unescape(re.search(r"<b>(.*?)</b>", pair[0])[1]))
        stills = [(a, html.unescape(b)) for a, b in re.findall(r'data-large="(island/[\w-]+\.jpg)"[^>]*aria-label="Enlarge: ([^"]*)"', f)]
        held = [a for a in dict.fromkeys(re.findall(r'data-large="archive/([\w-]+\.jpg)"', f)) if a in CAPTIONS]
        spot = html.unescape(re.search(r'class="state">(.*?)<', cap)[1])
        out[key] = {"key": key, "it": html.unescape(re.sub("<i>.*?</i>", "", re.search(r'<h3 lang="it">(.*?)</h3>', cap)[1])), "en": en, "district": district, "spot": {"North coast": "Partheni", "Lakki Bay": "San Giorgio", "Cape Katsouni": "Katsouni"}.get(spot, spot),
                    "text": [b for a, b in text if a != "tale"], "tale": next((b for a, b in text if a == "tale"), None), "slide": slide, "stills": stills, "held": held}
        SITES[key] = {"by": by, "state": "", "model": model, "at": at}
    return out


ISLAND = island()


def inside(url):
    """An address of the old guide becomes a page of this site. Anything else is left alone."""
    if not url.startswith(OLD):
        return url
    rest = url[len(OLD):]
    m = re.match(r"(?:island\.html\?place=|buildings\.html#plate-|drawings\.html#(?:site|view)-)(\w+)", rest)
    if rest.startswith("island.html?place="):
        return "map.html#3d-" + re.match(r"\w+", rest.split("=")[1])[0]
    if rest in OLD_PAGES:
        return OLD_PAGES[rest]
    if m and m[1] in PLACE:
        return f"buildings/{PLACE[m[1]]}.html"
    if rest.startswith("film.html"):
        return "films.html"
    raise SystemExit(f"no page for {url}")


def turn_links(text, up=""):
    def one(m):
        new = inside(html.unescape(m[1]))
        return m[0] if new == html.unescape(m[1]) else f'href="{up}{E(new)}"'
    text = re.sub(r'href="([^"]+)"', one, text)
    return re.sub(r'(<a [^>]*href="(?!https?:)[^"]*"[^>]*?) target="_blank" rel="noopener(?: noreferrer)?"', r"\1", text)


class Site:
    def __init__(self, live, out):
        self.live, self.out = Path(live), Path(out)
        if self.out.exists():
            shutil.rmtree(self.out)
        for d in ("", "buildings", "story", "pictures", "archive", "island", "fonts", "live", "board", "data", "drawn", "files"):
            (self.out / d).mkdir(parents=True, exist_ok=True)
        self.page = (self.live / "embed.html").read_text(encoding="utf-8")
        self.sizes = {}
        for f in (HERE / "style.css", HERE / "site.js"):
            shutil.copy(f, self.out / f.name)
        for f in (GUIDE / "fonts").glob("*"):
            shutil.copy(f, self.out / "fonts" / f.name)

    # Pictures

    def put(self, source, folder, name=None):
        """Copy a picture once and give its address and size."""
        source = Path(source)
        to = self.out / folder / (name or source.name)
        if not to.exists():
            if source.suffix == ".png":
                to = to.with_suffix(".jpg")
                Image.open(source).convert("RGB").save(to, quality=86)
            else:
                shutil.copy(source, to)
        address = f"{folder}/{to.name}"
        if address not in self.sizes:
            self.sizes[address] = Image.open(to).size
        return address

    def render(self, name):
        """A picture from the model: its address, or None if it hasn't been drawn."""
        if name in self.sizes:
            return name
        if name in W["stills"]:
            f = Path(W["stills"][name][0])
            if (LARGE / f.name).exists():
                return self.put(LARGE / f.name, "pictures", "still-" + f.name)
            return self.put(REVIEW / f, "board" if "board" in f.parts else "pictures", "-".join(f.parts[-2:]) if "board" in f.parts else f.name)
        small, large = EARLY / f"{name}-800.jpg", LARGE / f"{name}.jpg"
        if not small.exists():
            return None
        if large.exists():
            self.put(large, "pictures", f"{name}-1600.jpg")
        return self.put(small, "pictures")

    def old(self, name):
        return self.put(GUIDE / "archive" / name, "archive")

    def photo(self, name):
        return self.put(self.live / name, "live")

    def img(self, address, alt, up="", wide="100vw", eager=False, extra=""):
        w, h = self.sizes[address]
        large = address.replace("-800.jpg", "-1600.jpg")
        many = f' srcset="{up}{address} {w}w, {up}{large} 1600w" sizes="{wide}"' if large != address and (self.out / large).exists() else ""
        load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
        return f'<img src="{up}{address}"{many} width="{w}" height="{h}" alt="{E(alt, True)}"{load}{extra}>'

    def figure(self, kind, address, alt, caption, up="", credit="", cls="", wide="100vw", mark=None):
        """kind: today, old, model or dream. The four never look alike."""
        big = address.replace("-800.jpg", "-1600.jpg")
        big = big if (self.out / big).exists() else address
        lead = {"model": f'<a class="mark" href="{up}making.html">{mark or W["mark"]["model"]}</a> ', "dream": f'<span class="mark">{W["mark"]["dream"]}</span> '}.get(kind, "")
        body = f"{lead}{caption}" + (f' <span class="credit">{credit}</span>' if credit else "")
        return (f'<figure class="{kind} {cls}"><button type="button" class="big" data-big="{up}{big}" aria-label="Enlarge: {E(alt, True)}">'
                f"{self.img(address, alt, up, wide)}</button><figcaption>{body}</figcaption></figure>")

    def archive(self, name, up="", cls=""):
        r = CAPTIONS[name]
        credit = f'<a href="{E(r["link"], True)}" target="_blank" rel="noopener">{E(r["source"])}</a>' if r["link"] else E(r["source"])
        return self.figure("old", self.old(name), r["caption"], E(r["caption"]), up, credit, cls)

    # The frame round every page

    def head(self, title, about, up="", here="", over=False, css=(), cls=""):
        menu = "".join(f'<a href="{up}{a}"{" aria-current=page" if a == here else ""}>{n}</a>' for a, n in MENU)
        extra = "".join(f'<link rel="stylesheet" href="{up}{c}">' for c in css)
        for c in css:
            if c.startswith("live/"):
                shutil.copy(self.live / c[5:], self.out / c)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(about, True)}">
<link rel="icon" href="{ICON}">
{extra}<link rel="stylesheet" href="{up}style.css">
</head>
<body class="{cls}">
<a class="skip" href="#content">Skip to the page</a>
{CLOCK}
<header class="top{' over' if over else ''}">
<a class="name" href="{up}index.html"><svg aria-hidden="true"><use href="#clock"/></svg>Portolago <span lang="el">Λακκί</span></a>
<button type="button" class="menu" aria-expanded="false" aria-controls="menu">Menu</button>
<nav id="menu" aria-label="Portolago">{menu}</nav>
</header>
"""

    def foot(self, up="", js=()):
        menu = "".join(f'<a href="{up}{a}">{n}</a>' for a, n in MENU)
        more = "".join(f'<a href="{up}{a}">{n}</a>' for a, n in W["foot"])
        scripts = "".join(f'<script src="{up}{j}"></script>' for j in ("site.js", *js))
        return f"""
<footer class="end">
<a class="name" href="{up}index.html"><svg aria-hidden="true"><use href="#clock"/></svg>Portolago <span lang="el">Λακκί</span></a>
<nav aria-label="All pages">{menu}{more}</nav>
<p>{W["licence"]}</p>
<a class="lab" href="https://thefrant.com/ai-lab/" target="_top">← AI Lab</a>
</footer>
<dialog id="view" aria-label="{W["look"]["label"]}"><div class="view-pic"><img alt="" draggable="false"></div><p></p><div class="view-bar"><button type="button" data-do="back" aria-label="{W["look"]["back"]}">←</button><button type="button" data-do="on" aria-label="{W["look"]["on"]}">→</button><button type="button" data-do="out" aria-label="{W["look"]["out"]}">−</button><button type="button" data-do="in" aria-label="{W["look"]["in"]}">+</button><button type="button" data-do="close" aria-label="{W["look"]["close"]}">×</button></div></dialog>
{scripts}
</body>
</html>
"""

    def save(self, name, text):
        text = re.sub(r"[ \t]+\n", "\n", text)
        (self.out / name).write_text(text, encoding="utf-8")

    # The front page: the live one, word for word, with three rows added

    def front(self):
        a, b = self.page.index('<div id="collection"'), self.page.index('<div id="market-edition"')
        part = self.page[a:b]
        cover = part[part.index('<img class="pc-sky"'):part.index('<div class="pc-top">')]
        display = part[part.index('<div class="pc-display">'):part.index('<div role="main">')]
        main = part[part.index('<div role="main">'):part.index('<div class="pc-footer')]
        main = turn_links(main)
        for was, now in {'href="#film" data-screen': 'href="market.html#play"', 'href="#film"': 'href="market.html"', 'href="#story"': 'href="market.html#story"', 'href="#harbour-map"': 'href="map.html#leros"',
                         'href="#appendix" data-archive="gallery" data-collection="Around Lakki"': 'href="archive.html#photographs"', 'href="#appendix" data-archive="measure"': 'href="buildings/market.html#plans"',
                         'href="#appendix" data-archive="catalogue"': 'href="books.html"'}.items():
            if was not in main:
                raise SystemExit(f"the live page has changed: {was}")
            main = main.replace(was, now)
        for was, now in (("map.html#3d-16", "map.html#3d"), ("archive.html#drawings", "buildings.html#paper")):
            if f'href="{was}"' not in main:
                raise SystemExit(f"the live page has changed: {was}")
            main = main.replace(f'href="{was}"', f'href="{now}"')
        main = re.sub(r'href="map\.html"([^>]*>(?:(?!</a>).)*Photo map)', r'href="map.html#Today"\1', main, flags=re.S)
        # Each of the six photographs turns into the same building in 1938.
        for file, key, view in W["turn"]:
            i = main.index(f'<a data-plate href="{file}')
            j = main.index("</a>", i)
            addr = self.render(view)
            main = main[:j] + self.img(addr, f"{PLACES[key]['it']}, about 1938, from the model", extra=' class="then"', wide="33vw") + main[j:]
            main = main.replace(f'<a data-plate href="{file}', f'<a data-plate class="turns" href="{file}', 1)
        heading = main.index("</div>", main.index('id="pc-buildings"'))
        main = main[:heading] + f'<div class="switch" role="group" aria-label="{W["switch"]["label"]}" data-new><button type="button" aria-pressed="true" data-when="now">{W["switch"]["now"]}</button><button type="button" aria-pressed="false" data-when="then">{W["switch"]["then"]}</button><a href="buildings.html">{W["switch"]["all"]}</a></div>' + main[heading:]
        main = main.replace('<section class="pc-future"', self.front_story() + self.front_films() + self.front_vision() + '<section class="pc-future"', 1)
        body = self.head("Portolago, Leros | Inside the market at Lakki", W["about"]["front"], over=True, css=("live/mercato-essay.css", "live/collection.css"), cls="front")
        body += f'<div id="collection" tabindex="-1"><div class="pc-cover">{cover}{display}{main.replace(chr(60) + "div role=" + chr(34) + "main" + chr(34), chr(60) + "div id=" + chr(34) + "content" + chr(34) + " role=" + chr(34) + "main" + chr(34), 1)}</div>'
        body = self.localise(body)
        self.save("index.html", body + self.foot())

    def front_story(self):
        li = "".join(f'<li><a href="story/{i}.html"><span>{self.chapter_title(i)}</span></a></li>' for i in CHAPTERS)
        return f'<section class="new pc-wide pc-chapter start" data-new><div>{self.archive("officers-1912.jpg")}</div><div><h2>{W["front"]["story"]}</h2><ol>{li}</ol></div></section>'

    def front_films(self):
        cards = "".join(self.film_card(f) for f in W["films"][1:4])
        return f'<section class="new dark" data-new><div class="pc-wide pc-chapter"><h2>{W["front"]["films"]}</h2><div class="three">{cards}</div></div></section>'

    def front_vision(self):
        a = self.put(REVIEW / "films/board/august/nine.jpg", "board", "august-nine.jpg")
        return f'<section class="new ahead" data-new><a href="2038.html">{self.img(a, "The court of the market on a summer evening to come")}<span>2038</span></a></section>'

    def localise(self, text):
        """Point the live page's own files at the copies in live/."""
        def one(m):
            name = m[2]
            if name in ("style.css", "site.js", "grow.css"):
                return m[0]
            if name == "Mercato_di_Portolago-full.mp4":
                return f'{m[1]}="{LIVE_AT}{name}"'
            if not (self.live / name).exists():
                raise SystemExit(f"not saved from the live page: {name}")
            to = self.out / "live" / name
            if not to.exists():
                (os.link if name.endswith(".mp4") else shutil.copy)(self.live / name, to)
            return f'{m[1]}="live/{name}"'
        return re.sub(r'(src|href|poster)="([\w-]+\.(?:jpg|png|css|js|csv|m4a|mp4))(?:\?v=[0-9a-f]+)?"', one, text)

    # The market: the essay, untouched

    def market(self):
        a, b = self.page.index('<div id="market-edition"'), self.page.index("<script src=", self.page.index('<dialog id="lightbox"'))
        part = turn_links(self.page[a:b])
        part = part.replace('href="#collection"', 'href="index.html"')
        part = part.replace("<main>", '<main id="content">', 1)
        brand = part.index("<header>")
        part = part[:brand] + '<header class="within">' + part[part.index("<nav", brand):]
        # The essay's own foot and its way back to another site give way to the foot that every page has.
        part = re.sub(r"<footer>.*?</footer>", "", part, flags=re.S)
        part = re.sub(r'<a class="lab-back"[^>]*>.*?</a>', "", part, flags=re.S)
        body = self.head("Mercato di Portolago · Municipal Market of Lakki", W["about"]["market"], over=True, css=("live/mercato-essay.css", "live/research-archive.css", "live/collection.css"), cls="essay")
        symbols = self.page[self.page.index('<svg style="display:none"'):self.page.index('<div id="collection"')]
        body = body.replace(CLOCK, symbols)
        for f in ("collection-player.js", "atlas.js", "research-maps.js", "collection-catalogue.js", "research-browse.js", "Poster.jpg", *sorted(p.name for p in self.live.glob("lakki-*.jpg"))):
            shutil.copy(self.live / f, self.out / "live" / f)
        text = body + self.localise(part)
        self.save("market.html", text + self.foot(js=[f"live/{j}" for j in ("collection-player.js", "atlas.js", "research-maps.js", "collection-catalogue.js", "research-browse.js")]))
        for f in ("collection-catalogue.js", "research-browse.js"):
            p = self.out / "live" / f
            t = p.read_text(encoding="utf-8")
            t = re.sub(r'"((?:lakki|Canopy|Poster|crown|gate|sky|turn|stalls|overhead|belface|balustrade|colonnade|lantern|northgate)[\w-]*\.jpg)', r'"live/\1', t)
            p.write_text(t, encoding="utf-8")

    # Buildings

    def views(self, key):
        """Every picture of a building, in the order of the guide, then those it leaves out."""
        p, out, seen = PLACES[key], [], set()
        for s in p["stills"]:
            name = f"{key}-{s['view']}"
            seen.add(name)
            if (EARLY / f"{name}-800.jpg").exists():
                out.append((name, s.get("caption") or s["alt"].rstrip(".") + ".", s["alt"]))
        for name, alt in W["views"].items():
            if name.split("-")[0] == key and name not in seen and (EARLY / f"{name}-800.jpg").exists():
                out.append((name, alt + ".", alt))
        left = set(W["leave"])
        return [v for v in out if v[0] not in left]

    def large(self, address):
        big = address.replace("-800.jpg", "-1600.jpg")
        return big if (self.out / big).exists() else address

    def told_in(self):
        """Which chapters speak of a building: by a link, by a picture from the model or by one from the archive."""
        if not hasattr(self, "_told"):
            self._told = {}
            for c in CHAPTERS:
                part = section_of(c)
                keys = set(re.findall(r'href="#([\w-]+)"', part)) | {n.split("-")[0] for n in re.findall(r"media/stills/([\w-]+)", part)}
                old = {re.sub("-900$", "", n) + ".jpg" for n in re.findall(r"archive/([\w-]+)\.jpg", part)}
                keys |= {k for k, v in HELD.items() if old & set(v) - {"aerial.jpg", "base-plan.jpg", "square.jpg"}}
                keys |= {k for k, v in ISLAND.items() if old & set(v["held"]) - {"battery-227.jpg"} or re.search(rf'island\.html\?place=({"|".join(SITES[k]["model"]) or "-"})\b', part)}
                for k in keys & set(SITES):
                    self._told.setdefault(k, []).append(c)
        return self._told

    def linked(self, part, c):
        """The first time a chapter speaks of a building the words lead there. No word changes."""
        have = set(re.findall(r'href="\.\./buildings/([\w-]+)\.html', part))
        def words(m):
            text = m[0]
            for key, said in [*SHAPE["said_in"].get(c, {}).items(), *SHAPE["said"].items()]:
                if key in have or (key == "lepida" and "airmen" in have):
                    continue
                bits = re.split(r"(<a\b.*?</a>|<[^>]+>)", text, flags=re.S)
                for i, b in enumerate(bits):
                    if not b.startswith("<") and re.search(said, b):
                        bits[i] = re.sub(said, lambda n: f'<a href="../buildings/{key}.html">{n[0]}</a>', b, count=1)
                        have.add(key)
                        break
                text = "".join(bits)
            return text
        part = re.sub(r"<p>.*?</p>", words, part, flags=re.S)
        for k in have:
            if c not in self.told_in().setdefault(k, []):
                self.told_in()[k] = sorted([*self.told_in()[k], c], key=CHAPTERS.index)
        return part

    def names(self, text, up=""):
        """An architect's name leads to the architect's page, once."""
        text = E(text)
        for k, n in W["architects"].items():
            text = text.replace(n, f'<a href="{up}architects.html#{k}">{n}</a>', 1)
        return text

    def ways(self, key, up=""):
        s = SITES[key]
        out = ""
        if s["state"] != "never":
            out += f'<a href="{up}map.html#{"leros" if key in ISLAND else "21-April-1938"}-{key}">{W["ways"]["map"]}</a>'
        if s["model"]:
            out += f'<a href="{up}map.html#3d-{key}">{W["ways"]["model"]}</a><a href="{up}map.html#walk-{key}">{W["ways"]["walk"]}</a>'
        if key in INSIDE:
            out += f'<a href="{up}walk.html#{key}">{W["ways"]["inside"]}</a>'
        return f'<p class="go">{out}</p>' if out else ""

    def near(self, key, up):
        """Where the building comes up elsewhere: its chapters, its architect's other work."""
        cols = ""
        told = self.told_in().get(key)
        if told:
            cols += f'<div><h3>{W["near"]["story"]}</h3><ul>' + "".join(f'<li><a href="{up}story/{c}.html">{self.chapter_title(c)}</a></li>' for c in told) + ('<li><a href="../battle.html">' + W["title"]["battle"] + "</a></li>" if "war" in told else "") + "</ul></div>"
        for a in SITES[key]["by"]:
            others = [k for k in [*ORDER, *ISLAND] if k != key and a in SITES[k]["by"]]
            if others:
                cols += f'<div><h3><a href="{up}architects.html#{a}">{W["architects"][a]}</a></h3><ul>' + "".join(f'<li><a lang="it" href="{k}.html">{E((PLACES.get(k) or ISLAND[k])["it"])}</a></li>' for k in others) + "</ul></div>"
        return f'<nav class="near" aria-label="{W["near"]["label"]}">{cols}</nav>' if cols else ""

    def many(self, views, up, mark, kind="model"):
        """The first six pictures, and the others on request."""
        if len(views) < 9:
            return self.wall(views, up, mark, kind)
        return self.wall(views[:5], up, mark, kind) + f'<details class="rest"><summary>{W["rest"].format(len(views))}</summary>{self.wall(views[5:], up, mark, kind, first=False)}</details>'

    def slide(self, a, b, alt, up, left, right, caption):
        return (f'<figure class="slide"><div class="pair-frame" style="aspect-ratio:{self.sizes[a][0]}/{self.sizes[a][1]}">{self.img(a, alt, up)}{self.img(b, "The same view in the model", up)}<b>{left}</b><b>{right}</b><i></i>'
                f'<input type="range" min="0" max="100" value="50" aria-label="{W["block"]["slide"]}"></div><figcaption>{caption}</figcaption></figure>')

    def following(self, key, up):
        every = [*ORDER, *ISLAND]
        k = every[(every.index(key) + 1) % len(every)]
        if k in ISLAND:
            pic, alt = self.face(k)
            name = ISLAND[k]["it"]
        else:
            nv = next(v for v in self.views(k) if v[0] == (W["lead"].get(k) or v[0]))
            pic, alt, name = self.render(nv[0]), nv[2], PLACES[k]["it"]
        return f'<a class="next" href="{k}.html">{self.img(pic, alt, up)}<span>{W["next"]}<b lang="it">{E(name)}</b></span></a>'

    def building(self, key):
        p, up = PLACES[key], "../"
        views = self.views(key)
        group = next(g for g in GROUPS if key in g[2])
        outside, rooms = [v for v in views if v[0] not in INDOORS], [v for v in views if v[0] in INDOORS]
        lead = next((v for v in outside if v[0] == W["lead"].get(key)), outside[0])
        outside.remove(lead)
        outside.sort(key=lambda v: 0 if re.search(r"-(front|square|sea|corner|air|tower|curve|piazza|street|along|row)$", v[0]) else 1)
        more = {s: (m, self.stills(n)) for s, m, n in W["more"].get(key, [])}
        outside += more.get("outside", ("", []))[1]
        rooms += more.get("rooms", ("", []))[1]
        held = [f for f in HELD.get(key, [])]
        ink = [f for f in held if f in W["ink"]]
        today = W["today"].get(key)
        faces = []
        if today:
            year = next((i.get("year") for i in self.gallery() if i["src"].startswith(today[0])), None)
            faces.append(("today", f'{W["switch"]["now"]}, {year}' if year else W["switch"]["now"], self.photo(today[0]), today[1], E(today[1]) + "."))
        first = W["first"].get(key) or next((f for f in held), None)
        if first:
            r = CAPTIONS[first]
            faces.append(("old", W["switch"]["old"], self.old(first), r["caption"], E(r["caption"]) + f' <span class="credit">{E(r["source"])}</span>'))
        paper = key in ("ginnasio", "airmen")
        word = W["mark"]["paper"] if paper else W["mark"]["model"]
        faces.append(("model", W["switch"]["paper"] if paper else W["switch"]["then"], self.render(lead[0]), lead[2], f'<a class="mark" href="../making.html">{word}</a> {E(lead[1])}'))
        if not today:
            faces.sort(key=lambda f: f[0] != "model")
        tabs = "".join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" data-face="{i}">{f[1]}</button>' for i, f in enumerate(faces))
        shows = "".join(f'<figure class="{f[0]}"{"" if i == 0 else " hidden"}><button type="button" class="big" data-big="{up}{self.large(f[2])}" aria-label="Enlarge: {E(f[3], True)}">{self.img(f[2], f[3], up, eager=i == 0)}</button><figcaption>{f[4]}</figcaption></figure>' for i, f in enumerate(faces))
        facts = [("Architect", self.names(p.get("architect") or "", up)), ("Dates", E(p.get("dates") or "")), ("Where", E(p.get("where") or "")), ("What is left", W["state"][SITES[key]["state"]] + (f'. {E(p["status"])}' if p.get("status") and SITES[key]["state"] == "lost" else "")),
                 ("Today", E(p.get("today") or "")), ("Can you go in?", E(p.get("enter") or ""))]
        dl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts if b)
        parts, jump = [], []

        def add(id_, name, body, cls=""):
            jump.append((id_, re.sub("<[^>]+>", "", name)))
            parts.append(f'<section id="{id_}" class="block {cls}"><h2>{name}</h2>{body}</section>')

        tale = p.get("tale")
        text = "".join(f"<p>{E(t)}</p>" for t in p["text"])
        aside = f'<aside class="told"><h3>{E(tale["title"])}</h3><p>{E(tale["text"])}</p></aside>' if tale else ""
        essay = f'<p class="on"><a href="../market.html">{W["essay"]}</a></p>' if key == "market" else ""
        parts.append(f'<section class="words"><div class="prose">{text}{essay}</div>{aside}</section>')
        ours = W["ours"].get(key)
        floors = self.floors(key)
        if ink or ours or floors:
            body = "".join(self.archive(f, up) for f in ink)
            if ours:
                addr = self.put(REVIEW / "drawings" / f"{ours[0]}.png", "drawn")
                body += self.figure("old", addr, ours[1], f'<span class="mark">{W["mark"]["drawn"]}</span> {E(ours[1])}.', up)
            add("plans", W["block"]["plans"], f'<div class="hang">{body}</div>{floors}' + (f'<p class="on"><a href="../townplan.html">{W["ways"]["plan"]}</a></p>' if key in W["onplan"] else ""))
        elif key in W["onplan"]:
            add("plans", W["block"]["plans"], f'<div class="hang">{self.archive("plan-1934.jpg", up)}</div><p class="on"><a href="../townplan.html">{W["ways"]["plan"]}</a></p>')
        spot = {"market": ("market-1936", "market-1936.jpg"), "regina": ("regina", "regina-card.jpg")}.get(key)
        if spot:
            base = REVIEW / "ideas" / "page" / "compare"
            a, b = self.put(base / f"{spot[0]}-drawing-800.jpg", "pictures"), self.put(base / f"{spot[0]}-model-800.jpg", "pictures")
            r = CAPTIONS[spot[1]]
            add("spot", W["block"]["spot"], self.slide(a, b, r["caption"], up, W["switch"]["old"], W["switch"]["then"], f'{E(r["caption"])} <span class="credit">{E(r["source"])}</span>'))
        prints = [f for f in held if f not in ink and f != first]
        if prints:
            add("photographs", W["block"]["photographs"], '<div class="hang">' + "".join(self.archive(f, up) for f in prints) + "</div>")
        now = [i for i in self.now(key) if not today or not i["src"].startswith(today[0])]
        if now:
            shots = [self.shot(i, up) for i in now]
            rest = f'<details class="rest"><summary>{W["rest"].format(len(shots))}</summary><div class="hang">{"".join(shots[3:])}</div></details>' if len(shots) > 4 else ""
            add("now", W["block"]["now"], f'<div class="hang">{"".join(shots[:3] if rest else shots)}</div>{rest}')
        if outside:
            add("outside", W["block"]["outside"] if not paper else W["block"]["paper"], self.many(outside, up, word))
        if rooms:
            add("rooms", W["block"]["rooms"], self.many(rooms, up, word))
        for s, kind in (("shelter", "model"), ("august", "dream")):
            if s in more:
                name = W["block"][s] if s == "shelter" else f'<a href="../story/august.html">{W["block"][s]}</a>'
                add(s, name, self.wall(more[s][1], up, W["mark"][more[s][0]], kind))
        if p.get("rests"):
            add("know", W["block"]["know"], f'<p class="lead">{E(p["rests"])}</p>')
        src = "".join(f'<li><a href="{E(s["url"], True)}" target="_blank" rel="noopener">{E(s["text"])}</a></li>' if s.get("url") and not s["url"].startswith(OLD) else
                      f'<li>{E(s["text"])}</li>' if not s.get("url") else f'<li><a href="../{E(inside(s["url"]), True)}">{E(s["text"])}</a></li>' for s in p["sources"])
        add("sources", W["block"]["sources"], f'<details><summary>{len(p["sources"])} {W["block"]["open"] if len(p["sources"]) > 1 else "source"}</summary><ol>{src}</ol></details>')
        self.sheet(key, p["it"], p["en"], p["text"][0], f'<a href="../buildings.html#{group[0]}">{group[1]}</a>', f'<div class="faces">{shows}<div class="switch" role="group" aria-label="{W["switch"]["label"]}">{tabs}</div></div>', dl, jump, parts)

    def sheet(self, key, it, en, about, over, faces, dl, jump, parts):
        """The frame that all 32 buildings share."""
        up = "../"
        jumps = "".join(f'<a href="#{i}">{n}</a>' for i, n in jump) if len(jump) > 1 else ""
        body = self.head(f"{it} · Portolago", re.sub("<[^>]+>", "", html.unescape(about)), up, "buildings.html")
        body += f"""<main id="content" class="sheet">
<div class="title"><p class="over">{over}</p><h1 lang="it">{E(it)}</h1><p class="also">{E(en)}</p>{self.ways(key, up)}</div>
{faces}
<dl class="strip">{dl}</dl>
<nav class="jump" aria-label="On this page">{jumps}</nav>
{''.join(parts)}
{self.near(key, up)}
{self.following(key, up)}
</main>"""
        self.save(f"buildings/{key}.html", body + self.foot(up))

    def face(self, key):
        """The picture that stands for a place on the rest of Leros."""
        p = ISLAND[key]
        src, alt = p["stills"][0] if p["stills"] else (p["slide"][0][1][0] + ".jpg", html.unescape(p["slide"][0][1][1]))
        return self.put(GUIDE / src, "island"), alt

    def place(self, key):
        p, up = ISLAND[key], "../"
        pic, alt = self.face(key)
        word, parts, jump = W["mark"]["model"], [], []
        shots = [(self.put(GUIDE / a, "island"), b + ".", b) for a, b in p["stills"]]
        if p["slide"]:
            two, label = p["slide"]
            a, b = (self.put(GUIDE / f"{n}.jpg", "island") for n, _ in two)
            faces = '<div class="faces">' + self.slide(a, b, html.unescape(two[0][1]), up, label, W["switch"]["model"], f'<a class="mark" href="../making.html">{word}</a> {E(html.unescape(two[1][1]))}.') + "</div>"
        else:
            shots = shots[1:]
            faces = f'<div class="faces">{self.figure("model", pic, alt, E(alt) + ".", up, mark=word)}</div>'

        def add(id_, name, body):
            jump.append((id_, name))
            parts.append(f'<section id="{id_}" class="block"><h2>{name}</h2>{body}</section>')
        text = "".join(f"<p>{turn_links(x, up)}</p>" for x in p["text"])
        tale = ""
        if p["tale"]:
            m = re.match(r"<b>(.*?)</b>(.*?)(<span>.*</span>)?$", p["tale"].strip(), re.S)
            tale = f'<aside class="told"><h3>{m[1].rstrip(".")}</h3><p>{turn_links(m[2].strip(), up)}</p><p class="credit">{turn_links(m[3] or "", up)}</p></aside>'
        parts.append(f'<section class="words"><div class="prose">{text}</div>{tale}</section>')
        ink = [f for f in p["held"] if f in W["ink"]]
        prints = [f for f in p["held"] if f not in ink]
        if ink:
            add("plans", W["block"]["plans"], '<div class="hang">' + "".join(self.archive(f, up) for f in ink) + "</div>")
        if prints:
            add("photographs", W["block"]["photographs"], '<div class="hang">' + "".join(self.archive(f, up) for f in prints) + "</div>")
        if shots:
            add("outside", W["block"]["outside"], self.wall(shots, up, word))
        dl = f'<div><dt>Where</dt><dd>{E(p["spot"])}</dd></div>' + "".join(f'<div><dt>Architect</dt><dd>{self.names(" and ".join(W["architects"][a] for a in SITES[key]["by"]), up)}</dd></div>' if SITES[key]["by"] else "")
        self.sheet(key, p["it"], p["en"], re.sub("<[^>]+>", "", p["text"][0]), '<a href="../buildings.html#leros">' + W["leros"] + "</a>", faces, dl, jump, parts)

    @staticmethod
    def spread(n):
        """How many pictures stand in each row: two and three by turns, and never one left over."""
        if n == 1:
            return ["most"]
        out, row = [], 2
        while n:
            take = n if n < 4 else 2 if n == 4 else row
            out += ["half" if take == 2 else "third"] * take
            n, row = n - take, 5 - row
        return out

    def wall(self, views, up, mark, kind="model", first=True):
        cells = zip(views, self.spread(len(views)))
        head = f'<p class="mark first-mark"><a href="{up}making.html">{mark}</a></p>' if first else ""
        return f'{head}<div class="wall">' + "".join(self.figure(kind, self.render(name), alt, E(cap), up, cls=cls, wide="50vw", mark=mark) for (name, cap, alt), cls in cells) + "</div>"

    @staticmethod
    def stills(names):
        return [(n, W["stills"][n][1] + ".", W["stills"][n][1]) for n in names]

    def hang(self, chapter, part):
        """Hang the rows of pictures in a chapter, each after the block of text it belongs to."""
        for words, mark, names in W["hang"].get(chapter, []):
            at = part.index(words)
            end = part.index("</div>", at) + 6
            # to the end of the block that holds the words
            start = part.rindex('<div class="telling', 0, at)
            depth = 0
            for m in re.finditer(r"<div\b|</div>", part[start:]):
                depth += 1 if m[0] != "</div>" else -1
                if depth == 0:
                    end = start + m.end()
                    break
            row = self.wall(self.stills(names), "../", W["mark"][mark], first=False)
            part = part[:end] + row.replace('<div class="wall">', '<div class="wall wide row">', 1) + part[end:]
        return part

    def card(self, k):
        s = SITES[k]
        if k in ISLAND:
            p = ISLAND[k]
            pic, alt = self.face(k)
            pics = self.img(pic, alt, extra=' class="then"')
            line, old = p["spot"], next((f for f in p["held"] if f not in W["ink"]), None) or next(iter(p["held"]), None)
        else:
            p = PLACES[k]
            v = next(v for v in self.views(k) if v[0] == (W["lead"].get(k) or v[0]))
            pics = self.img(self.render(v[0]), v[2], extra=' class="then"')
            line, old = p["dates"], W["first"].get(k) or next(iter(HELD.get(k, [])), None)
        if old:
            pics += self.img(self.old(old), CAPTIONS[old]["caption"], extra=' class="was"')
        by = " and ".join(W["architects"][a] for a in s["by"])
        state = f'<i class="s-{s["state"]}">{W["state"][s["state"]]}</i>' if s["state"] else ""
        return f'<li data-by="{" ".join(s["by"])}" data-state="{s["state"]}" data-where="{"leros" if k in ISLAND else "lakki"}"><a href="buildings/{k}.html"><span class="pic">{pics}</span><b lang="it">{E(p["it"])}</b><span>{E(p["en"])}</span><small>{E(line)}</small>' + (f'<small class="by">{by}</small>' if by else "") + f"{state}</a></li>"

    def buildings(self):
        out = "".join(f'<section class="block" id="{gid}"><h2>{name}</h2><ul class="cards">{"".join(self.card(k) for k in keys)}</ul></section>' for gid, name, keys in GROUPS)
        out += f'<section class="block" id="leros"><h2>{W["leros"]}</h2><ul class="cards">{"".join(self.card(k) for k in ISLAND)}</ul></section>'
        sw = f'<div class="switch" role="group" aria-label="{W["switch"]["label"]}" data-cards><button type="button" aria-pressed="true" data-when="then">{W["switch"]["then"]}</button><button type="button" aria-pressed="false" data-when="was">{W["switch"]["old"]}</button></div>'
        pick = "".join(f'<label>{W["pick"][n]}<select data-pick="{n}"><option value="">{W["pick"]["all"]}</option>{"".join(f"<option value={v}>{t}</option>" for v, t in o)}</select></label>' for n, o in
                       (("where", [("lakki", "Lakki"), ("leros", W["leros"])]), ("by", W["architects"].items()), ("state", W["state"].items())))
        body = self.head("The buildings · Portolago", W["about"]["buildings"], here="buildings.html")
        body += f'<main id="content" class="sheet"><div class="title"><h1>{W["title"]["buildings"]}</h1><p class="also">{self.section_lead("buildings")}</p>{sw}</div><form class="picks" data-picks>{pick}<output></output><a href="townplan.html">{W["title"]["planplain"]}</a><a href="architects.html">{W["title"]["architectsplain"]}</a></form>{out}</main>'
        self.save("buildings.html", body + self.foot())

    def architects(self):
        lives = json.loads((HERE / "architects.json").read_text(encoding="utf-8")) if (HERE / "architects.json").exists() else {}
        out = ""
        for a, name in W["architects"].items():
            cards = ""
            for k in [*ORDER, *ISLAND]:
                if a in SITES[k]["by"]:
                    cards += self.card(k)
            life = "".join(f"<p>{E(x)}</p>" for x in lives.get(a, {}).get("text", [])) or f'<p class="soon">{W["life"]}</p>'
            out += f'<section class="block" id="{a}"><h2>{name}</h2><div class="prose lifes">{life}</div><ul class="cards">{cards}</ul></section>'
        body = self.head("The architects · Portolago", W["about"]["architects"], here="buildings.html")
        body += f'<main id="content" class="sheet"><div class="title"><p class="over"><a href="buildings.html">{W["title"]["buildingsplain"]}</a></p><h1>{W["title"]["architects"]}</h1></div>{out}</main>'
        self.save("architects.html", body + self.foot())

    def townplan(self):
        f = HERE / "townplan.json"
        text = "".join(f"<p>{E(x)}</p>" for x in json.loads(f.read_text(encoding="utf-8"))["text"]) if f.exists() else ""
        body = self.head("The town plan · Portolago", W["about"]["townplan"], here="buildings.html")
        body += f"""<main id="content" class="sheet"><div class="title"><p class="over"><a href="buildings.html">{W["title"]["buildingsplain"]}</a></p><h1>{W["title"]["plan"]}</h1><p class="go"><a href="map.html#21-April-1938">{W["ways"]["map38"]}</a><a href="map.html#3d">{W["ways"]["model"]}</a><a href="story/lire.html">{W["chapter"]} 2, {re.sub("<[^>]+>", "", self.chapter_title("lire"))}</a></p></div>
{f'<section class="words"><div class="prose">{text}</div></section>' if text else ""}
<section class="block plans">{self.archive("plan-1933.jpg")}{self.archive("plan-1934.jpg")}{self.archive("aerial.jpg")}</section></main>"""
        self.save("townplan.html", body + self.foot())

    # Visit

    def visit(self):
        walk = json.loads((HERE / "walk.json").read_text(encoding="utf-8"))
        town = json.loads(re.search(r"\{.*\}", (GUIDE / "data" / "town-data.js").read_text(encoding="utf-8"), re.S)[0])
        shapes, numbers, seen = "", "", {}
        for p in town["parts"]:
            if p["from"] <= 1939 and p["sure"] != "underground":
                shapes += f'<path class="b" d="{p["d"]}"/>'
        stops = ""
        for i, s in enumerate(walk, 1):
            photo = self.old(s["photo"])
            r = CAPTIONS[s["photo"]]
            m = PLACES[s["shop"]]["map"]
            n = seen[s["shop"]] = seen.get(s["shop"], -1) + 1
            numbers += f'<a href="#{s["key"]}"><circle cx="{m["x"] + n * 26}" cy="{m["y"]}" r="13"/><text x="{m["x"] + n * 26}" y="{m["y"] + 5}">{i}</text></a>'
            room = self.put(EARLY / s["room"], "pictures")
            if (LARGE / s["room"].replace("-800", "")).exists():
                self.put(LARGE / s["room"].replace("-800", ""), "pictures", s["room"].replace("-800", "-1600"))
            view = s["room"][:-8]
            alt = next((v[2] for v in self.views(s["shop"]) if v[0] == view), W["views"].get(view, PLACES[s["shop"]]["it"]))
            x, y = s["at"]
            extra = "".join(f"<p>{E(s[k])}</p>" for k in ("detail", "people") if s.get(k))
            stops += f"""<section class="stop" id="{s["key"]}"><div class="stop-photo"><figure class="old"><button type="button" class="big" data-big="{photo}" aria-label="Enlarge: {E(r["caption"], True)}">{self.img(photo, r["caption"], wide="60vw")}<i style="left:{x * 100:.1f}%;top:{y * 100:.1f}%"></i></button><figcaption><span class="credit">{E(s["source"])}</span></figcaption></figure></div>
<div class="stop-words"><p class="no">{i}</p><h2>{E(s["title"])}</h2><div class="prose">{extra}</div>{f'<p class="note">{E(s["year"])}</p>' if s.get("year") else ""}
{self.figure("model", room, alt, E(s["inside"]), wide="30vw")}<p class="go"><a class="main" lang="it" href="buildings/{s["shop"]}.html">{E(PLACES[s["shop"]]["it"])}</a><a href="map.html#Today-{s["shop"]}">{W["ways"]["today"]}</a></p><p class="then">{E(s["next"])}</p></div></section>"""
        base = town["base"]
        plan = f'<svg class="walk-map" viewBox="380 40 600 520" role="img" aria-label="The nine stops of the walk on the map of Lakki"><rect x="-400" y="-400" width="2000" height="1700" class="m-water"/><g class="m-land">{base["land"]}<rect x="-400" y="-900" width="2000" height="950"/></g><g class="m-streets">{base["streets"]}</g>{shapes}{numbers}</svg>'
        left = rest = ""
        for k in ORDER:
            if SITES[k]["state"] in ("stands", "part"):
                if k in W["today"]:
                    f, alt = W["today"][k]
                    year = next((i.get("year") for i in self.gallery() if i["src"].startswith(f)), None)
                    left += f'<li><a href="buildings/{k}.html"><span class="pic plain">{self.img(self.photo(f), alt)}</span><b lang="it">{E(PLACES[k]["it"])}</b><span>{E(PLACES[k]["en"])}</span><small>{W["switch"]["now"]}{f", {year}" if year else ""}</small></a></li>'
                else:
                    rest += f'<li><a lang="it" href="buildings/{k}.html">{E(PLACES[k]["it"])}</a><span>{E(PLACES[k]["en"])}</span></li>'
        extra = HERE / "visit.json"
        way = json.loads(extra.read_text(encoding="utf-8")) if extra.exists() else {}
        def told(k):
            return "".join(f'<div><dt>{E(x["name"])}</dt><dd>{E(x["text"])}' + (f' <a href="{E(x["url"], True)}" target="_blank" rel="noopener">{E(x["source"])}</a>' if x.get("url") else "") + "</dd></div>" for x in way.get(k, []))
        getting = f'<dl class="strip">{told("getting")}</dl>' if way.get("getting") else f'<p class="soon">{W["soon"]}</p>'
        body = self.head("Visit Lakki · Portolago", W["about"]["visit"], here="visit.html")
        body += f"""<main id="content" class="sheet"><div class="title"><h1>{W["title"]["visit"]}</h1><nav class="jump" aria-label="On this page"><a href="#walk">{W["block"]["walk"]}</a><a href="#today">{W["block"]["stands"]}</a><a href="#leros">{W["leros"]}</a><a href="#getting">{W["block"]["getting"]}</a></nav></div>
<section class="block" id="walk"><div class="walk-head"><h2>{W["block"]["walk"]}</h2>{plan}</div>{stops}</section>
<section class="block" id="today"><h2>{W["block"]["stands"]}</h2><ul class="cards">{left}</ul><ul class="also-here">{rest}</ul></section>
<section class="block" id="leros"><h2>{W["leros"]}</h2><ul class="cards">{"".join(self.card(k) for k in ISLAND)}</ul></section>
<section class="block" id="getting"><h2>{W["block"]["getting"]}</h2>{getting}</section></main>"""
        self.save("visit.html", body + self.foot())

    def section_lead(self, id_):
        part = self.section(id_)
        m = re.search(r"</h2>\s*<p>(.*?)</p>", part, re.S)
        return turn_links(m[1]) if m else ""

    def section(self, id_):
        return section_of(id_)

    # The story

    def chapter_title(self, id_):
        return re.search(rf'<h2 id="{id_}-title">(.*?)</h2>', GUIDE_HTML, re.S)[1]

    def dress(self, part, up):
        """Give a part of the guide this site's pictures, links and marks."""
        def figure(m):
            f = m[0]
            if "media/film/" in f or re.search(r"stills/raid", f):
                return ""
            names = re.findall(r'src="media/stills/([\w-]+?)(?:-1600|-800)?\.jpg"', f)
            if names and any(self.render(n) is None for n in names):
                return ""
            if names:
                f = f.replace("<figure", "<figure data-kind=model", 1)
                when = "dream" if "story-climb" in f and "2040" in f else next((k for k, v in W["when"].items() if names[0] in v), "model")
                mark = f'<a class="mark" href="{up}making.html">{W["mark"][when]}</a> '
                f = f.replace("<figcaption>", "<figcaption>" + mark, 1)
            return f
        part = re.sub(r"<figure\b.*?</figure>", figure, part, flags=re.S)

        def still(m):
            tag = m[0]
            n = re.search(r"media/stills/([\w-]+?)(?:-1600|-800)?\.jpg", tag)
            if n:
                return self.img(self.render(n[1]), html.unescape(re.search(r'alt="([^"]*)"', tag)[1]), up, extra="".join(f" {x}" for x in re.findall(r'data-[a-z]+="[^"]*"', tag)))
            n = re.search(r'src="(archive|island)/([\w-]+?)(-900)?\.jpg"', tag)
            if n:
                src = GUIDE / n[1] / f"{n[2]}.jpg"
                a = self.put(src, n[1])
                return self.img(a, html.unescape(re.search(r'alt="([^"]*)"', tag)[1]), up, extra=' class="paper"' if 'class="ink"' in tag else "")
            return tag
        part = re.sub(r"<img\b[^>]*>", still, part)
        part = re.sub(r'data-large="((?:archive|island)/[\w-]+\.jpg)"', lambda m: (self.put(GUIDE / m[1], m[1].split("/")[0]), f'data-big="{up}{m[1]}"')[1], part)
        part = turn_links(part, up)
        part = re.sub(r'href="#(map|buildings|lost|films|island|history|made)"', lambda m: f'href="{up}{dict(map="map", buildings="buildings", lost="buildings", films="films", island="buildings", history="story", made="making")[m[1]]}.html"', part)
        part = re.sub(rf'href="#({"|".join(ORDER)})"', lambda m: f'href="{up}buildings/{m[1]}.html"', part)
        return re.sub(rf'href="#({"|".join(CHAPTERS)})"', lambda m: f'href="{up}story/{m[1]}.html"', part)

    @staticmethod
    def main_title(part):
        return re.sub(r"<h2\b(.*?)</h2>", r"<h1\1</h1>", part, count=1, flags=re.S)

    def dream(self, up="", some=99):
        """The imagined night. Every picture of it says that it is imagined."""
        return '<div class="wall">' + "".join(self.figure("dream", self.put(REVIEW / "films" / "board" / f, "board", f.replace("/", "-")), t, E(t) + ".", up, cls=c) for f, t, c in W["august"][:some]) + "</div>"

    def story(self):
        pages = [*CHAPTERS]
        for i, c in enumerate(pages):
            part = self.dress(self.section(c), "../")
            part = re.sub(r"^<section [^>]*>", "", part)
            part = self.main_title(re.sub(r"</section>\s*$", "", part))
            part = self.linked(self.hang(c, part), c)
            if c == "august":
                part += f'<section class="wide">{self.dream("../")}</section>'
            nxt = pages[i + 1] if i + 1 < len(pages) else None
            on = f'<a class="turn" href="{nxt}.html"><span>{W["chapter"]} {i + 2}</span>{self.chapter_title(nxt)}</a>' if nxt else f'<a class="turn" href="../films.html"><span>{W["next"]}</span>{W["title"]["films"]}</a>'
            if c == "war":
                on = f'<a class="turn" href="../battle.html"><span>{W["longer"]}</span>{W["title"]["battle"]}</a>' + on
            title = re.sub("<[^>]+>", "", self.chapter_title(c))
            body = self.head(f"{title} · Portolago", W["about"]["story"], "../", "story.html", cls="read" + (" night" if c in ("war", "august") else ""))
            body += f'<main id="content"><p class="count"><a href="../story.html">{W["title"]["storyplain"]}</a> <span>{i + 1} / {len(pages)}</span></p>{part}<div class="turns">{on}</div></main>'
            self.save(f"story/{c}.html", body + self.foot("../"))
        cards = ""
        for i, c in enumerate(CHAPTERS):
            f = W["chapterpic"][c]
            pic = self.img(self.render(f), "", extra=' class="then"') if not f.endswith(".jpg") else self.img(self.old(f), "", extra=' class="then"')
            cards += f'<li><a href="story/{c}.html"><span class="pic {"model" if not f.endswith(".jpg") else "old"}">{pic}</span><small>{i + 1}</small><b>{self.chapter_title(c)}</b></a></li>'
        dates = self.dress(self.section("history"), "")
        dates = re.sub(r"^<section [^>]*>|</section>\s*$", "", dates)
        body = self.head("The story · Portolago", W["about"]["story"], here="story.html")
        body += f"""<main id="content" class="sheet"><div class="title"><h1>{W["title"]["story"]}</h1></div>
<ol class="cards chapters">{cards}</ol>
<section class="block longer"><a class="turn" href="market.html"><span>{W["longer"]}</span><i lang="it">Mercato di Portolago</i></a><a class="turn" href="battle.html"><span>{W["longer"]}</span>{W["title"]["battle"]}</a></section>
<section class="block dates" id="dates">{dates}</section></main>"""
        self.save("story.html", body + self.foot())

    def battle(self):
        h = (ROOT / "docs" / "battle-of-leros.html").read_text(encoding="utf-8")
        intro = re.search(r'<h1>.*?</h1><p class="lede">(.*?)</p>', h, re.S)[1]
        text = h[h.index('<div class="article">') + 21:h.index('<div class="links">')]
        text = re.sub(r'href="((?:maps|island|film|drawings|buildings)\.html[^"]*)"', lambda m: f'href="{inside(OLD + html.unescape(m[1]))}"', text)
        text = re.sub(r"(<h2[^>]*>)([^<]*?) · ", r"\1\2<br>", text)
        parts = re.split(r"(?=<h2)", text)
        hang = {1: ["bay-chart.jpg", "battery-227.jpg"], 2: ["olga.jpg", "aerial.jpg"], 3: ["partheni-air.jpg", "sub-base.jpg"], 5: ["church-bombed.jpg", "church-inside.jpg"]}
        out = parts[0]
        for i, t in enumerate(parts[1:], 1):
            out += t + (f'<div class="hang">{"".join(self.archive(f) for f in hang[i])}</div>' if i in hang else "")
        body = self.head("The Battle of Leros, 1943 · Portolago", re.sub("<[^>]+>", "", intro), here="story.html", cls="read night")
        body += f'<main id="content"><p class="count"><a href="story.html">{W["title"]["storyplain"]}</a></p><div class="telling"><h1>{W["title"]["battle"]}</h1><div class="prose"><p class="first">{intro}</p></div></div><div class="long prose">{out}</div><div class="turns"><a class="turn" href="story/lakki.html"><span>{W["next"]}</span>{self.chapter_title("lakki")}</a></div></main>'
        self.save("battle.html", body + self.foot())

    # Films

    def film_card(self, f):
        pic = self.render(f["pic"]) if not f["pic"].startswith("board/") else self.put(REVIEW / "films" / f["pic"], "board", f["pic"][6:].replace("/", "-"))
        state = "" if f.get("open") else f'<span class="soon">{W["soon"]}</span>'
        inner = f'<span class="pic model">{self.img(pic, "")}</span><b>{f["title"]}</b><span>{E(f["line"])}</span>{state}'
        return f'<a class="card" href="{f["to"]}">{inner}</a>' if f["to"] else f'<div class="card">{inner}</div>'

    def films(self):
        play = f'<section class="now"><a class="poster" href="market.html#play">{self.img(self.put(self.live / "Poster.jpg", "live"), "The market from the west square, in the film", eager=True)}<span><b lang="it">Mercato di Portolago</b>02:00</span></a></section>'
        cards = "".join(self.film_card(f) for f in W["films"][1:])
        body = self.head("The films · Portolago", W["about"]["films"], here="films.html")
        body += f"""<main id="content" class="sheet dark"><div class="title"><h1>{W["title"]["films"]}</h1></div>{play}
<section class="block"><h2>{W["block"]["making"]}</h2><div class="three">{cards}</div></section></main>"""
        self.save("films.html", body + self.foot())

    def plans(self, key):
        """The floors of a building, cut from its model by pipeline/vision/walk/plan.py."""
        f = HERE / "plans" / f"{key}.json"
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []

    def floors(self, key):
        """The same floors as drawings for the building's page, all at one scale: north is up, the bar gives the metres."""
        out, all_ = "", self.plans(key)
        if not all_:
            return ""
        x0, y0, x1, y1 = [f(p["box"][i] for p in all_) * 100 for i, f in enumerate((min, min, max, max))]
        long = 5 if x1 - x0 < 2400 else 10 if x1 - x0 < 6000 else 20
        k = max(x1 - x0, (y1 - y0) * 0.8) / 3200                                # lettering and margins keep their size on the page
        m, low = 110 * k, y1 + 230 * k
        for name, p in zip(W["floors"], all_):
            name = p.get("name", name)
            say = f'{PLACES[key]["en"]}: {name[0].lower() + name[1:]}'
            bar = (f'<g class="bar" transform="translate({x0:.0f} {low:.0f})" stroke-width="{11 * k:.1f}" font-size="{105 * k:.0f}"><path d="M0{-28 * k:.0f}V0H{long * 100}V{-28 * k:.0f}"/><text x="{long * 100 + 60 * k:.0f}" y="{12 * k:.0f}">{long} m</text>'
                   f'<path transform="translate({x1 - x0:.0f} 0) scale({k:.3f})" stroke-width="11" d="M0 0V-170M-42-112L0-170L42-112"/><text x="{x1 - x0 - 85 * k:.0f}" y="{12 * k:.0f}" text-anchor="end">N</text></g>')
            w, h = x1 - x0 + 2 * m, low + 60 * k - y0 + m
            out += f'<figure class="floor" style="--a:{w / h:.3f}"><svg role="img" aria-label="{E(say, True)}" viewBox="{x0 - m:.0f} {y0 - m:.0f} {w:.0f} {h:.0f}"><path class="mass" d="{p["mass"]}" fill-rule="evenodd"/><path class="wall" d="{p["d"]}" fill-rule="evenodd"/>{bar}</svg><figcaption><span class="mark">{W["mark"]["drawn"]}</span> {E(name)}</figcaption></figure>'
        return f'<div class="floors">{out}</div>'

    def inside(self):
        """The buildings that can be walked inside, each a file with its light baked in. One page, the building in the address."""
        walks = [w for w in json.loads((HERE / "inside.json").read_text(encoding="utf-8"))["walks"] if (HERE / "walks" / w["file"]).exists()]
        if not walks:
            return
        w = W["inside"]
        for x in walks:
            for f in (x["file"], x["phone"]):
                (self.out / f).unlink(missing_ok=True)
                try: os.link(HERE / "walks" / f, self.out / f)              # half a gigabyte: no second copy where the disk can share it
                except OSError: shutil.copy2(HERE / "walks" / f, self.out / f)
            x["plans"] = self.plans(x["key"])
            x["name"], x["en"] = PLACES[x["key"]]["it"], PLACES[x["key"]]["en"]
        shutil.copy2(ROOT / "docs" / "inside-3d.js", self.out / "inside-3d.js")
        data = json.dumps({"walks": walks, "words": w}, ensure_ascii=False).replace("</", "<\\/")
        body = self.head("On foot · Portolago", w["about"], here="walk.html", cls="onfoot")
        body += f"""<main id="content" class="sheet dark"><div id="stage" data-inside></div><p id="model-wait">{w["wait"]}</p><div class="onfoot-bar"><h1 lang="it"></h1><div class="stops"></div><a class="street" href="map.html#3d">{w["map"]}</a></div><nav class="doors" aria-label="{w["others"]}"><span>{w["others"]}</span></nav></main>
<script type="application/json" id="walks">{data}</script>"""
        self.save("walk.html", body + self.foot(js=["inside.js"]))
        shutil.copy2(HERE / "inside.js", self.out / "inside.js")

    def vision(self):
        """2038: one spot four times, then the places. Uses are proposals and the page says so."""
        v = json.loads((HERE / "2038.json").read_text(encoding="utf-8"))
        w = W["vision"]

        def pic(kind, f):
            if kind == "today":
                return self.photo(f)
            f = Path(f)
            return self.put(REVIEW / f, "board", "-".join(f.parts[-2:]))
        seat, tabs, shows = v["seat"], "", ""
        for i, f in enumerate(seat["faces"]):
            on = i == len(seat["faces"]) - 1
            a = pic(f["kind"], f["picture"])
            mark = {"model": W["mark"]["model"].replace("1938", "1939"), "today": w["photo"], "dream": W["mark"]["dream"]}[f["kind"]]
            tabs += f'<button type="button" aria-pressed="{"true" if on else "false"}" data-seat="{i}">{f["year"]}</button>'
            shows += f'<button type="button" class="big{" on" if on else ""}" data-big="{a}" data-mark="{mark}" aria-label="Enlarge: {E(f["alt"], True)}"{"" if on else " tabindex=-1"}>{self.img(a, f["alt"], eager=True)}</button>'
        rows = ""
        for p in v["places"]:
            k = p["key"]
            place = PLACES.get(k) or ISLAND[k]
            pics, pair = "", ""
            if p.get("dream"):
                pics = self.figure("dream", pic("dream", p["dream"]), p["alt"], "", cls="full")
            if p.get("then"):
                name = self.render(p["then"])
                alt = next((x[2] for x in self.views(k) if x[0] == p["then"]), None) or W["views"].get(p["then"], place["it"]) if k in PLACES else p["alt"]
                pair += self.figure("model", name, alt, "", mark=W["mark"]["plain"] if k not in PLACES else None)
            if p.get("now"):
                year = next((i.get("year") for i in self.gallery() if i["src"].startswith(p["now"])), None)
                pair += self.figure("today", self.photo(p["now"]), f'{place["en"]}, a photograph', f'{w["photo"]}, {year}' if year else w["photo"])
            pics += pair if pair.count("<figure") > 1 else pair.replace('class="model ', 'class="model full ')
            if not p.get("dream"):
                pics += f'<p class="waits">{w["waits"]}</p>'
            facts = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in ((w["use"], E(p["use"])), (w["from"], E(p["from"])), (w["sum"], E(p["sum"]))) if b)
            rows += f'<section class="seen{" done" if p.get("done") else ""}" id="{k}"><div class="seen-pics">{pics}</div><div class="seen-words"><h2><a href="buildings/{k}.html" lang="it">{E(place["it"])}</a></h2><p class="en">{E(place["en"])}</p><dl>{facts}</dl></div></section>'
        body = self.head("2038 · Portolago", w["about"], here="2038.html", cls="future")
        body += f"""<main id="content" class="sheet dark vision"><section class="seat"><div class="seat-frame">{shows}</div>
<div class="seat-bar"><h1>2038</h1><div class="switch" role="group" aria-label="{w["years"]}">{tabs}</div><p><span class="mark"></span> {E(seat["caption"])}</p></div></section>
<p class="flag">{w["flag"]}</p>{rows}</main>"""
        self.save("2038.html", body + self.foot())

    # Map, island, archive, books, making

    def map(self):
        """Lakki by year, the whole island and the island in 3D, as one map."""
        town = json.loads(re.search(r"\{.*\}", (GUIDE / "data" / "town-data.js").read_text(encoding="utf-8"), re.S)[0])
        docs = ROOT / "docs"
        places = []
        for k in ORDER:
            p, s = PLACES[k], SITES[k]
            v = next(v for v in self.views(k) if v[0] == (W["lead"].get(k) or v[0]))
            places.append({"key": k, "it": p["it"], "en": p["en"], "architect": p.get("architect"), "dates": p["dates"], "today": p.get("today"), "state": s["state"], "model": s["model"], "where": "Lakki", "url": f"buildings/{k}.html", "pic": self.render(v[0]), "alt": v[2]})
        for k, p in ISLAND.items():
            pic, alt = self.face(k)
            s = SITES[k]
            places.append({"key": k, "it": p["it"], "en": p["en"], "architect": " and ".join(W["architects"][a] for a in s["by"]), "state": s["state"], "model": s["model"], "where": "Leros", "spot": p["spot"], "url": f"buildings/{k}.html", "pic": pic, "alt": alt})
        js = (docs / "island.js").read_text(encoding="utf-8")
        a = js.index("const guide = {")
        own = {r for s in SITES.values() for r in s["model"]}
        notes = {k: v for k, v in re.findall(r"'?(\w+)'?: '([^']*)'", js[a:js.index("};", a)]) if k not in own}
        data = {k: town[k] for k in ("base", "wall", "kerbs", "parts")} | {"places": places, "notes": notes, "state": W["state"], "spots": W["spots"]}
        data["inside"] = sorted(INSIDE)
        (self.out / "data" / "map-data.js").write_text("window.MAP=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        shutil.copy(HERE / "map.js", self.out / "map.js")
        for f in ("leros-3d.js", "leros-3d.json", "leros-ground.glb", "leros-sites.glb", "island.geojson", "CDLA-Permissive-2.0.txt"):
            shutil.copy(docs / f, self.out / f)
        views = json.loads((docs / "leros-3d.json").read_text(encoding="utf-8"))
        views["views"]["lakki"] = {"angle": 27.0, "eye": [2660, 420, 4700], "target": [2690, 0, 3850]}
        (self.out / "leros-3d.json").write_text(json.dumps(views, separators=(",", ":")), encoding="utf-8")
        isle = re.search(r'<div class="isle">\s*(<svg.*?</svg>)', GUIDE_HTML, re.S)[1]
        isle = re.sub(r'<g class="i-(?:town|place)">.*?</g>', "", isle, flags=re.S).replace("<svg ", '<svg id="isle" ', 1)
        plain = "".join(f'<li><a href="{p["url"]}">{E(p["it"])}<small>{E(p["en"])}</small></a></li>' for p in places)
        L = W["maplabels"]
        body = self.head("The map · Portolago", W["about"]["map"], here="map.html", cls="atlas")
        body += f"""<main id="content">
<div class="atlas-top"><h1>{W["title"]["map"]}</h1>
<div class="switch" role="group" aria-label="{L["scope"]}"><button type="button" data-scope-to="lakki" aria-pressed="true">Lakki</button><button type="button" data-scope-to="leros" aria-pressed="false">{L["whole"]}</button></div>
<div class="switch" role="group" aria-label="{L["mode"]}"><button type="button" data-mode-to="flat" aria-pressed="true">{L["flat"]}</button><button type="button" data-mode-to="3d" aria-pressed="false">3D</button></div></div>
<div class="dates" id="dates"><ol id="years" aria-label="Year"></ol></div>
<div class="atlas-body"><div class="atlas-stage">
<svg id="town-map" viewBox="85 20 900 650" preserveAspectRatio="xMidYMin meet" role="group" aria-label="Map of the north shore of Lakki Bay"></svg>
<div class="zoom" id="zoom"><button type="button" data-zoom="in" aria-label="Zoom in">+</button><button type="button" data-zoom="out" aria-label="Zoom out">−</button></div>
<div id="isle-box" hidden>{isle}</div>
<div id="model" hidden><div id="stage"></div><p id="model-wait"></p><div id="model-bar" hidden><button type="button" id="model-walk">Walk here</button><button type="button" data-move="left" aria-label="Turn left">↺</button><button type="button" data-move="right" aria-label="Turn right">↻</button><button type="button" data-move="in" aria-label="Zoom in">+</button><button type="button" data-move="out" aria-label="Zoom out">−</button><button type="button" id="model-full" aria-label="Full screen">⛶</button></div></div>
<div class="legend" id="key-town"><span><i class="k-new"></i>New since the date before</span><span><i></i>Already standing</span><span><i class="k-open"></i>Standing, its year uncertain</span><span><i class="k-rising"></i>Being built</span><span><i class="k-gone"></i>Lost</span><span><i class="k-under"></i>Underground</span><label><input type="checkbox" id="now"> Today’s streets and houses</label></div>
<div class="legend" id="key-isle" hidden><span><b>▲</b> {L["guns"]}</span></div>
<div class="legend" id="key-model" hidden><label><input type="checkbox" id="lost"> {L["lost"]}</label><span>{L["when"]}</span></div>
</div><section class="leaf" id="leaf" aria-live="polite"><ul class="all">{plain}</ul></section></div>
<p class="atlas-foot">{L["credit"]}</p></main>"""
        self.save("map.html", body + self.foot(js=("data/map-data.js", "map.js")))

    def gallery(self):
        """The photographs and plates of the live page's own gallery."""
        t = (self.live / "collection-catalogue.js").read_text(encoding="utf-8")
        items = json.loads(t[t.index("{"):t.rindex("}") + 1])["items"]
        ours = json.loads((HERE / "today.json").read_text(encoding="utf-8")) if (HERE / "today.json").exists() else {}
        return [{**i, **ours.get(re.sub(r"\?.*", "", i["src"]), {})} for i in items if i.get("src")]

    def now(self, key):
        """Today's photographs of one building, by the words in the live page's own catalogue."""
        want = SHAPE["pictured"].get(key)
        return [i for i in self.gallery() if i["group"] in ("Around Lakki", "Market photographs") and (self.live / re.sub(r"\?.*", "", i["src"])).exists()
                and not re.search("softer colour|warmer colour|second view|closer crop", i["title"])
                and want and re.search(want, i["group"] + " " + (i.get("tags") or ""))]

    def shot(self, i, up="", tail=""):
        f = re.sub(r"\?.*", "", i["src"])
        year = f' <span class="credit">{i["year"]}</span>' if i.get("year") else ""
        return self.figure("today", self.photo(f), i["title"], E(i["title"]) + (f'<span class="note">{E(i["note"])}</span>' if i.get("note") else "") + year + tail, up)

    def archive_page(self):
        of = {}
        for k in SITES:
            for f in HELD.get(k, []) if k in PLACES else ISLAND[k]["held"]:
                of.setdefault(f, []).append(k)
            for i in self.now(k):
                of.setdefault(i["src"], []).append(k)

        def tie(figure, keys):
            """A picture knows its buildings and leads to them."""
            links = "".join(f'<a lang="it" href="buildings/{k}.html">{E((PLACES.get(k) or ISLAND[k])["it"])}</a>' for k in keys)
            return figure.replace("<figure ", f'<figure data-of="{" ".join(keys)}" ', 1).replace("</figcaption>", f'<span class="of">{links}</span></figcaption>' if keys else "</figcaption>", 1)
        seen, prints, ink = set(), [], []
        for name in CAPTIONS:
            if name in seen or not (GUIDE / "archive" / name).exists():
                continue
            seen.add(name)
            (ink if name in W["ink"] else prints).append(tie(self.archive(name), of.get(name, [])))
        mine = "".join(tie(self.shot(i), of.get(i["src"], [])) for i in self.gallery() if i["group"] != "Historical plates" and (self.live / re.sub(r"\?.*", "", i["src"])).exists())
        ours = "".join(tie(self.figure("old", self.put(REVIEW / "drawings" / f"{f}.png", "drawn"), t, f'<span class="mark">{W["mark"]["drawn"]}</span> {E(t)}.'), [k for k, v in W["ours"].items() if v[0] == f]) for f, t in W["sheets"])
        have = {k for v in of.values() for k in v}
        chosen = "".join(f'<option value="{k}">{E((PLACES.get(k) or ISLAND[k])["it"])}, {E((PLACES.get(k) or ISLAND[k])["en"])}</option>' for k in [*ORDER, *ISLAND] if k in have)
        sieve = f'<form class="picks" data-sieve><label>{W["pick"]["building"]}<select><option value="">{W["pick"]["all"]}</option>{chosen}</select></label><output></output></form>'
        files = ""
        for f in notes.files():
            files += f'<li><a href="files/{f.stem}.html">{E(notes.title(f))}</a></li>'
        body = self.head("The archive · Portolago", W["about"]["archive"], here="archive.html")
        body += f"""<main id="content" class="sheet"><div class="title"><h1>{W["title"]["archive"]}</h1><nav class="jump" aria-label="On this page"><a href="#prints">{W["block"]["prints"]}</a><a href="#drawings">{W["block"]["drawings"]}</a><a href="#photographs">{W["block"]["lakki"]}</a><a href="#files">{W["block"]["files"]}</a><a href="books.html">{W["title"]["booksplain"]}</a><a href="making.html">{W["title"]["makingplain"]}</a></nav></div>
{sieve}
<section class="block" id="prints"><h2>{W["block"]["prints"]}</h2><div class="masonry">{"".join(prints)}</div></section>
<section class="block" id="drawings"><h2>{W["block"]["drawings"]}</h2><div class="masonry">{"".join(ink)}{ours}</div></section>
<section class="block" id="photographs"><h2>{W["block"]["lakki"]}</h2><div class="masonry">{mine}</div></section>
<section class="block" id="files"><h2>{W["block"]["files"]}</h2><ol class="files">{files}</ol></section></main>"""
        self.save("archive.html", body + self.foot())

    def files(self):
        """Each research file is a page of its own."""
        books, all_ = notes.library(), notes.files()
        for i, f in enumerate(all_):
            name, (one, last) = notes.title(f), (all_[i - 1], all_[(i + 1) % len(all_)])
            body = self.head(f"{name} · Portolago", W["about"]["file"].format(name), "../", "archive.html", cls="read")
            body += f'''<main id="content" class="sheet"><div class="title"><div><p class="over"><a href="../archive.html#files">{W["block"]["files"]}</a> {i + 1} / {len(all_)}{"" if f.parent == notes.EDITED else W["block"]["working"]}</p><h1>{E(name)}</h1></div></div>
<article class="note">{notes.Page(f, books).body()}</article>
<nav class="turns" aria-label="{W["block"]["files"]}"><a href="{one.stem}.html">← {E(notes.title(one))}</a><a href="{last.stem}.html">{E(notes.title(last))} →</a></nav></main>'''
            self.save(f"files/{f.stem}.html", body + self.foot("../"))

    def books(self):
        shutil.copy(GUIDE / "library.js", self.out / "library.js")
        data = (GUIDE / "data/library-data.js").read_text(encoding="utf-8")
        head, data = data[:data.index("{")], json.loads(data[data.index("{"):data.rindex("}") + 1])
        # A line of a search engine is a lead, not a description. The full list stays in the repository.
        keep = []
        for w in data["works"]:
            if w[5].startswith("Full-text hit") or w[0].startswith("["):
                continue
            w[5] = re.sub(r"^(names the town|mention)\b.*", "Names the town", w[5], flags=re.S)
            if re.search(r"\bIndia\b|Lakhi", w[5]) and "entry on" in w[5]:                # an index line about Lakki in India
                continue
            if '"' in w[5] and re.search(r"[«»<>|~^{}\\=]|//|\d[a-z]\d|[a-z]\W[a-z]\W[a-z]\W", w[5]):          # a scanner's raw text, with its misreadings
                w[5] = "Names the town"
            if w[6] in ("not known", "search inside", "search view", "web", "?", "not given by the search", "web page"):
                w[6] = ""
            keep.append(w)
        data["works"] = keep
        (self.out / "data/library-data.js").write_text(head + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        shutil.copy(GUIDE / "grow.css", self.out / "grow.css")
        h = (GUIDE / "library.html").read_text(encoding="utf-8")
        inner = h[h.index("<main>") + 6:h.index("</main>")].replace("<h1>The <em>library</em></h1>", f"<h1>{W['title']['books']}</h1>")
        body = self.head("Books and papers · Portolago", W["about"]["books"], here="archive.html", css=("grow.css",), cls="mapped")
        self.save("books.html", body + f'<main id="content">{inner}</main>' + self.foot(js=("data/library-data.js", "library.js")))

    def making(self):
        part = self.dress(self.section("made"), "")
        part = re.sub(r"^<section [^>]*>|</section>\s*$", "", self.main_title(part))
        grey = "".join(self.figure("model", self.put(REVIEW / "pictures/grey" / f, "pictures"), t, E(t) + ".", cls="half") for f, t in W["grey"])
        body = self.head("How it’s made · Portolago", W["about"]["making"], here="archive.html", cls="read")
        body += f'<main id="content" class="sheet">{part}<section class="block" id="first"><h2>{W["block"]["first"]}</h2><p class="lead">{W["firstnote"]}</p><div class="wall">{grey}</div></section></main>'
        self.save("making.html", body + self.foot())

    def all(self):
        self.front()
        self.market()
        self.story()
        self.buildings()
        for k in ORDER:
            self.building(k)
        for k in ISLAND:
            self.place(k)
        self.architects()
        self.townplan()
        self.visit()
        self.battle()
        self.films()
        self.vision()
        self.inside()
        self.map()
        self.archive_page()
        self.books()
        self.files()
        self.making()


ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Ccircle cx='20' cy='20' r='19' fill='%239f3827'/%3E%3Cpath d='M20 7V20L30 26' stroke='white' stroke-width='2' fill='none'/%3E%3C/svg%3E"
CLOCK = ('<svg style="display:none" aria-hidden="true"><symbol id="playglyph" viewBox="0 0 24 24"><path d="M6 3L21 12L6 21Z" fill="currentColor" stroke="none"/></symbol><symbol id="clock" viewBox="-24 -24 48 48">' + "".join(f'<path transform="rotate({a})" d="M0 -22V-15" stroke-width="2.1"/>' for a in range(0, 360, 30))
         + '<path d="M-11 3L1 -1L-1 1L-11 3ZM-1 -4L1 13L1 -1L-1 -4Z" stroke-width="1.5"/><circle r="2" fill="currentColor"/></symbol></svg>')


def fetch(live):
    live = Path(live)
    live.mkdir(parents=True, exist_ok=True)
    page = urllib.request.urlopen(LIVE_AT + "index.html", timeout=60).read().decode("utf-8")
    (live / "embed.html").write_text(page, encoding="utf-8")
    names = set(re.findall(r"([\w-]+\.(?:jpg|css|js|csv|m4a|mp4))\?v=", page)) - {"Mercato_di_Portolago-full.mp4"}
    names.add("collection-catalogue.js")
    for n in sorted(names):
        if not (live / n).exists():
            urllib.request.urlretrieve(LIVE_AT + n, live / n)
    for n in set(re.findall(r'"([\w-]+\.jpg)\?v=', (live / "collection-catalogue.js").read_text(encoding="utf-8"))):
        if not (live / n).exists():
            urllib.request.urlretrieve(LIVE_AT + n, live / n)


if __name__ == "__main__":
    if sys.argv[1] == "--fetch":
        fetch(sys.argv[2])
    else:
        Site(sys.argv[1], sys.argv[2]).all()
        print("built", sum(1 for _ in Path(sys.argv[2]).rglob("*.html")), "pages")
