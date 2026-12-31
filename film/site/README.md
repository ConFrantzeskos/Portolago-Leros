# The Portolago page

Double-click `index.html` to see it. It needs no build step and loads nothing from other sites.

## Put it on WordPress

1. Run `python film/site/pack.py renders out`. It copies the page, the captions, the typeface and the archive pictures into `out`, and makes `out/media` from the renders.
2. Copy `out` to `wp-content/uploads/portolago/` with SFTP or the host's file manager. The Media Library does not accept HTML or JavaScript.
3. Open `https://thefrant.com/wp-content/uploads/portolago/index.html` and look through it. Add `?check` to the address to have every file asked for once. The panel lists those that do not answer and those still to be made, and closes with its button.
   “Copy link to this building” gives out the address in `data-address` on `#entry` in `index.html`. Change it there if the page moves.
4. Edit the page `thefrant.com/ai-lab/portolago/`. In its HTML block, find the iframe with the id `portolago-collection` and change `src` to `https://thefrant.com/wp-content/uploads/portolago/index.html?v=1`. Make the iframe as high as the window less the site's own header, for example `height: calc(100svh - 96px)` if the header is 96 pixels high, because the page scrolls inside it. Give it a `title`. Leave everything else in that block as it is. To go back, restore the old address.
5. Clear the site's cache.

After any later change, raise the `v` number in the iframe, and in the `style.css` and `site.js` links near the top of `index.html` if those files changed.

## Media files

`pack.py` lists every picture and film it finds in `media/files.js`, and the page shows what is in that list. Run it again after adding a file: `python film/site/pack.py out` is enough when only the list has to be brought up to date. It names any picture it could not make and ends with an error, and the rest are still made. A picture that cannot be read is named and left out, and the rest goes on. What each picture was made from is kept in `out.pack.json`, beside `out` and not to be uploaded: a picture is made again only when its render or its settings have changed, or one of its sizes no longer opens.

A film or picture appears when it is in the list. Until then the page shows a map or "coming soon". All names are lower case.

| File | Size |
| --- | --- |
| `media/film/portolago-film.mp4` | 1920 × 1080, 6:51, H.264 and AAC, saved for streaming (`-movflags +faststart`) |
| `media/film/portolago-film.jpg` | 1920 × 1080, shown until the film starts |
| `media/stills/cover.jpg` | The opening screen, with the title at lower left |
| `media/stills/story-<name>.jpg`, `ring-<year>.jpg`, `wing-<with or without>.jpg`, `film.jpg` | The pictures of the story, listed in `pictures.py` |
| `media/walks/<key>.mp4` | 1920 × 1080, as above |
| `media/walks/<key>.jpg` | 1920 × 1080 |
| `media/stills/<key>-<view>.jpg` | 2880 × 1620 |

Every picture in `media/stills` also needs a copy 1600 wide and one 800 wide, with `-1600` and `-800` at the end of the name. `pack.py` makes all three from the renders. A story picture that is missing is left out, together with its caption, and the page closes up round it.

| File | Size |
| --- | --- |
| `media/compare/<key>-drawing.jpg` | Any shape, about 2400 wide |
| `media/compare/<key>-model.jpg` | Same size and framing as the drawing |

Keys: `market cinema hotel school townhall church customs barracks hospital regina gonia villas palazzine workers querini balilla club ginnasio airmen`

The views of each building are listed under `stills` in `places.json`, best first. The first one found is used on the building's card. They follow the view names in `pipeline/vision`. For groups the page uses the group key and not the site number, so `villa-03-a-corner` becomes `villas-a-corner`, and `warehouse-25-store` becomes `gonia-store`. The views of `market`, `ginnasio`, `balilla` and `airmen` are proposals, because no cameras had been set when this was written. Change them freely, and rewrite the picture's `alt` text to match.

The drawing and reconstruction slider stays hidden until both of its files exist. The drawings already in `archive/` can be used for it.

## The archive pictures

`island/` holds the colour pictures for the section on the rest of the island. The scenes are in `pipeline/vision/isole`, one file to a place, and `make.py` there takes the pictures. Three of them are taken from the spot where an old photograph was taken. `match.py` lays that photograph over ours and writes both, cut alike, as `<place>.jpg` and `<place>-then.jpg`. Each picture has a smaller copy 900 wide. The section's map comes from `pipeline/web/leros_map.py`.

`models/` holds the plain white models that stood in that section before, made by `pipeline/web/maquettes.py`. The page no longer uses them.

`archive/` holds the old photographs, drawings and plans of the story, each with a smaller copy 900 wide if the original is wider than that. `archive/list.csv` gives the caption, the source and the link of every one. The page prints the drawings on its own paper colour by multiplying them (`img.ink` in `style.css`), and the white-line plan of 1934 on the dark green (`img.night`). They were cropped and the paper tint was taken out. They are not covered by the licence of this project and stay with their owners.

## Change the words

Building texts are in `places.json`. After editing it, copy the whole file into `index.html`, between the lines `BEGIN places.json` and `END places.json`. The page reads that copy, which is what lets it open from a folder. The introduction, the story, the history and the credits are written directly in `index.html`. The facts behind the story are in `film/short/facts.csv`.

## Captions

`captions/` holds the film's captions in English, Italian and Greek. They are off until the viewer turns them on, because the English words are already in the picture. `python film/short/vtt.py` writes all three from `film/short/titles.json`, and brings the copy near the end of `index.html` and the running time up to date. No native speaker has read the Italian or the Greek yet.

## Licences

The typeface in `fonts/` is Baskervville, under the SIL Open Font License (`fonts/OFL.txt`). Map data is from OpenStreetMap contributors (ODbL) and Microsoft building footprints (CDLA Permissive 2.0). Both are credited on the page and need to stay there.

## The map, the library and the list of everything

`town.html`, `library.html` and `everything.html` read three files in `data/` that `python film/site/grow.py` writes from the project's records. Change `data/when.csv`, `data/pictures.csv`, `data/rooms.csv`, the bibliography or the catalogue, then run it again.
