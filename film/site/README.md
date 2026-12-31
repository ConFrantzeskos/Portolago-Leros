# Portolago film site

This is the unpublished English draft for the longer film. Open [index.html](index.html) in a browser. You can read all nine chapters, visit 19 buildings and neighbourhoods, and compare 13 other places on Leros with the photographs and drawings.

The walk through the town centres on 21 April 1938. Later buildings, wartime losses and designs that stayed on paper have their own dates. The last chapter, *An August night*, imagines a future for Lakki.

Two public sites already exist. [The F Rant](https://thefrant.com/ai-lab/portolago/) hosts the two-minute market film, essay and collection. [The reconstruction guide](https://confrantzeskos.github.io/Portolago-Leros/) includes the island model and research. Both have separate sources. Editing or packing this folder leaves both sites alone. Release of the longer film site is a separate decision for the owner.

## Editing the draft

- Change the chapters, chronology, island stops and credits in `index.html`. The opening film link leads to the public Mercato film until a local copy of the longer film is ready.
- Edit the building entries in [places.json](places.json). Copy that file exactly into the script with `id="places"` between the two marker comments in `index.html`. The embedded copy lets the page open from disk.
- For a change to an archive caption, check [archive/list.csv](archive/list.csv), the relevant figure or enlargement and the `originals` data in `index.html`. Keep the source, credit and link together. The [research dossiers](../../research/dossiers/) record the evidence and disagreements.
- The [project plan](../../PLAN.md) calls for a second reading of the English and a check of the facts before the Italian and Greek editions. The timed subtitles in `captions/` belong to an earlier cut. They still need language review. Use `python3 film/short/vtt.py` only when updating those cues from [titles.json](../short/titles.json). The length shown for a playable film comes from its media file.

## Previewing with pictures

From the repository root, use the film environment with OpenCV, NumPy, Pillow and Numba. Choose a separate preview directory. The packer can move superseded material out of that directory.

```sh
python3 film/site/pack.py work/film-preview
python3 -m http.server 8000 --bind 127.0.0.1 --directory work/film-preview
```

Open [the local preview](http://127.0.0.1:8000/) and check a chapter, a building and the return link. Open [the media check](http://127.0.0.1:8000/?check) to distinguish missing files from pictures and films still in production. Copied building links refer to the current preview.

The first command copies the page, fonts, captions, archive and island pictures. It also indexes existing media in `media/files.js`. A fresh preview has no rendered walks or long film. To add stills from renders, run `python3 film/site/pack.py RENDERS work/film-preview`. The packer records the input and settings beside the preview in `film-preview.pack.json`. Re-run the first command after adding finished files.

## Media names

| File | Size |
| --- | --- |
| `media/film/portolago-film.mp4` | 1920 × 1080, H.264 and AAC, saved for streaming (`-movflags +faststart`) |
| `media/film/portolago-film.jpg` | 1920 × 1080, shown until the film starts |
| `media/stills/cover.jpg` | The opening screen, with the title at lower left |
| `media/stills/story-<name>.jpg`, `ring-<year>.jpg`, `wing-<with or without>.jpg`, `film.jpg` | The pictures of the story, listed in `pictures.py` |
| `media/walks/<key>.mp4` | 1920 × 1080, H.264 and AAC |
| `media/walks/<key>.jpg` | 1920 × 1080 |
| `media/stills/<key>-<view>.jpg` | 2880 × 1620 |

For each still, the packer makes an original and copies with `-1600` and `-800` at the end of the name. The story skips missing stills and their captions.

| File | Size |
| --- | --- |
| `media/compare/<key>-drawing.jpg` | Any shape, about 2400 wide |
| `media/compare/<key>-model.jpg` | Same size and framing as the drawing |

Use the lowercase building key and the view names in [places.json](places.json). For example, `villa-03-a-corner` is filed as `villas-a-corner`. The first available still goes on the card. Check its alt text against the picture. The comparison slider appears when both the drawing and the model view exist.

## Sources and rights

The archive credits identify the owners of the original photographs, plans and drawings. Some images have been cropped and the tint of the paper reduced. The project licence excludes these originals. The `island/` folder holds colour reconstructions and the matched historic views. See [the island scenes](../../pipeline/vision/isole/) and [map generator](../../pipeline/web/leros_map.py).

Retain the credits for OpenStreetMap contributors (ODbL), Microsoft building footprints (CDLA Permissive 2.0) and Copernicus elevation data. The bundled fonts use the SIL Open Font License. See [Baskervville](fonts/OFL.txt) and [GFS Didot](fonts/OFL-gfs-didot.txt).

## The map, the library and the list of everything

`town.html`, `library.html` and `everything.html` read three files in `data/` that `python film/site/grow.py` writes from the project's records. Change `data/when.csv`, `data/pictures.csv`, `data/rooms.csv`, the bibliography or the catalogue, then run it again.
