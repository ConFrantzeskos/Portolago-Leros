# Portolago, Leros

[![Checks](https://github.com/ConFrantzeskos/Portolago-Leros/actions/workflows/ci.yml/badge.svg)](https://github.com/ConFrantzeskos/Portolago-Leros/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE.md)
[![Models & Data: CC BY-SA 4.0](https://img.shields.io/badge/models%20%26%20data-CC%20BY--SA%204.0-lightgrey.svg)](LICENSE.md)

The most conspicuous feature of the market at **Lakki (Λακκί)**, on the Greek island of **Leros (Λέρος)**, is its clock tower. For anyone who looks closely, the best thing about the building is the circle cut out of its roof — on the 1934 plan the opening measures twelve metres across, framed by sixteen columns on an eighteen-metre ring.

In the 1930s, the Italian administration reclaimed the marsh at the head of Leros's deep natural harbour and built a Rationalist new town beside the older houses along the shore. They called it **Portolago**. In the autumn of 1943, German air raids and landings turned the bay into a battlefield. Today Lakki still stands — sun-bleached, salt-worn, half-altered, and quietly extraordinary: one of the finest ensembles of interwar modern architecture left anywhere in the Mediterranean.

**Portolago-Leros** is an open study and reconstruction of that town as it stood around **1938**, as it was meant to be, what it could have been, and what it still might be.

[![The Mercato di Portolago in Lakki, seen from above in the Blender reconstruction. The clock tower overlooks the courtyard and its circular roof.](docs/overhead.jpg)](https://confrantzeskos.github.io/Portolago-Leros/film.html)

**[Read the published study](https://confrantzeskos.github.io/Portolago-Leros/)** · **[Watch *Mercato di Portolago* (2 min)](https://confrantzeskos.github.io/Portolago-Leros/film.html)** · **[Explore Leros in 3D](https://confrantzeskos.github.io/Portolago-Leros/island.html#model)** · [Architecture](https://confrantzeskos.github.io/Portolago-Leros/architecture.html) · [Building Atlas](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) · [Battle of Leros](https://confrantzeskos.github.io/Portolago-Leros/battle-of-leros.html) · [Maps](https://confrantzeskos.github.io/Portolago-Leros/maps.html) · [Sources](https://confrantzeskos.github.io/Portolago-Leros/sources.html) · [Releases](https://github.com/ConFrantzeskos/Portolago-Leros/releases/latest)

**Languages:** [English](https://confrantzeskos.github.io/Portolago-Leros/) · [Ελληνικά · Λακκί Λέρου](https://confrantzeskos.github.io/Portolago-Leros/el.html) · [Italiano · Portolago, Lero](https://confrantzeskos.github.io/Portolago-Leros/it.html)

**Where the work is kept:** [Active Plan (`PLAN.md`)](PLAN.md) · [Roadmap](ROADMAP.md) · [How It Is Built (`ARCHITECTURE.md`)](ARCHITECTURE.md) · [The Board](pipeline/vision/canon/board.md) · [The Library](research/README.md) · [The Engine](pipeline/engine/README.md) · [Contributing](CONTRIBUTING.md)

---

## The town and its story

### Out of the marsh
The Italian naval base occupied several shores of Lakki Bay: a seaplane station at **Lepida**, the **Naval Hospital** and **Sailors' Barracks** at **Gonià** (built by naval engineers to a different design from Rodolfo Petracco's proposal), and **Caserma Regina** inland. On the low, marshy flats at the head of the bay, the administration reclaimed the marshy ground, planted eucalyptus along the avenues, and set architects **Rodolfo Petracco** and **Armando Bernabiti** at the centre of the new town.

Portolago served the Italian garrison and its families. Across the 1930s building programme — for the April 1938 scene, the Cinema-Theatre opened in October 1938, San Francesco was complete by May 1939, and the first workers' house was still under construction in 1939 — the town grew as an essay in curve, shadow, and rank: detached officers' villas and petty officers' flats set back in gardens, workers' houses near the water, the sweeping curved canopy of **Via Querini Stampalia**, and a waterfront civic quarter uniting the **Town Hall** (with its seaward *Casa Littoria* wing), **Albergo Roma**, the **Cinema-Theatre**, the **Customs House**, the **Mercato**, the **Elementary School**, the **Church of San Francesco** (now Agios Nikolaos), and the **Casa del Balilla**.

### Autumn 1943
After the Italian armistice of 8 September 1943, British troops came in beside Admiral **Luigi Mascherpa's** Italian garrison. On the morning of **26 September 1943**, German bombers caught the Greek destroyer ***Vasilissa Olga*** and **HMS *Intrepid*** inside Lakki Bay; *Vasilissa Olga* sank in the morning raid, and *Intrepid* was hit again that afternoon, abandoned by her crew, and capsized early the next morning (02:00 on 27 September in the British war diary). Heavy air raids followed through October and November, and bombing destroyed the seaward wing of the Town Hall. On **12 November 1943**, German troops landed across the island, and the garrison surrendered on **16 November 1943**, leaving Leros under German occupation until the end of the war.

### Lakki today
In 1947–1948 the Dodecanese were united with Greece, and the old name **Lakki** came back into use. Over the decades that followed, the former naval buildings held the Royal Technical Schools, the island's psychiatric hospital, and — between July 1967 and 1970–1971 during the 1967–1974 junta — political detainees. Yet the bones of the 1930s town remain remarkably whole — battered by salt wind and neglect, waiting to be seen clearly again.

---

## Two stages of work in this repository

1. **The published study (v1.0 – v1.1):** The live GitHub Pages site (`docs/`), the two-minute film *Mercato di Portolago* with its original score *Arc of Light*, the 28-plate Building Atlas (`blender/Portolago_Atlas.blend`), the 38-site island model (`Leros.blend`), and open map layers (`data/island/`).
2. **The full 1938 reconstruction (in progress):** Nineteen buildings set in one measured town (`pipeline/vision/`), an open archival catalogue and dossiers (`research/`), a rewritten trilingual study (`film/site/`), and two films — **the main film in five acts** (from the marsh to a future that might still happen) and **the raid with the Battle of Leros round it**.

Progress is counted on one page, [`board.md`](pipeline/vision/canon/board.md): **nineteen buildings, seven stages each**, where a stage counts only when somebody other than its maker has passed it. Right now, **no ground layer is locked yet** (the revised school place and sea wall before it are built in the working town and under blind review, with a half-metre limit in the centre), and **seven building shells have passed**: the Mercato, Albergo Roma, the Town Hall, the shops of Via Querini Stampalia, the Customs House, the Casa del Balilla, and the Church of San Francesco.

---

## How the work is held to account

Every wall, roofline, and historical claim answers to [`AGENTS.md`](AGENTS.md) and [`pipeline/vision/standards/`](pipeline/vision/standards/README.md):

- **Two independent witnesses ([`verified.md`](pipeline/vision/standards/verified.md)):** Nothing settles a fact or a measurement until a second, unrelated source confirms it, read blind by somebody who did not know the answer. Three readers of one photograph are one witness.
- **From the ground up ([`layers.md`](pipeline/vision/standards/layers.md)):** Frame, land, water's edge, streets, places, shells, and only then rooms and dressing. Every building's shell is tested by laying the bare model directly over a real photograph of its time from the photographer's own standpoint, with control points held back.
- **Every claim graded:** `A` (photographed), `B` (measured), `C` (drawn), `D` (inferred), or `E` (imagined), with built, altered, lost, and never-built structures kept strictly apart. Where a source cannot be found, we say "not known".
- **Plain craft and strict privacy:** Nothing from an image generator enters finished work. Private photographs, personal names, local computer paths, and the full working photographic library stay outside Git; only selected, credited reproductions listed in [`film/site/archive/list.csv`](film/site/archive/list.csv) are kept in the site archive.

---

## Repository map

| Folder | What lives there |
| --- | --- |
| [`pipeline/vision/`](pipeline/vision/README.md) | The 1938 town and building scripts in Blender 4.5 LTS, the standards, and `canon/` (`frame`, `land`, `edge`, `streets`, `places`, `shells`, `board.md`) |
| [`pipeline/engine/`](pipeline/engine/README.md) | Supporting Python tools for photogrammetry, mesh checks, linked/USD scenes, GIS export, GPU locking, and agent coordination |
| [`research/`](research/README.md) | The shared archival catalogue (one CSV per desk), mission dossiers, search log, and local search index |
| [`film/site/`](film/site/README.md) | The new trilingual study, captions, review briefs, blind surveys, and evidence notes |
| [`docs/`](docs/) | The published study in English, Greek and Italian, with the [3D island viewer](https://confrantzeskos.github.io/Portolago-Leros/island.html#model) |
| [`pipeline/web/`](pipeline/web/README.md) | Tools to export the terrain and 45 building studies from Blender and build the Three.js viewer |
| [`data/`](data/) | Open geographic layers (OpenStreetMap, Microsoft footprints, Copernicus DEM) and v1.0/v1.1 historical datasets |
| [`blender/`](blender/README.md) | Published editable Blender 4.5 LTS scenes (`Market`, `Atlas`, `Drawings`, `Lost_Sites`, `Field`) |
| [`pipeline/atlas/`](pipeline/atlas/) & [`pipeline/metal/`](pipeline/metal/) | v1.0/v1.1 Building Atlas scripts, local UTM grid (`grid.py`), and macOS Metal renderer |
| [`scripts/`](scripts/) & [`tests/`](tests/) | Offline integrity, privacy, media, atlas, and site checks, plus planted-fault tests (`pytest`) |

---

## Quick start

The default branch (`main`) contains the published study, the 1938 reconstruction in progress and the tools to check both.

```sh
git clone https://github.com/ConFrantzeskos/Portolago-Leros.git
cd Portolago-Leros

# Check tables, canon files, catalogue, paths, and media rules (Python 3.11+ stdlib only)
make check

# Optional local git pre-push check
make hook

# Install analysis, photogrammetry, GIS, mesh-audit, and test dependencies
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[analysis,dev]"
make canon BPY_PYTHON=.venv/bin/python
make test BPY_PYTHON=.venv/bin/python

# Headless Blender 4.5.18 LTS (requires Python 3.11 + NumPy 1.26.4 ABI)
uv venv --python 3.11 .venv-bpy
uv pip install --python .venv-bpy/bin/python -e ".[vision-bpy,dev]"
```

Common shortcuts:

```sh
make index                                # Build local SQLite search index over the research library
python3 research/index.py query "town hall" --kind photograph
make gpkg BPY_PYTHON=.venv/bin/python     # Export canon ground layers and cameras to QGIS GeoPackage & GeoJSON
make board                                # Write a compact status snapshot to work/board.json
```

These checks cover the public site, the atlas and the browser model. The last command downloads the editable island scene.

```sh
python3 scripts/check.py
python3 scripts/check_site.py
python3 scripts/check_atlas.py
python3 scripts/check_history.py
python3 scripts/check_island.py
python3 scripts/check_web.py
python3 scripts/download.py island    # or: animation, town, film, score, all
```

---

## Published downloads (v1.0 – v1.1)

| Download | Description |
| --- | --- |
| [Island model (`Leros.blend`) · 152 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.1.0/Leros.blend) | 38 sites on Leros terrain, each with its own camera ([interactive map](https://confrantzeskos.github.io/Portolago-Leros/island.html)). |
| [Building atlas (`Portolago_Atlas.blend`) · 51 MB](blender/Portolago_Atlas.blend) | 28 editable architectural studies, one camera per plate ([rebuild](pipeline/atlas/)). |
| [Drawing studies (`Portolago_Drawings.blend`) · 0.7 MB](blender/Portolago_Drawings.blend) | Seven studies including unbuilt Lepida designs and the lost Casa del Balilla. |
| [Lost sites (`Portolago_Lost_Sites.blend`) · 48 MB](blender/Portolago_Lost_Sites.blend) | Trial placements for Villa Apostolidi, the bombed Town Hall wing, Casa del Balilla, and T.E.M.I. |
| [Island details (`Portolago_Field.blend`) · 2.8 MB](blender/Portolago_Field.blend) | Eight photographic field studies from Agia Marina customs house to Patella acoustic mirror. |
| [Market model (`Market.blend`) · 16 MB](blender/Market.blend) | Standalone architectural model of *Mercato di Portolago* with 14 study cameras. |
| [Animated market (`Mercato_di_Portolago.blend`) · 139 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.blend) | Full animation at 30 fps in Blender 4.5 LTS with packed soundtrack. |
| [Lakki town study (`Lakki_Town.blend`) · 97 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Lakki_Town.blend) | Earlier nine-minute harbour and street tour ([15 camera stops](blender/)). |
| [Finished film (`Mercato_di_Portolago.mp4`) · 288 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.mp4) | *Mercato di Portolago* in 1920 × 1080 ([720p copy in repo](film/Mercato_di_Portolago_720p.mp4)). |
| [*Arc of Light* (`Arc_of_Light.wav`) · 35 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Arc_of_Light.wav) | Original 48 kHz, 24-bit stereo score ([synthesis script](pipeline/score.py)). |

---

## Cite, contribute, and reuse

- **Cite:** Cite original primary sources directly from [`research/catalogue/`](research/README.md) (exportable via `python3 research/catalogue.py csl`) or [`docs/bibliography.csv`](docs/bibliography.csv). For the reconstruction itself, cite the release or commit with [`CITATION.cff`](CITATION.cff).
- **Contribute:** One dated photograph, a Greek or Italian place name, or an archive shelf mark can settle an open question — see [`CONTRIBUTING.md`](CONTRIBUTING.md) or [open an issue](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose).
- **Licences and credits:** Original code is [MIT](LICENSES/MIT.txt); original models, films, prose, and research data are [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) ([`LICENSE.md`](LICENSE.md)). Third-party map layers (OpenStreetMap ODbL, Microsoft CDLA 2.0, Copernicus WorldDEM-30) and archival reference prints in `film/site/archive/` keep their own terms — see [`CREDITS.md`](CREDITS.md).
