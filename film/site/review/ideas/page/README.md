# Portolago

[Compare three editions](choices.html) from this checkout. Choose I, II or III, then the opening, the first chapter or the market. The arrow opens that view in a full window. The comparison is local and anonymous.

| Opening | Desktop | Tablet | Phone |
| --- | --- | --- | --- |
| [I](index.html?v=1) | [1440](proofs/v1-1440.jpg) | [820](proofs/v1-820.jpg) | [390](proofs/v1-390.jpg) |
| [II](index.html?v=2) | [1440](proofs/cover-1440.jpg) | [820](proofs/cover-820.jpg) | [390](proofs/cover-390.jpg) |
| [III](index.html?v=3) | [1440](proofs/v3-1440.jpg) | [820](proofs/v3-820.jpg) | [390](proofs/v3-390.jpg) |

## Files for the builder

The [full reader](index.html) opens from disk. [build.py](build.py) reads the current site and writes both the disk copy and the two replacement files in this directory. Run it from the same checkout as the release. The replacements include the builder’s existing code. Copy both together.

| Proposal | Replaces |
| --- | --- |
| [drop-in/style.css](drop-in/style.css) | `film/site/style.css` |
| [drop-in/site.js](drop-in/site.js) | `film/site/site.js` |

The [opening chart](index.html#where) follows the cover, before the introduction. The cover’s **Read the story** link starts here. The Contents links to [the first chapter](index.html#lake) and [the town plan](index.html#map) still go straight there.

Include the chart and its local dependencies with the two replacements. The preview loads `../../where/index.html?embed=1`. From the production reader in `film/site/` the script loads `review/where/index.html?embed=1`. Keep the chart at `film/site/review/where/index.html` and preserve its assets’ relative paths. The frame takes the full page width, 660 px high on a wide screen and 730 px high at widths up to 680 px.

Keep the original HTML, data, fonts, captions, archive, island, models and media manifest. The production paths stay unchanged. The comparison controls, alternative designs and sample language openings stay in review. Regenerate after changes to the builder’s scripts or stylesheet. Refresh their published cache keys when releasing.

## The reader

| Page | Desktop | Tablet | Phone |
| --- | --- | --- | --- |
| [Before the town](index.html#lake) | [1440](proofs/lake-1440.jpg) | [820](proofs/lake-820.jpg) | [390](proofs/lake-390.jpg) |
| [Municipal market](index.html#market) | [1440](proofs/market-1440.jpg) | [820](proofs/market-820.jpg) | [390](proofs/market-390.jpg) |
| [Naval hospital](index.html#hospital) | [1440](proofs/hospital-1440.jpg) | [820](proofs/hospital-820.jpg) | [390](proofs/hospital-390.jpg) |
| [Cinema and theatre](index.html#cinema) | [1440](proofs/cinema-1440.jpg) | [820](proofs/cinema-820.jpg) | [390](proofs/cinema-390.jpg) |
| [Films](index.html#films) | [1440](proofs/films-1440.jpg) | [820](proofs/films-820.jpg) | [390](proofs/films-390.jpg) |
| [The rest of Leros](index.html#island) | [1440](proofs/island-1440.jpg) | [820](proofs/island-820.jpg) | [390](proofs/island-390.jpg) |
| [History](index.html#history) | [1440](proofs/history-1440.jpg) | [820](proofs/history-820.jpg) | [390](proofs/history-390.jpg) |

The eight chapters use the current English text. Portraits, plans and photographs keep their captions, sources and enlargement controls. The market opens on the 1936 photograph, the cinema on the entrance drawing. The hospital has no original in its entry, so its plan locates it. A finished film or still takes priority as soon as the builder supplies one. The films section links to the raid and all nineteen walks. The island section holds thirteen sites.

Read the first original [Italian](editions/index.html#it-opening) and [Greek](editions/index.html#el-opening) texts from Antigravity. Switch language at [the market](editions/index.html#el-market), [the hospital](editions/index.html#it-hospital) or [1943](editions/index.html#el-1943) to keep your place. [Text and type notes](languages.md) distinguish the earlier cover tests. The full site still needs the remaining chapters, buildings and interface copy. The two files for the builder use the production language links and labels. The trial texts stay in this folder.

## Checks

An isolated test of the preview and replacement script used a stand-in control at the chart address in headless Chrome with graphics acceleration and images disabled. At 1440, 820, 681, 680, 390 and 320 px the frame filled the page width without overflow. Enter opened the chart from the cover. Tab reached the control and then the first chapter link. Direct links to the chart, town plan, market and first chapter also worked. The three-view chart itself ran offline in the reader at 1440, 820, 390 and 320 px. Its controls, captions and chart were checked at 18 widths between 320 and 1920 px. The [town comparison](../../where/README.md) waits for layer 4.

Headless Chromium ran without graphics acceleration at 1440 × 900, 820 × 1100 and 390 × 844 with reduced motion. Keyboard checks included the contents, Escape, first chapter, photo enlargement, return to buildings and the comparison controls. All eight chapters and the three entries fit without horizontal scrolling. A fixture used the existing English text and three language links to check that the replacement script retained the market when changing language. That check covers routing only.

With the scripts and stylesheet delayed by 300 ms and images and fonts delayed by 2.25 seconds, the first chapter was reachable by keyboard before its picture arrived. The reserved image height stayed constant at each width. No finished films were available to test playback.
