# Portolago, Leros · Architectural Study, Evidence Ledger, and 1938 Metric Reconstruction of Lakki

[![Portolago Integrity & Engine CI](https://github.com/ConFrantzeskos/Portolago-Leros/actions/workflows/ci.yml/badge.svg)](https://github.com/ConFrantzeskos/Portolago-Leros/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE.md)
[![Data & Models: CC BY-SA 4.0](https://img.shields.io/badge/data%20%26%20models-CC%20BY--SA%204.0-lightgrey.svg)](LICENSE.md)

The most conspicuous feature of the market at **Lakki (Λακκί)**, on the Greek island of **Leros (Λέρος)**, is its clock tower. For anyone who looks closely, the best thing about the building is the twelve-metre circle cut out of its roof — an opening full of Aegean sky, framed by sixteen columns.

**Portolago-Leros** is an open, evidence-driven historical study, archival catalogue, and metric 3D reconstruction of **Portolago**, the model town built by the Italian administration on Leros in the 1930s. Every coordinate, elevation, roofline, and historical sentence is tied to named primary sources, verified across independent witnesses, and checked by deterministic software before a single finished picture is rendered.

[![The Mercato di Portolago in Lakki, seen from above in the Blender reconstruction. The clock tower overlooks the courtyard and its circular roof.](docs/overhead.jpg)](https://confrantzeskos.github.io/Portolago-Leros/film.html)

**[Explore the published study](https://confrantzeskos.github.io/Portolago-Leros/)** · **[Watch *Mercato di Portolago* (2 min)](https://confrantzeskos.github.io/Portolago-Leros/film.html)** · [Architecture](https://confrantzeskos.github.io/Portolago-Leros/architecture.html) · [Building Atlas](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) · [Battle of Leros](https://confrantzeskos.github.io/Portolago-Leros/battle-of-leros.html) · [Maps](https://confrantzeskos.github.io/Portolago-Leros/maps.html) · [Sources](https://confrantzeskos.github.io/Portolago-Leros/sources.html) · [Releases](https://github.com/ConFrantzeskos/Portolago-Leros/releases/latest)

**Languages:** [English](https://confrantzeskos.github.io/Portolago-Leros/) · [Ελληνικά · Λακκί Λέρου](https://confrantzeskos.github.io/Portolago-Leros/el.html) · [Italiano · Portolago, Lero](https://confrantzeskos.github.io/Portolago-Leros/it.html)

**Key project documents:** [Future Roadmap](ROADMAP.md) · [System Architecture](ARCHITECTURE.md) · [Active Work Plan (`PLAN.md`)](PLAN.md) · [Engine & Verification Manual](pipeline/engine/README.md) · [Research Library](research/README.md) · [Contributing](CONTRIBUTING.md)

---

## 1. What This Repository Contains

The repository spans two connected stages of work:

1. **Published v1.0 / v1.1 Study & Film (`docs/`, `blender/`, `data/`, `pipeline/atlas/`, `pipeline/metal/`):**
   The live public website on GitHub Pages, the two-minute animated film *Mercato di Portolago* with its original synthesised score (*Arc of Light*), the 28-plate Building Atlas (`Portolago_Atlas.blend`), the 38-site interactive island model (`Leros.blend` + browser Three.js viewer), and open GIS layers for Leros.
2. **Active v2.0 Full-Town 1938 Reconstruction, Evidence Ledger & Engineering Spine (`pipeline/vision/`, `pipeline/engine/`, `research/`, `film/site/`):**
   A ground-up, doctorate-grade reconstruction of Portolago as built around **April 1938** — governed by a single sealed geometric canon (`pipeline/vision/canon/`), a **1,721-record archival catalogue** and **24 mission dossiers** (`research/`), a **64,000+ LOC procedural Blender/USD pipeline** (`pipeline/vision/`), and a **library-backed verification & photogrammetry engine** (`pipeline/engine/`, `scripts/check_repo.py`, `tests/`).

---

## 2. Historical Background

### Why Portolago was built
Across the bay at **Lepida**, the Italian Navy established a major seaplane station and deep-water naval base in the 1920s–1930s. The base needed permanent quarters for officers, non-commissioned officers, civil servants, and civilian workers. Beginning in the early 1930s, the Fascist administration expropriated the marshy valley at the head of Lakki Bay, drained it, and laid out a planned town — **Portolago** (named both for the lake-like harbour and Governor Mario Lago) — with civic and housing designs led by **Rodolfo Petracco** and **Armando Bernabiti**.

The town plan encoded social and naval hierarchy directly into the street grid: detached two-family officers' villas along Viale del Re, four-family NCO apartment blocks (*palazzine I.N.C.I.S.*) along Viale Impero, workers' houses near the bay, and a monumental civic waterfront uniting the **Municipio / Casa Littoria** (Town Hall), **Albergo Roma** (Hotel), **Cinema-Teatro Roma**, **Via Querini** curved shops, **Dogana** (Customs House), **Mercato** (Municipal Market), **Scuola Elementare** (School), **Chiesa di San Francesco** (now Agios Nikolaos), **Casa del Balilla**, **Ospedale Navale**, **Caserma Marinai**, and **Caserma Regina**.

### 1943: The Battle of Leros
Following the Italian armistice of 8 September 1943, British forces reinforced Admiral **Luigi Mascherpa's** Italian garrison. On the morning of **26 September 1943**, German *Luftwaffe* bombers sank the Greek destroyer ***Vasilissa Olga* (Βασίλισσα Όλγα)** in Lakki Bay and fatally damaged **HMS *Intrepid*** (which capsized early on 27 September). Weeks of heavy air raids destroyed the seaward *Casa Littoria* wing of the Town Hall, the older two-storey house beside it, and parts of the waterfront. On **12 November 1943**, German forces launched **Operation *Taifun***; the garrison surrendered on **16 November 1943**.

### After the war
Under the **1947 Treaty of Paris**, the Dodecanese were united with Greece (formal ceremony in March 1948), and Portolago became **Lakki**. Portions of the former military infrastructure later housed the Royal Technical Schools, the Leros psychiatric institution, and political detainees during the 1967–1974 junta. Today Lakki preserves one of the most intact ensembles of 1930s Mediterranean Rationalist architecture anywhere — much of it weathered, altered, or at risk.

---

## 3. Methodology & Founding Rules

Portolago treats 3D reconstruction as **measurable historical scholarship**, aligned with the **London Charter** and **Seville Principles** for computer-based visualisation of cultural heritage. Every rule in [`AGENTS.md`](AGENTS.md) and [`pipeline/vision/standards/`](pipeline/vision/standards/README.md) is enforced in both process and code:

* **Two-independent-root verification ([`standards/verified.md`](pipeline/vision/standards/verified.md)):** Nothing carries weight until a second, unrelated source confirms it, read blind by someone who did not know the answer. Three readers of one photograph are one witness.
* **Ground-up sealed layers ([`standards/layers.md`](pipeline/vision/standards/layers.md), [`canon.py`](pipeline/vision/canon.py)):** **Layer 0** (Frame) → **Layer 1** (Land) → **Layer 2** (Water's edge) → **Layer 3** (Streets) → **Layer 4** (Places) → **Layer 5** (Shells) → **Layer 6** (Interiors & dressing). Each layer is validated by `canon.py` (which proves its own checks against **53 planted-fault mutation tests** before sealing a SHA-256 hash in `seals.toml`). No finished picture may render while any layer underneath it is open.
* **Explicit evidence grading:** Every element carries a provenance grade — `A` (photographed), `B` (measured), `C` (drawn), `D` (inferred), `E` (imagined) — and a built state (`built`, `altered`, `lost`, `never built`, `proposed`), alongside written `not_known` limits.
* **1938 as built:** Buildings stand as constructed around 1938 — never moved, improved, or beautified to suit a camera. Later alterations, 1943 raid damage, and any future restoration studies live strictly as separate overlay sheets.
* **Strict visual & privacy integrity:** Zero generative-AI imagery in finished work. No people and no music in the new 1938 documentary film. Private photographs, personal names, local workstation paths, and third-party copyrighted scans **never** enter this public repository (guarded automatically by CI and [`scripts/check_repo.py`](scripts/check_repo.py)).
* **Optimal mix of LLMs, deterministic code, and proven libraries:** LLMs handle historical research, multilingual synthesis, and semantic feature identification; proven libraries (**OpenCV**, **SciPy**, **Shapely**, **pyproj**, **trimesh**, **SQLite FTS5**, **OpenUSD**, **Blender Cycles**, **Unreal Engine 5**) handle photogrammetry, lens distortion, covariance, 3D BVH geometry checks, geodesy, search indexing, and path-traced rendering. See [ARCHITECTURE.md](ARCHITECTURE.md).

---

## 4. Repository Structure

| Path | Role | Key Entrypoints / Notes |
|---|---|---|
| [`pipeline/vision/`](pipeline/vision/README.md) | Core 1938 procedural town & building pipeline (145 Python scripts, 64K+ LOC) | `canon.py`, `adjust.py`, `bench.py`, `town.py`, `farm.py`, `canon/*.toml`, `standards/` |
| [`pipeline/engine/`](pipeline/engine/README.md) | Library-backed deterministic engineering & verification layer | `photogrammetry.py`, `mesh_audit.py`, `scene_graph.py`, `gis.py`, `coordination.py`, `gpu_queue.py` |
| [`research/`](research/README.md) | Shared archival library (**1,721 records** across 3 desks), **24 mission dossiers**, & search engine | `catalogue/*.csv`, `catalogue.py`, `index.py` (SQLite FTS5 + dHash), `review.py`, `dossiers/` |
| [`film/site/`](film/site/README.md) | New trilingual Portolago web study, film captions, and review/evidence archive | `index.html`, `pack.py`, `archive/`, `review/briefs/`, `review/evidence/`, `review/survey/` |
| [`docs/`](docs/) | Live published v1.1 GitHub Pages site (English, Greek, Italian, Three.js 3D island) | `index.html`, `el.html`, `it.html`, `island.html`, `buildings.html`, `sources.html` |
| [`data/`](data/) | Open geographic & historical datasets (`island/`, `atlas/`, `market/`, `italian-buildings/`) | OSM, Microsoft footprints, Copernicus DEM, transcriptions, alignment JSON |
| [`blender/`](blender/README.md) | Editable published Blender 4.5 LTS models (`Market`, `Atlas`, `Drawings`, `Lost_Sites`, `Field`) | Companion large downloads (`Leros.blend`, `Lakki_Town.blend`) via `scripts/download.py` |
| [`pipeline/atlas/`](pipeline/atlas/) & [`pipeline/metal/`](pipeline/metal/) | v1.0/v1.1 Building Atlas builder, local UTM grid (`grid.py`), and custom macOS Metal renderer | `scripts/check_atlas.py`, `scripts/check_island.py` |
| [`scripts/`](scripts/) | Repository integrity, privacy, media, site, atlas, and download tools | `check_repo.py`, `check.py`, `check_site.py`, `download.py` |
| [`tests/`](tests/) | Automated `pytest` suite with planted-fault mutation tests for all 8 engine modules | `test_engine_suite.py` (10/10 passing in ~4 s) |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Zero-cost public-repo GitHub Actions CI (`ubuntu-latest`, zero artifacts) | Runs `check_repo.py`, `canon.py`, `pytest`, and `ruff` on every push |

---

## 5. Quick Start & Local Verification

### Environment setup (`uv` + `pyproject.toml`)

```sh
git clone https://github.com/ConFrantzeskos/Portolago-Leros.git
cd Portolago-Leros

# 1. Core zero-dependency verification (Python 3.11+ stdlib only, ~1 s):
make check
# Runs scripts/check_repo.py --strict-media (130+ CSVs, TOML/JSON, privacy & media guard,
# research/catalogue.py, research/test_review.py).

# 2. Optional local zero-cost git pre-push hook:
make hook

# 3. Full analysis, photogrammetry, GIS, mesh-audit & test environment (no Blender needed):
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[analysis,dev]"
.venv/bin/python pipeline/vision/canon.py     # 53 planted-fault tests + 6-layer audit
.venv/bin/pytest tests/ -v                    # Engine mutation test suite

# 4. Headless Blender 4.5.18 LTS environment (strictly Python 3.11 + NumPy 1.26.4 ABI):
uv venv --python 3.11 .venv-bpy
uv pip install --python .venv-bpy/bin/python -e ".[vision-bpy,dev]"
```

### Common workflows (`Makefile`)

```sh
make index   # Compile 1,721 catalogue records + 24 dossiers into work/research.db (SQLite FTS5, ~120 ms)
python3 research/index.py query "town hall" --kind photograph   # Sub-5 ms BM25 search

make gpkg    # Export Layers 1-4 + 32 cameras to QGIS-ready work/portolago_canon.gpkg & .geojson
make board   # Generate 2 KB machine-readable agent status snapshot (work/board.json)
```

### Legacy v1.0 / v1.1 site, atlas & release downloads

```sh
python3 scripts/check.py
python3 scripts/check_site.py
python3 scripts/check_atlas.py
python3 scripts/check_history.py
python3 scripts/check_island.py
python3 scripts/download.py island    # or: animation, town, film, score, all (verified via SHA256SUMS)
```

---

## 6. Published Blender Models, Film & Score (v1.0 / v1.1 Releases)

| Download | Description |
| --- | --- |
| [Island model (`Leros.blend`) · 152 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.1.0/Leros.blend) | 38 sites on Leros terrain, each with its own camera ([interactive map](https://confrantzeskos.github.io/Portolago-Leros/island.html)). |
| [Building atlas (`Portolago_Atlas.blend`) · 51 MB](blender/Portolago_Atlas.blend) | 28 editable architectural studies, one camera per plate ([rebuild](pipeline/atlas/)). |
| [Drawing studies (`Portolago_Drawings.blend`) · 0.7 MB](blender/Portolago_Drawings.blend) | Seven studies including unbuilt Lepida designs and the lost Casa del Balilla. |
| [Lost sites (`Portolago_Lost_Sites.blend`) · 48 MB](blender/Portolago_Lost_Sites.blend) | Trial placements for Villa Apostolidi, the bombed Municipio wing, Casa del Balilla, and T.E.M.I. |
| [Island details (`Portolago_Field.blend`) · 2.8 MB](blender/Portolago_Field.blend) | Eight photographic field studies from Agia Marina customs house to Patella acoustic mirror. |
| [Market model (`Market.blend`) · 16 MB](blender/Market.blend) | Standalone architectural model of *Mercato di Portolago* with 14 study cameras. |
| [Animated market (`Mercato_di_Portolago.blend`) · 139 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.blend) | Full 3,600-frame animation at 30 fps in Blender 4.5 LTS with packed soundtrack. |
| [Lakki town study (`Lakki_Town.blend`) · 97 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Lakki_Town.blend) | Earlier nine-minute draft harbour and street tour ([15 camera stops](blender/)). |
| [Finished film (`Mercato_di_Portolago.mp4`) · 288 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.mp4) | *Mercato di Portolago* in 1920 × 1080 with ten chapters ([720p copy in repo](film/Mercato_di_Portolago_720p.mp4)). |
| [*Arc of Light* (`Arc_of_Light.wav`) · 35 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Arc_of_Light.wav) | Original 48 kHz, 24-bit stereo score ([synthesis script](pipeline/score.py)). |

---

## 7. Roadmap Snapshot

Where the project stands today (December 2026) and where it is heading — see **[ROADMAP.md](ROADMAP.md)** for full milestones, metrics, and governance gates:

| Phase | Scope | Status |
|---|---|---|
| **v1.0 – v1.1** | *Mercato di Portolago* film, 28-plate Building Atlas, 38-site Island Model & GitHub Pages site | **Published** |
| **v2.0 · Phase 1** | 1,721-record catalogue, 24 mission dossiers, deterministic engine (`pipeline/engine/` + free CI), and **locking Ground Layers 0–4** | **At sealing gate** |
| **v2.0 · Phase 2** | **Mercato Pilot** & linear-EXR **Cycles 5.2 LTS vs Unreal 5.9 Path Tracer** bake-off (`NVIDIA FLIP`), modular OpenUSD scene graph | **Next** |
| **v2.0 · Phase 3** | Remaining 1938 town-centre & outer shells (Layers 5–6), BVH mesh-audit CI, and `pycolmap` metric facade cloud | **Planned** |
| **v2.0 · Phase 4** | Evidence-graded trilingual public site (`EN` / `EL` / `IT`), 4K architectural stills, and 1938 documentary film | **Planned** |
| **v3.0 · Horizon** | Primary archive enquiries (Padua, GAK Leros, ACS Rome), open QGIS GeoPackage release, real-time Unreal/WebGPU walk, and a clearly separated *Lakki Future Conservation* overlay | **Future** |

---

## 8. Cite, Contribute & Reuse

* **Cite:** Cite original primary sources directly from [`research/catalogue/`](research/README.md) (exportable to Zotero via `python3 research/catalogue.py csl`) or the v1.1 [bibliography](docs/bibliography.csv). For the reconstruction itself, cite the model/commit alongside [`CITATION.cff`](CITATION.cff).
* **Contribute:** Dated photographs, Greek/Italian/English corrections, archival shelf marks, and pull requests are warmly welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) or [open an issue](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose).
* **Licences & Credits:** Original code is under **[MIT](LICENSES/MIT.txt)**; original models, films, documentation, and research data are under **[CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt)** ([`LICENSE.md`](LICENSE.md)). Third-party geographic layers (OpenStreetMap ODbL, Microsoft CDLA 2.0, Copernicus WorldDEM-30) and archive prints in `film/site/archive/` retain their own terms — see [`CREDITS.md`](CREDITS.md) before redistributing.
