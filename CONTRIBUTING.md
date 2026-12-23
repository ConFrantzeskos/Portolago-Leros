# Contributing to Portolago-Leros

One dated photograph can settle a question about a doorway. The spelling of a Greek place name or the page number of a drawing can help just as much.

## Suggest a correction

[Open an issue](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose) and name the place in Greek, Italian or English. Give the date or period, the viewpoint and your source. For a building, give the [plate number](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) and the direction of view. For the film, include the chapter or timestamp. For a map, name the layer and, if you can, give the `osm_way` or `source_line` identifier.

Tell us what you saw and what you deduced. A shopfront may have changed since the photograph was taken. If two sources disagree, include both. A link to the original is enough. Only upload files you have the right to publish. Remove personal details and unnecessary location metadata first.

## Change a file

1. Fork the repository and create a branch for a single change. If you plan to replace a large Blender file, describe the problem in an issue first.
2. For the [building atlas](pipeline/atlas/), edit the source and rebuild the affected view. For the standalone market, open [Market.blend](blender/Market.blend) in Blender 4.5 LTS. Keep the local origin and metre scale. Save experiments in `work/`. Compare the same camera view before and after each edit. Coordinate edits to the same binary scene file with other contributors.
3. For data, retain the original identifier, units, source, licence and date. Document any projection, offset or adjustment. See the [island notes](data/island/) and [market notes](data/market/).
4. From the repository root, run `python3 scripts/check.py`. For geometry or camera edits, also run the relevant [Blender tests](pipeline/). Run `python3 scripts/check_atlas.py` for the atlas, register and illustrated plates. Report which checks you ran and which you could not run.
5. Open a pull request against `main`. Summarise the change and cite your source. For visible changes, show both versions from the same viewpoint. Keep render caches, backup files and full-resolution video out of Git.

## Edit the public study

The [public site](https://confrantzeskos.github.io/Portolago-Leros/) runs directly from `docs/` on the main branch. To preview it without a build step, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` from the repository root and open [the local site](http://127.0.0.1:8000/).

Link each new source beside the claim it supports. Add matching entries to [the catalogue](docs/sources.html) and [the CSV](docs/bibliography.csv). Give a page number for each plate. Leave the original model bibliography in `data/market/` as a record of that version.

Run `python3 scripts/check_site.py` to check local links, languages, the sitemap, the bibliography and film timings. The check runs offline. Open each new external link and confirm that it supports the claim.

## Reuse terms

By submitting work you agree to share your contribution under the [applicable project licence](LICENSE.md). Original code uses MIT. Original models, animation, music, research data and documentation use CC BY-SA 4.0. Keep third-party data and credits separate. Identify any additional terms clearly before submitting a new asset.
