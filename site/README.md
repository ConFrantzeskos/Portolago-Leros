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
| Pictures from the storyboards, and where each hangs | `site/words.json` (`stills`, `hang`, `more`) | Builder |
| Labels, picture choices, alt texts | `site/words.json` | builder |
| Design and behaviour | `site/style.css`, `site/site.js` | builder |

**One sign.** A reconstruction has one round corner, as the town does. A photograph has four square ones. An old print lies whole on a mount. Anything imagined says so.

**What stays off.** The photographs of today belong to the live page and are bundled only when it is built, never kept here. Pictures that we may read but not show are listed with their rights in `research/catalogue/`. `MATERIAL.md` says what we hold and where each kind of thing went.

Nothing here goes live until the owner has seen the preview and said yes.
