"""Where each picture on the page comes from. pack.py develops them; pipeline/vision/farm.py renders them.

A picture is either a moment of a shot, listed below, or a view from a building's own camera list.
"""

import json
from datetime import datetime
from fnmatch import fnmatch
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Nothing drawn before this goes on the page. On 26 December 2026 the town was put right: the market as built, the streets and kerbs, the lamps and the
# rail along the sea wall, the balcony of the town hall, the beds, the villas. Move it on whenever something that many pictures show is corrected.
SINCE = "2026-12-26T15:40+00:00"
# Corrections since then that only a few pictures show: names as on the page (a star stands for any ending), and the time of the commit. The town must be built from that commit or a later one.
LATER = {
    "2026-12-26T18:49+00:00": "gonia-mansion gonia-mansion-front gonia-porch gonia-arcade gonia-customs gonia-balcony gonia-shutter "      # the Casa Rossa and the unmarried officers' house
                              "story-lepida story-promenade story-arcade",                                                               # the sky beside a low sun; the hotel portico's ceiling
    "2026-12-26T20:04+00:00": "school-* story-school palazzine-* story-flats workers-* story-door-worker "         # the school's colours, drum and arches; white frames; ribbed stair guards
                              "hotel-lobby hotel-desk church-altar church-rail church-nave church-entrance",                                 # the reception desk; the church's marble
    "2026-12-26T20:56+00:00": "market-* story-ring ring-1938 ring-1943-* ring-1948 "      # the stalls laid out, the court's columns cream, two props gone
                              "cinema-foyer customs-arms customs-avenue customs-front villas-*",                                             # the walnut rail; the maiolica; geraniums, mirrors, lamps off by day
    "2026-12-26T22:37+00:00": "querini-* story-window story-shops balilla-* club-* ginnasio-* airmen-* "                 # the bar and the true depth of the shops; the gymnasium; the court; two schemes finished
                              "school-classroom school-copybook market-hero market-stalls customs-arms "                      # benches and copybooks; the lemons; the panel in the middle of its picture
                              "gonia-* villas-coffee villas-a-living villas-a-dining palazzine-letter palazzine-3-living",   # the trodden forecourt, the balusters; the wood of the furniture
    "2026-12-26T23:14+00:00": "villas-coffee palazzine-letter querini-hero ginnasio-refectory",      # real bread and linen, better spoons and cups, a folded envelope
    "2026-12-27T00:06+00:00": "hospital-hero hospital-hall hospital-stair hospital-window regina-hero regina-hall church-hero church-altar church-nave church-apse "      # the Greek-key floor; the desk; the altar
                              "workers-hero workers-2-kitchen workers-2-range villas-coffee villas-a-dining villas-a-living palazzine-3-living story-kitchen "       # tablecloths that hang
                              "club-racket ginnasio-refectory school-classroom school-copybook balilla-hero",                          # grain along the tops of tables and benches
    "2026-12-27T00:36+00:00": "workers-hero workers-2-kitchen workers-2-range story-kitchen villas-a-dining villas-a-living palazzine-3-living hotel-hero",      # no wood through the cloth; no tiles; no leaf behind the desk
    "2026-12-27T01:16+00:00": "villas-a* villas-b* palazzine-[0-9]* workers-[0-9a]* story-flats story-kitchen story-wireless story-villa story-door-* "          # curtains, gardens, stair rails, beds
                              "barracks-hero barracks-dormitory barracks-beds story-dormitory club-* ginnasio-refectory townhall-piazza hotel-hero regina-hero",      # blankets, the focus on the chart, the racket, the flag
    "2026-12-27T01:30+00:00": "palazzine-letter palazzine-3-living",      # the letter can be read
    "2026-12-27T03:45+00:00": "barracks-hero barracks-beds story-dormitory balilla-hero school-copybook school-classroom townhall-stair townhall-hall townhall-letters "      # beds made up, seams and grain, risers closed
                              "cinema-hero cinema-hall cinema-balcony cinema-stage hotel-salone hotel-hearth hotel-lobby villas-coffee villas-a-dining villas-a-living "      # seats and chairs on their fixings, the breakfast table
                              "church-hero church-altar church-nave church-apse hospital-hero hospital-hall hospital-stair querini-hero "      # the altar after its own sheet, the hall's doors and floor, glass and spoons
                              "story-bay story-front story-dusk story-promenade story-lepida film hotel-dusk school-dusk",      # what stands out of doors in the pictures that the rule below leaves alone
    "2026-12-27T02:37+00:00": "cinema-hero cinema-foyer townhall-stair customs-hall customs-landing palazzine-letter school-classroom school-hero "      # clean steps, grain round the rails; the letter of 6 April; the blackboard
                              "cinema-postcard cinema-portal cinema-front cinema-corner querini-front querini-turret querini-lane hotel-tower hotel-sea market-gate townhall-piazza story-townhall story-shops",      # the cars: grille level with the bonnet, plates of Rhodes
}

# Everything out of doors has to be drawn after this time. First the sky itself was put right, seen through the air of the coast and cleared of grey wisps; then the
# joints of the streets, the terraces on the hills, the cars on their wheels, the feet of the palms and the rig of the boats.
# These are the rooms, which need not, and the pictures under a low sun or at dusk, whose sky was right already.
SKY = "2026-12-27T03:45+00:00"
UNDER_ROOF = set("""
    cinema-hall cinema-balcony cinema-stage cinema-foyer hotel-hearth hotel-bedroom hotel-desk hotel-hero hotel-salone hotel-lobby hotel-restaurant school-classroom
    school-copybook school-hall school-stair townhall-stair townhall-hall townhall-council church-altar church-apse church-rail church-hero church-nave customs-hall
    customs-arms barracks-hero barracks-dormitory barracks-corridor barracks-beds hospital-hero hospital-hall hospital-stair hospital-window hospital-rail regina-hall regina-hero
    gonia-nave villas-coffee villas-a-living villas-a-dining palazzine-letter palazzine-3-living palazzine-3-passage workers-hero workers-1-stair
    workers-2-kitchen workers-2-range querini-hero balilla-hero club-stair ginnasio-refectory ginnasio-gallery story-kitchen story-dormitory story-corridor
    story-loaf story-window
    story-reeds story-lepida story-promenade story-bay story-front story-dusk story-wireless story-flag film market-arches hotel-dusk school-dusk townhall-letters townhall-bicycle
""".split())

# The pictures of the story, in the order in which it tells them: a shot and a time in seconds, or a building and one of its views.
STORY = {
    "cover": ("lago-06", 8.0), "story-bay": ("lago-42", 2.0), "story-reeds": ("lago-02", 7.0), "story-gum": ("lago-03", 6.0),
    "story-lepida": ("lago-05", 5.0), "story-front": ("lago-04", 6.0),
    "story-above": ("lago-07", 0.0), "story-school": ("school", "sea"), "story-arcade": ("lago-08", 5.0), "story-window": ("querini-4-round-corner", 1.0), "story-ring": ("lago-13", 6.0), "story-townhall": ("lago-16", 8.0),
    "story-villa": ("lago-17", 6.0), "story-door-officer": ("villa-01", "a1-threshold"), "story-door-worker": ("workers-13", "2-threshold"), "story-flats": ("palazzina-06", "3-stair"),
    "story-parade": ("barracks", "window"), "story-commander": ("comandante-16", "commander"), "story-kitchen": ("lago-19", 3.0), "story-regina": ("regina", "front"),
    "story-shops": ("lago-10", 6.0), "story-court": ("lago-15", 4.0), "story-dormitory": ("lago-21", 1.0), "story-promenade": ("lago-23", 4.0), "story-dusk": ("lago-24", 0.0),
    "story-wireless": ("lago-27", 4.0), "ring-1938": ("lago-14", 0.0), "ring-1943-september": ("lago-28", 0.0), "ring-1943-november": ("lago-34", 0.0), "ring-1948": ("lago-37", 0.0), "story-flag": ("lago-33", 2.0), "story-loaf": ("lago-35", 4.0),
    "raid": ("raid-04", 7.0), "story-corridor": ("lago-38", 0.0), "wing-without": ("lago-36b", 0.0), "wing-with": ("lago-36", 0.0), "story-climb": ("lago-41", 16.0), "film": ("lago-40", 4.0),
}
# Old photographs on the page that ours can be laid over: the building and its view, the picture in archive/, and the part of each that both show, as
# shares of its width and height. The views stand where the photographers stood.
COMPARE = {
    "market-1936": ("market", "print-1936", "market-1936", (0, 0, 1, 1), (0, 0, 1, 1)),
    "regina": ("regina", "card", "regina-card", (0, 0.1, 1, 0.947), (0.0052, 0, 1, 1)),
}
# Something in these moves by itself and is laid in afterwards, so the picture is taken from the finished clip.
ALIVE = ("lago-02", "lago-05", "lago-33", "lago-35", "raid-04")
# Shot, time in seconds, and the picture on the page that it becomes: views no building's own camera list has.
FILM = {
    "market-tower": ("film-13", 3.5), "market-court": ("film-14", 5.0), "market-arches": ("film-35", 4.0), "market-clock": ("film-21", 4.0),
    "hotel-dusk": ("film-34", 4.0), "school-dusk": ("film-33", 10.0), "palazzine-3-passage": ("film-18", 1.0),
}
# The same from the walks round each building.
WALKS = {
    "market-square": ("market-1-tower", 0.0), "market-shops": ("market-1-tower", 9.0), "market-ring": ("market-3-ring", 5.0),
    "cinema-corner": ("cinema-1-approach", 3.0), "cinema-steps": ("cinema-2-steps", 2.0), "cinema-portico": ("cinema-3-portico", 3.0), "cinema-foyer": ("cinema-4-foyer", 2.0),
    "hotel-square": ("hotel-1-square", 5.0), "hotel-lobby": ("hotel-6-lobby", 2.0), "hotel-salone": ("hotel-4-salone", 2.0), "hotel-restaurant": ("hotel-5-restaurant", 2.0),
    "school-street": ("school-1-street", 3.0), "school-portico": ("school-2-portico", 2.0), "school-fan": ("school-3-fan", 3.0), "school-hall": ("school-6-hall", 2.0), "school-ring": ("school-4-ring", 2.0), "school-row": ("school-5-row", 3.0),
    "townhall-piazza": ("townhall-1-piazza", 3.0), "townhall-portico": ("townhall-2-portico", 3.0), "townhall-front": ("townhall-3-wing", 3.0), "townhall-court": ("townhall-5-court", 3.0),
    "church-front": ("church-1-approach", 3.0), "church-entrance": ("church-4-door", 3.0), "church-nave": ("church-5-nave", 3.0),
    "customs-avenue": ("customs-1-approach", 3.0), "customs-entrance": ("customs-3-entrance", 3.0), "customs-sea": ("customs-2-sea-front", 3.0), "customs-hall": ("customs-5-hall", 3.0),
    "barracks-front": ("barracks-1-quay", 3.0), "barracks-door": ("barracks-2-door", 5.0),
    "hospital-front": ("hospital-1-approach", 3.0), "hospital-entrance": ("hospital-2-doors", 3.0), "hospital-stair": ("hospital-3-stair", 2.0), "hospital-court": ("hospital-4-court", 3.0),
    "regina-corner": ("regina-1-approach", 3.0), "regina-portal": ("regina-2-portal", 5.0), "regina-ribbon": ("regina-3-ribbon", 3.0),
    "gonia-gate": ("store-1-gate", 3.0), "gonia-mansion": ("casarossa-1-front", 4.0), "gonia-porch": ("casarossa-2-porch", 3.0), "gonia-customs": ("gonia-1-customs", 3.0), "gonia-nave": ("store-2-inside", 2.0), "gonia-ice": ("iceworks-1", 3.0), "gonia-tower": ("mattantou-1", 3.0),
    "villas-a-corner": ("villa-03-street", 3.0), "villas-a-living": ("villa-03-living", 2.0), "villas-a1-corner": ("villa-01-corner", 3.0), "villas-b-front": ("villa-02-street", 3.0), "villas-b1-door": ("villa-04-street", 5.0),
    "palazzine-12-front": ("palazzina-05-walk", 3.0), "palazzine-3-bay": ("palazzina-06-bay", 3.0), "palazzine-1-curve": ("palazzina-09-curve", 3.0), "palazzine-13-ribbon": ("palazzina-10-ribbon", 3.0),
    "workers-a-front": ("workers-15-sea", 3.0), "workers-2-front": ("workers-13-walk", 3.0), "workers-1-stair": ("workers-11-walk", 5.0), "workers-a2-porch": ("workers-12-porch", 3.0), "club-corner": ("club-1-landing", 3.0), "club-doors": ("club-2-doors", 3.0),
    "ginnasio-front": ("ginnasio-2-long-side", 3.0), "airmen-front": ("airmen-2-officers", 3.0), "balilla-front": ("balilla-1-arches", 3.0),
    "querini-street": ("querini-1-street", 3.0), "querini-row": ("querini-2-under-the-canopy", 3.0), "querini-sea": ("querini-3-sea-front", 3.0), "querini-round": ("querini-4-round-corner", 3.0),
}
NAMES = {"balilla-facade": "balilla-front"}
GROUP = {"villa": "villas", "palazzina": "palazzine", "workers": "workers", "warehouse": "gonia", "gonia": "gonia", "casarossa": "gonia", "iceworks": "gonia", "mattantou": "gonia", "comandante": "gonia"}


def first(name):
    """The earliest time at which a render of this picture is right, in seconds since 1970."""
    times = [t for t, names in LATER.items() if any(fnmatch(name, n) for n in names.split())] + [SINCE] + ([] if name in UNDER_ROOF else [SKY])
    return max(datetime.fromisoformat(t).timestamp() for t in times)


def drawn(source, renders):
    """The time that counts for a render: when it was drawn or, if that is earlier, the version of the model that its town was built from (farm.py, towns.csv)."""
    t, model, path = source.stat().st_mtime, None, renders / "towns.csv"
    for line in path.read_text().split() if path.exists() else ():
        start, version, *_ = line.split(",")
        if float(start) <= t:
            model = float(version)
    return t if model is None else min(t, model)


def called(stem):
    """The name on the page of the view rendered as <site>-<view>."""
    if any(stem.startswith(k) for k in GROUP):
        head, _, view = stem.split("-", 2)
        stem = f"{GROUP[head]}-{view}"
    return NAMES.get(stem, stem)


def wanted(sites):
    """(picture, shot, seconds) or (picture, site, view) for all that the page lists: the story, then the best of each building, the second of each, and so on."""
    for name, (source, which) in STORY.items():
        if source not in ALIVE:
            yield (name, source, which)
    for name, (site, which, *_) in COMPARE.items():
        if site in sites:
            yield (name, site, which)
    views = {}
    for key, site in sites.items():
        for v in site["views"]:
            views.setdefault(called(f"{key}-{v}"), (key, v))
    places = json.loads((HERE / "places.json").read_text())["places"]
    for i in range(max(len(p["stills"]) for p in places)):
        for p in places:
            if i < len(p["stills"]):
                name = f"{p['key']}-{p['stills'][i]['view']}"
                source = FILM.get(name) or WALKS.get(name) or views.get(name)
                if source:
                    yield (name, *source)
                else:
                    print("NO SOURCE", name, flush=True)
