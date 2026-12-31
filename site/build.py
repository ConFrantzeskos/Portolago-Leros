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
MENU = [("buildings.html", "Buildings"), ("map.html", "Map"), ("story.html", "Story"), ("films.html", "Films"), ("leros.html", "Leros"), ("archive.html", "Archive")]
CHAPTERS = ["lake", "lire", "curve", "paper", "rank", "day", "war", "lakki", "august"]
INDOORS = set("""villas-north-hall villas-north-living villas-north-kitchen villas-north-bedroom villas-north-bath villas-coffee balilla-horse barracks-ward church-tabernacle querini-coffee school-copybook
    cinema-hall cinema-balcony cinema-stage cinema-foyer hotel-hearth hotel-bedroom hotel-desk hotel-salone hotel-lobby hotel-restaurant school-hall
    school-stair school-chairs school-oratory school-ring school-door school-court townhall-stair townhall-hall townhall-council townhall-pharmacy church-altar church-apse
    church-rail church-nave customs-hall customs-landing barracks-dormitory barracks-corridor barracks-beds hospital-hall hospital-stair hospital-floor hospital-rail
    regina-hall regina-passage gonia-nave villas-a-living villas-a-dining palazzine-3-living palazzine-3-passage workers-2-kitchen market-ring market-stalls market-court
    market-stair club-stair ginnasio-gallery""".split())

# Where an address of the old guide lives now.
PLACE = {"16": "market", "17": "hotel", "18": "school", "19": "church", "20": "hospital", "21": "barracks", "22": "townhall", "22W": "townhall", "23": "customs", "24": "regina",
         "25": "gonia", "03": "villas", "06": "palazzine", "11": "workers", "X4": "club", "D3": "balilla"}
OLD_PAGES = {"": "index.html", "#town1938": "films.html", "architecture.html": "market.html", "architecture.html#ground-plan": "buildings/market.html#plans", "battle-of-leros.html": "battle.html",
             "buildings.html": "buildings.html", "buildings.html#officers": "buildings/villas.html", "drawings.html": "archive.html#drawings", "drawings.html#survey": "map.html",
             "buildings.html#plate-17": "buildings/cinema.html", "drawings.html#listening": "leros.html", "film.html": "films.html", "maps.html": "map.html", "maps.html#bay": "map.html",
             "sources.html": "books.html", "sources.html#war": "books.html", "island.html": "model.html"}


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


GUIDE_HTML = (GUIDE / "index.html").read_text(encoding="utf-8")
PLACES = {p["key"]: p for p in json.loads((GUIDE / "places.json").read_text(encoding="utf-8"))["places"]}
CAPTIONS = {r["file"]: r for r in rows(GUIDE / "archive" / "list.csv")}
HELD = {}
for r in rows(GUIDE / "data" / "pictures.csv"):
    HELD.setdefault(r["site"], []).append(r["file"])


def inside(url):
    """An address of the old guide becomes a page of this site. Anything else is left alone."""
    if not url.startswith(OLD):
        return url
    rest = url[len(OLD):]
    m = re.match(r"(?:island\.html\?place=|buildings\.html#plate-|drawings\.html#site-)(\w+)", rest)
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
        for d in ("", "buildings", "story", "pictures", "archive", "island", "fonts", "live", "board", "data", "drawn"):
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
        if name in W["stills"]:
            f = Path(W["stills"][name][0])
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
<dialog id="view"><button type="button" aria-label="Close">×</button><img alt=""><p></p></dialog>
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
        for was, now in {'href="#film" data-screen': 'href="market.html#play"', 'href="#film"': 'href="market.html"', 'href="#story"': 'href="market.html#story"', 'href="#harbour-map"': 'href="market.html#harbour-map"',
                         'href="#appendix" data-archive="gallery" data-collection="Around Lakki"': 'href="archive.html#photographs"', 'href="#appendix" data-archive="measure"': 'href="market.html#appendix"',
                         'href="#appendix" data-archive="catalogue"': 'href="books.html"'}.items():
            if was not in main:
                raise SystemExit(f"the live page has changed: {was}")
            main = main.replace(was, now)
        # Each of the six photographs turns into the same building in 1938.
        for file, key, view in W["turn"]:
            i = main.index(f'<a data-plate href="{file}')
            j = main.index("</a>", i)
            addr = self.render(view)
            main = main[:j] + self.img(addr, f"{PLACES[key]['it']}, about 1938, from the model", extra=' class="then"', wide="33vw") + main[j:]
            main = main.replace(f'<a data-plate href="{file}', f'<a data-plate class="turns" href="{file}', 1)
        heading = main.index("</div>", main.index('id="pc-buildings"'))
        main = main[:heading] + f'<div class="switch" role="group" aria-label="{W["switch"]["label"]}" data-new><button type="button" aria-pressed="true" data-when="now">{W["switch"]["now"]}</button><button type="button" aria-pressed="false" data-when="then">{W["switch"]["then"]}</button><a href="buildings.html">{W["switch"]["all"]}</a></div>' + main[heading:]
        main = main.replace('<section class="pc-future"', self.front_story() + self.front_films() + '<section class="pc-future"', 1)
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

    def building(self, key):
        p, up = PLACES[key], "../"
        views = self.views(key)
        group = next(g for g in GROUPS if key in g[2])
        outside, rooms = [v for v in views if v[0] not in INDOORS], [v for v in views if v[0] in INDOORS]
        lead = next((v for v in outside if v[0] == W["lead"].get(key)), outside[0])
        outside.remove(lead)
        more = {s: (m, self.stills(n)) for s, m, n in W["more"].get(key, [])}
        outside += more.get("outside", ("", []))[1]
        rooms += more.get("rooms", ("", []))[1]
        held = [f for f in HELD.get(key, [])]
        today = W["today"].get(key)
        faces = []
        if today:
            year = next((i.get("year") for i in self.gallery() if i["src"].startswith(today[0])), None)
            faces.append(("today", f'{W["switch"]["now"]}, {year}' if year else W["switch"]["now"], self.photo(today[0]), today[1], E(today[1]) + "."))
        first = W["first"].get(key) or next((f for f in held), None)
        if first:
            r = CAPTIONS[first]
            faces.append(("old", W["switch"]["old"], self.old(first), r["caption"], E(r["caption"]) + f' <span class="credit">{E(r["source"])}</span>'))
        word = W["mark"]["paper"] if p["part"] == "lost" and key in ("ginnasio", "airmen") else W["mark"]["model"]
        faces.append(("model", W["switch"]["then"] if key not in ("ginnasio", "airmen") else W["switch"]["paper"], self.render(lead[0]), lead[2], f'<a class="mark" href="../making.html">{word}</a> {E(lead[1])}'))
        if not today:
            faces.sort(key=lambda f: f[0] != "model")
        tabs = "".join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" data-face="{i}">{f[1]}</button>' for i, f in enumerate(faces))
        shows = "".join(f'<figure class="{f[0]}"{"" if i == 0 else " hidden"}><button type="button" class="big" data-big="{up}{f[2]}" aria-label="Enlarge: {E(f[3], True)}">{self.img(f[2], f[3], up, eager=i == 0)}</button><figcaption>{f[4]}</figcaption></figure>' for i, f in enumerate(faces))
        facts = [("Architect", p.get("architect")), ("Dates", p.get("dates")), ("Where", p.get("where")), ("What happened", p.get("status")), ("Today", p.get("today"))]
        dl = "".join(f"<div><dt>{a}</dt><dd>{E(b)}</dd></div>" for a, b in facts if b)
        parts, jump = [], []

        def add(id_, name, body, cls=""):
            jump.append((id_, re.sub("<[^>]+>", "", name)))
            parts.append(f'<section id="{id_}" class="block {cls}"><h2>{name}</h2>{body}</section>')

        tale = p.get("tale")
        text = "".join(f"<p>{E(t)}</p>" for t in p["text"])
        aside = f'<aside class="told"><h3>{E(tale["title"])}</h3><p>{E(tale["text"])}</p></aside>' if tale else ""
        essay = f'<p class="on"><a href="../market.html">{W["essay"]}</a></p>' if key == "market" else ""
        parts.append(f'<section class="words"><div class="prose">{text}{essay}</div>{aside}</section>')
        spot = {"market": ("market-1936", "market-1936.jpg"), "regina": ("regina", "regina-card.jpg")}.get(key)
        if spot:
            base = REVIEW / "ideas" / "page" / "compare"
            a, b = self.put(base / f"{spot[0]}-drawing-800.jpg", "pictures"), self.put(base / f"{spot[0]}-model-800.jpg", "pictures")
            r = CAPTIONS[spot[1]]
            add("spot", W["block"]["spot"], f'<figure class="slide"><div class="pair-frame" style="aspect-ratio:{self.sizes[a][0]}/{self.sizes[a][1]}">{self.img(a, r["caption"], up)}{self.img(b, "The same view in the model", up)}<b>{W["switch"]["old"]}</b><b>{W["switch"]["then"]}</b><i></i><input type="range" min="0" max="100" value="50" aria-label="{W["block"]["slide"]}"></div><figcaption>{E(r["caption"])} <span class="credit">{E(r["source"])}</span></figcaption></figure>')
        rest = [f for f in held if f != first]
        ink = [f for f in rest if f in W["ink"]]
        prints = [f for f in rest if f not in ink]
        if prints:
            add("photographs", W["block"]["photographs"], '<div class="hang">' + "".join(self.archive(f, up) for f in prints) + "</div>")
        if outside:
            add("outside", W["block"]["outside"] if key not in ("ginnasio", "airmen") else W["block"]["paper"], self.wall(outside, up, word))
        if rooms:
            add("rooms", W["block"]["rooms"], self.wall(rooms, up, word))
        for s, kind in (("shelter", "model"), ("august", "dream")):
            if s in more:
                name = W["block"][s] if s == "shelter" else f'<a href="../story/august.html">{W["block"][s]}</a>'
                add(s, name, self.wall(more[s][1], up, W["mark"][more[s][0]], kind))
        ours = W["ours"].get(key)
        if ink or ours or (first in W["ink"] and not ink and ours):
            body = '<div class="hang">' + "".join(self.archive(f, up) for f in ink)
            if ours:
                addr = self.put(REVIEW / "drawings" / f"{ours[0]}.png", "drawn")
                body += self.figure("old", addr, ours[1], f'<span class="mark">{W["mark"]["drawn"]}</span> {E(ours[1])}.', up)
            add("plans", W["block"]["plans"], body + "</div>")
        if p.get("rests"):
            add("know", W["block"]["know"], f'<p class="lead">{E(p["rests"])}</p>')
        if p.get("walk"):
            add("film", W["block"]["film"], f'<p class="lead">{E(p["walk"])}</p><p class="soon">{W["soon"]}</p>')
        src = "".join(f'<li><a href="{E(s["url"], True)}" target="_blank" rel="noopener">{E(s["text"])}</a></li>' if s.get("url") and not s["url"].startswith(OLD) else
                      f'<li>{E(s["text"])}</li>' if not s.get("url") else f'<li><a href="../{E(inside(s["url"]), True)}">{E(s["text"])}</a></li>' for s in p["sources"])
        add("sources", W["block"]["sources"], f'<details><summary>{len(p["sources"])} {W["block"]["open"] if len(p["sources"]) > 1 else "source"}</summary><ol>{src}</ol></details>')
        nxt = PLACES[ORDER[(ORDER.index(key) + 1) % len(ORDER)]]
        nv = next(v for v in self.views(nxt["key"]) if v[0] == (W["lead"].get(nxt["key"]) or v[0]))
        nextup = f'<a class="next" href="{nxt["key"]}.html">{self.img(self.render(nv[0]), nv[2], up)}<span>{W["next"]}<b lang="it">{E(nxt["it"])}</b></span></a>'
        jumps = "".join(f'<a href="#{i}">{n}</a>' for i, n in jump)
        body = self.head(f"{p['it']} · Portolago", p["text"][0], up, "buildings.html")
        body += f"""<main id="content" class="sheet">
<div class="title"><p class="over"><a href="../buildings.html#{group[0]}">{group[1]}</a></p><h1 lang="it">{E(p['it'])}</h1><p class="also">{E(p['en'])}</p></div>
<div class="faces">{shows}<div class="switch" role="group" aria-label="{W["switch"]["label"]}">{tabs}</div></div>
<dl class="strip">{dl}<div class="to"><a href="../map.html#21-April-1938-{key}">{W["onmap"]}</a></div></dl>
<nav class="jump" aria-label="On this page">{jumps}</nav>
{''.join(parts)}
{nextup}
</main>"""
        self.save(f"buildings/{key}.html", body + self.foot(up))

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

    def buildings(self):
        out = []
        for gid, name, keys in GROUPS:
            cards = ""
            for k in keys:
                p = PLACES[k]
                v = next(v for v in self.views(k) if v[0] == (W["lead"].get(k) or v[0]))
                old = W["first"].get(k) or next(iter(HELD.get(k, [])), None)
                pics = self.img(self.render(v[0]), v[2], extra=' class="then"')
                if old:
                    pics += self.img(self.old(old), CAPTIONS[old]["caption"], extra=' class="was"')
                cards += f'<li><a href="buildings/{k}.html"><span class="pic">{pics}</span><b lang="it">{E(p["it"])}</b><span>{E(p["en"])}</span><small>{E(p["dates"])}</small></a></li>'
            out.append(f'<section class="block" id="{gid}"><h2>{name}</h2><ul class="cards">{cards}</ul></section>')
        sw = f'<div class="switch" role="group" aria-label="{W["switch"]["label"]}" data-cards><button type="button" aria-pressed="true" data-when="then">{W["switch"]["then"]}</button><button type="button" aria-pressed="false" data-when="was">{W["switch"]["old"]}</button></div>'
        body = self.head("The buildings · Portolago", W["about"]["buildings"], here="buildings.html")
        body += f'<main id="content" class="sheet"><div class="title"><h1>{W["title"]["buildings"]}</h1><p class="also">{self.section_lead("buildings")}</p>{sw}</div>{"".join(out)}</main>'
        self.save("buildings.html", body + self.foot())

    def section_lead(self, id_):
        part = self.section(id_)
        m = re.search(r"</h2>\s*<p>(.*?)</p>", part, re.S)
        return turn_links(m[1]) if m else ""

    def section(self, id_):
        a = re.search(rf'<section [^>]*id="{id_}"', GUIDE_HTML).start()
        b = re.search(r"\n<section |\n</article>|\n</main>", GUIDE_HTML[a + 5:])
        return GUIDE_HTML[a:a + 5 + b.start()]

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
        part = re.sub(r'href="#(map|buildings|lost|films|island|history|made)"', lambda m: f'href="{up}{dict(map="map", buildings="buildings", lost="buildings", films="films", island="leros", history="story", made="making")[m[1]]}.html"', part)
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
            part = self.hang(c, part)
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

    # Map, island, archive, books, making

    def map(self):
        shutil.copy(GUIDE / "data" / "town-data.js", self.out / "data" / "town-data.js")
        js = (GUIDE / "town.js").read_text(encoding="utf-8")
        (self.out / "town.js").write_text(js, encoding="utf-8")
        h = (GUIDE / "town.html").read_text(encoding="utf-8")
        inner = h[h.index("<main>") + 6:h.index("</main>")]
        shutil.copy(GUIDE / "grow.css", self.out / "grow.css")
        for f in {x for p in json.loads(re.search(r"\{.*\}", (GUIDE / "data" / "town-data.js").read_text(encoding="utf-8"), re.S)[0])["places"] for x in [y[0] for y in p["pictures"]]}:
            self.old(f)
        body = self.head("The town by year · Portolago", W["about"]["map"], here="map.html", css=("grow.css",), cls="mapped")
        self.save("map.html", body + f'<main id="content">{inner}</main>' + self.foot(js=("data/town-data.js", "town.js")))

    def leros(self):
        part = self.dress(self.section("island"), "")
        part = re.sub(r"^<section [^>]*>|</section>\s*$", "", self.main_title(part))
        part = re.sub(r"</h1>(.*?</p>)", lambda m: f'</h1>{m[1]}<p class="mark first-mark"><a href="making.html">{W["mark"]["model"]}</a></p>', part, count=1, flags=re.S)
        body = self.head("The rest of Italian Leros · Portolago", W["about"]["leros"], here="leros.html")
        body += f'<main id="content" class="sheet isle">{part}<div class="turns"><a class="turn" href="model.html"><span>{W["next"]}</span>{W["title"]["model"]}</a></div></main>'
        self.save("leros.html", body + self.foot())

    def model(self):
        docs = ROOT / "docs"
        h = (docs / "island.html").read_text(encoding="utf-8")
        inner = h[h.index('<section id="model"'):h.index("</main>")]
        inner = re.sub(r'href="((?:maps|island|film|drawings|buildings|architecture|sources|battle-of-leros)\.html[^"]*)"', lambda m: f'href="{self.old_or(m[1])}"', inner)
        back = h[h.index('<script type="application/json" id="island-backup">'):]
        back = back[:back.index("</script>") + 9]
        for f in set(re.findall(r'(?:src|href)="([\w-]+\.jpg)"', inner)) | {"island.js", "island.css", "leros-3d.js", "leros-3d.json", "leros-ground.glb", "leros-sites.glb", "island.geojson", "atlas-map.js", "CDLA-Permissive-2.0.txt"}:
            shutil.copy(docs / f, self.out / f)
        for f in re.findall(r'"([\w-]+\.jpg)"', (docs / "island.js").read_text(encoding="utf-8") + back):
            if (docs / f).exists():
                shutil.copy(docs / f, self.out / f)
        body = self.head("Leros in 3D · Portolago", W["about"]["model"], here="leros.html", css=("island.css",), cls="modelled")
        body += f'<main id="content" class="sheet"><div class="title"><h1>{W["title"]["model"]}</h1></div>{inner}</main>{back}'
        self.save("model.html", body + self.foot(js=("island.js",)))

    def old_or(self, rest):
        try:
            return inside(OLD + html.unescape(rest))
        except SystemExit:
            return "archive.html"

    def gallery(self):
        """The photographs and plates of the live page's own gallery."""
        t = (self.live / "collection-catalogue.js").read_text(encoding="utf-8")
        items = json.loads(t[t.index("{"):t.rindex("}") + 1])["items"]
        return [i for i in items if i.get("src")]

    def archive_page(self):
        seen, prints, ink = set(), [], []
        for name in CAPTIONS:
            if name in seen or not (GUIDE / "archive" / name).exists():
                continue
            seen.add(name)
            (ink if name in W["ink"] else prints).append(self.archive(name))
        mine = ""
        for i in self.gallery():
            f = re.sub(r"\?.*", "", i["src"])
            if (self.live / f).exists() and i.get("group") != "Historical plates":
                mine += self.figure("today", self.photo(f), i["title"], E(i["title"]) + (f'<span class="note">{E(i["note"])}</span>' if i.get("note") else ""))
        ours = "".join(self.figure("old", self.put(REVIEW / "drawings" / f"{f}.png", "drawn"), t, f'<span class="mark">{W["mark"]["drawn"]}</span> {E(t)}.') for f, t in W["sheets"])
        files = ""
        for f in sorted((ROOT / "research" / "dossiers").glob("[0-9][0-9]-*.md")):
            title = f.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").split("·", 1)[-1].strip()
            files += f'<li><a href="https://github.com/ConFrantzeskos/Portolago-Leros/blob/main/research/dossiers/{f.name}" target="_blank" rel="noopener">{E(title)}</a></li>'
        body = self.head("The archive · Portolago", W["about"]["archive"], here="archive.html")
        body += f"""<main id="content" class="sheet"><div class="title"><h1>{W["title"]["archive"]}</h1><nav class="jump" aria-label="On this page"><a href="#prints">{W["block"]["prints"]}</a><a href="#drawings">{W["block"]["drawings"]}</a><a href="#photographs">{W["block"]["lakki"]}</a><a href="#files">{W["block"]["files"]}</a><a href="books.html">{W["title"]["booksplain"]}</a><a href="making.html">{W["title"]["makingplain"]}</a></nav></div>
<section class="block" id="prints"><h2>{W["block"]["prints"]}</h2><div class="masonry">{"".join(prints)}</div></section>
<section class="block" id="drawings"><h2>{W["block"]["drawings"]}</h2><div class="masonry">{"".join(ink)}{ours}</div></section>
<section class="block" id="photographs"><h2>{W["block"]["lakki"]}</h2><div class="masonry">{mine}</div></section>
<section class="block" id="files"><h2>{W["block"]["files"]}</h2><ol class="files">{files}</ol></section></main>"""
        self.save("archive.html", body + self.foot())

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
        self.buildings()
        for k in ORDER:
            self.building(k)
        self.story()
        self.battle()
        self.films()
        self.map()
        self.leros()
        self.model()
        self.archive_page()
        self.books()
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
