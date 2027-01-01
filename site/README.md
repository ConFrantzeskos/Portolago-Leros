# The one site

Every page of the Portolago site comes from here. Nobody edits a page: mend the text, the place or the picture where it lives and build again.

```bash
python3 site/build.py --fetch <live>     # once: the files of the live front page and the market essay
python3 site/build.py <live> <out>       # the site
python3 site/test_site.py <live> <out>   # links, pictures, menu, front page's words, facts
```

| What | Where it lives | Whose |
| --- | --- | --- |
| Front page and market essay, word for word | the live collection page, fetched | the owner |
| Story, the rest of Leros, how it's made | `film/site/index.html` | Codex on the Mac |
| Nineteen buildings: names, dates, text, sources | `film/site/places.json` | Codex on the Mac |
| Captions and credits of old pictures | `film/site/archive/list.csv` | Codex on the Mac |
| What stood in which year | `film/site/data/when.csv` | Codex on the Mac |
| Books and papers | `film/site/data/library-data.js` | Codex in the cloud |
| Research files, one page each | `research/dossiers/`. A reader's edition in `site/files/` under the same name takes the working file's place | Codex |
| Pictures from the storyboards, and where each hangs | `site/words.json` (`stills`, `hang`, `more`) | Builder |
| Labels, picture choices, alt texts | `site/words.json` | builder |
| Design and behaviour | `site/style.css`, `site/site.js` | builder |

## The plan of the site

Settled on 31 December from three cold readings: an architect's, a historian's and a traveller's. The owner has opened the whole structure. The front page's copy and the nine story chapters stay as they are.

**Menu:** Story · Buildings · Map · Visit · Films · Archive

| Page | What it is | What it takes in |
| --- | --- | --- |
| Front page | The owner's copy. Every door leads where it says | the island model opens from here |
| Story | The dates since 1912 as the thread, nine chapters, then the longer reads: the Battle of Leros and the market essay | |
| Buildings | One index for all 32: nineteen in Lakki, thirteen elsewhere on Leros. Choose by place, architect or what is left of it | the old page "Leros" |
| A building | One template for all 32: three pictures of one front (today, archive, 1938), facts, the text, the drawings, outside, inside, how we know, sources, its chapters, the architect, next door. Two buttons: on the map, in 3D | |
| The town plan | The 1933 plan, the 1934 plan and what was built | |
| The architects | Petracco, Bernabiti, Di Fausto: a short life each and their work on Leros in order | |
| Map | One map. Lakki or the whole island, flat or in 3D, 1912 to today. A place opens a small card that leads to its page | the town by year, the 3D island, the map of thirteen places |
| On foot in the model | `map.html#walk-market`, from the map, a card or a building's page. W A S D or arrows, mouse, Shift to hurry, F to fly; a stick under the thumb on a phone. Walls stop you. Code: `pipeline/web/walker.js` | |
| Inside a building | `walk.html#market`, from the building's page and the map, wherever a baked inside stands in `site/walks/`. How one is made: `pipeline/web/README.md` | new |
| 2038 | The town a hundred years after it opened: one seat in the market four times, then a use for each place, what it rests on and what it costs. Data in `2038.json`, brief in `2038.md` | |
| Visit | A walk through Lakki in nine stops, what stands and what you can enter, the rest of the island, getting there | new |
| Films | The market film. The others say "coming soon" | |
| Archive | Photographs, drawings, books, research files. Choose by building and kind. A sheet opens at full size and can be moved about | how it's made |

**Three rules.** One record per building feeds its card, its page, the map and the walk. A thing is told in full once and linked from everywhere else. A page that mentions a drawing shows it.

**One sign.** A reconstruction has one round corner, as the town does. A photograph has four square ones. An old print lies whole on a mount. Anything imagined says so.

**What stays off.** The photographs of today belong to the live page and are bundled only when it is built, never kept here. Pictures that we may read but not show are listed with their rights in `research/catalogue/`. `MATERIAL.md` says what we hold and where each kind of thing went.

Live since 1 January 2027, on the owner's yes: https://confrantzeskos.github.io/Portolago-Leros/ . Only the builder puts a change there, after `test_site.py` and a look at every page it touches. A page of a new kind goes to the owner first.
