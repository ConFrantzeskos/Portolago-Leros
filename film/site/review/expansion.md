# The bigger site

31 December 2026. The owner asked how the site should grow: as expansive as possible, with "coming soon" wherever something is in progress or missing. This is the builder's plan and its first three pages. Nothing here is live.

## The idea

**Today the site tells the story. It should also open the workshop.** We hold a dated map of the town, a library that nobody else has, and a record of how each wall was proved. A visitor can see almost none of it.

1. **One site.** The study pages on GitHub and this page tell the same story twice and have already drifted apart. This page becomes the site. The film guide, the maps and the atlas move into it, and the old addresses lead here.
2. **Three ways in:** the story, the map, the library. A building is the same sheet from whichever side you reach it.
3. **Nothing hidden because it is unfinished.** [everything.html](../everything.html) lists every part with what we have and what is missing. An empty room with a label asks for help. An absent one doesn't.
4. **The gaps are the invitation.** Families in Leros and Italy hold pictures that no archive has. The page that says what we are looking for may bring more than another month of searching.

## What works now

| Page | What it does | Where its facts come from |
|---|---|---|
| [town.html](../town.html) | Eleven dates from 1912 to today on one map. Each building opens on its sheet: architect, dates, drawings, sources, how far the model is proved | `canon`, `data/when.csv`, `places.json`, the board |
| [library.html](../library.html) | 2,992 works and 1,780 records, searched by word, decade, language and kind | `research/bibliography`, `research/catalogue` |
| [everything.html](../everything.html) | All 32 parts, open, in progress or coming soon | `data/rooms.csv` |

`python film/site/grow.py` writes all three again from the records. Run it after any change to them.

## What comes next, in order

| | Part | Why here | Waits for |
|---|---|---|---|
| 1 | The thirty older houses on the map | Without them 1912 looks empty, and it wasn't | Codex's blind reading of the registry's sheet |
| 2 | Legends tested | Twenty stories are traced already, and it is the most shareable thing we have | Antigravity's text |
| 3 | The shops of 1938, owner by owner | It puts people into the streets | Text; a legible copy of the owners' plan |
| 4 | Then and now | 32 old photographs have their camera | The locked town |
| 5 | Why Leros? | The chart is made and lies unused in `review/where` | A place on the page |
| 6 | The raid hour by hour | The day is documented from four sides | Times that two records share |
| 7 | Do you have this photograph? | See 4 above | An address, from the owner |
| 8 | Rooms, walks, films | The heart of it, and the slowest | The ground locked, then each building passed |

## For Codex and Antigravity

- **Antigravity** writes every sentence that is more than a label: the openings of the three pages, the words in `data/rooms.csv`, the legends and the shops. The labels standing there now are the builder's and may go.
- **Codex** judges the three pages by eye, on a phone and a wide screen, and reads `data/when.csv` against dossier 02 without looking at the source column first.
- Codex looked at all three on 31 December (386) and found a covered corner of the map, dates that said more than they knew, and a filter that lost its place. All mended the same day.

## What is live

The owner said yes on 1 January 2027, 04:25 UTC. Since 04:36 UTC the one site stands at https://confrantzeskos.github.io/Portolago-Leros/, which is `docs/` on `main`, written by `site/build.py` and then `site/golive.py`. The old guide's addresses lead to the new pages; its pictures and tables stay where they were. El.html and it.html lead to the front page until the Italian and Greek pages are written.

thefrant.com/ai-lab/portolago is to show the same site in its frame. Codex makes that change from the Mac. The folder `mercato-di-portolago` on that server must stay as it is: the photographs of today and both films are shown from it.

## Open

- The shore before today is the shore of 1938 on every date. The coast of 1912 is known only from old charts.
- The town hall's lost wing and the barracks' lost storey don't show on the map yet.
- Some rows in the library are single lines found by a full-text search. The desk that reads them is at work, and false hits go as they are found: five went today.
