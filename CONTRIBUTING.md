# Contributing to Portolago-Leros

You can help with a single observation. A photograph with a date and a viewpoint, a correction to a Greek place name or the page number of a drawing can settle a modelling question.

## Suggest a correction

[Open an issue](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose) and name the place. Greek, Italian and English place names are useful. Include the date or period, the viewpoint and the source. For a film correction give the chapter or timestamp. For a map correction give the layer and the `osm_way` or `source_line` identifier where possible.

Separate what you observed from what you inferred. A modern shop front can differ from a historic one. If two sources disagree, please include both. You can link to a source without uploading the original. Share only files you have the right to publish and remove personal details and unnecessary location metadata.

## Change a file

1. Fork the repository and create a branch for one change. Explain the problem in an issue first if it involves replacing a large Blender file.
2. For architecture, open [Market.blend](blender/Market.blend) in Blender 4.5 LTS. Keep the local origin and metre scale. Save experiments in `work/` and compare the same camera before and after. Coordinate binary edits to the same scene with other contributors.
3. For data, retain the original identifier, units, source, licence and date. Describe any projection, offset or adjustment. See the [island notes](data/island/) and [market notes](data/market/).
4. Run `python3 scripts/check.py` from the repository root. For geometry or camera edits also run the appropriate [Blender tests](pipeline/). State which checks ran, including any you could not run.
5. Open a pull request against `main`. Include a source and a short summary of the change. For a visible change, include a before and after view from the same position. Avoid render caches, backup files and full-resolution video in Git.

## Edit the public study

The [public site](https://confrantzeskos.github.io/Portolago-Leros/) is served from `docs/` on the main branch. Preview it from the repository root with `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [the local site](http://127.0.0.1:8000/). No build step is needed.

When adding a source, link it next to the claim and include a matching entry in [the catalogue](docs/sources.html) and [CSV](docs/bibliography.csv). Identify individual plates by page number. Keep the original model bibliography in `data/market/` as a record of that version. Run `python3 scripts/check_site.py` to check the links, languages, sitemap, bibliography and film timings. The check runs offline. Open new external links yourself to confirm that they support the claim.

## Reuse terms

By submitting work you agree to share your contribution under the [applicable project licence](LICENSE.md). Original code uses MIT. Original models, animation, music, research data and documentation use CC BY-SA 4.0. Keep third-party data and credits separate. Identify any additional terms clearly before submitting a new asset.
