# Portolago-Leros · Future Roadmap

This roadmap tracks where **Portolago-Leros** stands today (December 2026) and the staged engineering, historical, and artistic path from locking the 1938 ground layers through full trilingual publication and an open long-term digital-heritage platform.

> **Governance note:** Day-to-day operational ordering is governed by [`PLAN.md`](PLAN.md) and [`AGENTS.md`](AGENTS.md). This roadmap aligns strictly with `PLAN.md` without altering its active step order, and respects [`AGENTS.md` #8](AGENTS.md) (publishing live, spending money or opening accounts, external archival correspondence, approving the film's story, and any AI-generated visual asset wait for the owner).

---

## Current Baseline (Completed through December 2026)

| Domain | What Is Already Built & Verified |
|---|---|
| **v1.0 / v1.1 Public Release** | Live trilingual GitHub Pages site (`docs/`), 2-minute *Mercato di Portolago* film + *Arc of Light* score, 28-plate Building Atlas, 38-site interactive island model (`Leros.blend` + Three.js viewer). |
| **Epistemic Canon (`pipeline/vision/canon/`)** | 6-layer data schema (`frame`, `land`, `edge`, `streets`, `places`, `shells`), `canon.py` with **53 planted-fault mutation tests** and SHA-256 layer seals (`seals.toml`), Huber-weighted `adjust.py` joint adjustment, and `bench.py` photogrammetric workbench (`twins`, `over`, `beside`, `strip`). |
| **Research Library (`research/`)** | **1,721 catalogued records** across 3 desks (ISAD(G) + Dublin Core + PRISMA-S search log), **24 mission dossiers** (including full audit of 20 repeating myths in Dossier 23 and 1943 raid/damage ledgers in Dossiers 18–19), CSL JSON Zotero export, and `research/index.py` (**118 ms** SQLite FTS5 + 64-bit dHash duplicate scanner). |
| **Central 1938 Shells** | Five core waterfront/civic shells independently reviewed across historical & modern photographs (`Town Hall` with bombed *Casa Littoria* wing, `Hotel Roma`, `Mercato`, `Via Querini`, `Customs House`), plus blind third-look verification of `villa-01`–`04` earth, `palazzina-05`–`10` Sheet 29 levels, `square` elevations, and the School sea-wall bend (`O0693`, `E0049`–`E0051`). |
| **Deterministic Engineering Spine (`pipeline/engine/`)** | All 8 core engineering gaps closed and tested (`tests/test_engine_suite.py` **10/10 passing**, **0 `ruff` warnings**): OpenCV `solvePnPRansac` + Brown-Conrady `k1/k2` distortion + Jacobian covariance + leverage (`photogrammetry.py`), BVH/trimesh 3D mesh & UE 5.8+ thin-wall linter (`mesh_audit.py`), modular linked `.blend` + OpenUSD scene graph (`scene_graph.py`), `pyproj` + QGIS GeoPackage exporter (`gis.py`), `2.1 KB` agent coordination board (`coordination.py`), crash-safe OS `flock` GPU queue (`gpu_queue.py`), `pyproject.toml` + `Makefile`, and **\$0/month** public-repo GitHub Actions CI. |

---

## Near-Term Roadmap (v2.0 · Active `PLAN.md` Execution)

### Phase 1 — Lock the Ground (Layers 0–4) & Bare-Town Proof *(In Progress — Closing Now)*
**Goal:** Produce a cryptographically sealed, surveyor-grade 1938 base map (`seals.toml`) on which every building, street, and camera rests permanently.

- [ ] **Merge & seal Layer 2 (`edge.toml`) at the School bend (`s = 405–500 m`)** using the converged blind `O0693` drone + `E0050`/`E0051` measurements (moving the adjacent footpath kerb in `streets.toml` together with the wall).
- [ ] **Seal Layers 0, 1, 2, 3, and 4** in `pipeline/vision/canon/seals.toml` (`canon.py seal 0..4` with three independent readers — Layer 1, 3, and 4 YES votes are already recorded by both Codex and Antigravity).
- [ ] **Run the Mac M5 bare-town photographic proof** (`town.py -- bare.blend bare` laid over every solved 1934–1940 and 2024 camera in `survey.md`).
- [x] **Activate zero-cost CI across branches** — `.github/workflows/ci.yml`, `pyproject.toml`, `Makefile`, `scripts/check_repo.py`, `pipeline/engine/`, `research/index.py`, and `tests/` merged and mended on `claude/eloquent-lamport-3ip2o5` (`1406396`–`fa50f8b`).
- [ ] **Burn down hardcoded stray coordinates** (`python3 pipeline/engine/mesh_audit.py strays`: currently `885` across 8 files, led by `querini.py` and `lago.py`) toward `0` per locked layer.

### Phase 2 — The Mercato Pilot & Renderer Bake-Off (`PLAN.md` Step 2)
**Goal:** Prove photorealistic 1938 visual quality on one flagship building end-to-end before scaling to the rest of Portolago, and settle the production rendering stack on objective data.

- [ ] **Complete the Mercato di Portolago pilot** (shell, stone/plaster/terrazzo/wood/glass materials, courtyard planting, interior stalls, and historical sky/sun lighting) verified side-by-side against 1936–1940 photographs.
- [ ] **Run the controlled 8-render bake-off** defined in [`film/site/review/blender-unreal.md`](film/site/review/blender-unreal.md):
  - Compare **Blender Cycles** (4.5.18 LTS CPU-denoised → evaluate 5.2 LTS with OIDN 2.5.0 Metal fix) vs. **Unreal Engine 5.9 Path Tracer** on linear EXRs through the single shared `develop.py` tone-mapper against an 8,192-sample reference using **NVIDIA FLIP** perceptual error maps.
  - Validate `materials.py` albedos (`≤ 0.80`), two-sided wall thickness (preventing UE 5.8+ ray leaks), and camera sensor/shift parity via `mesh_audit.py`.
- [ ] **Transition `town.py` from monolithic `.blend` builds to modular linked assets + OpenUSD (`pipeline/engine/scene_graph.py`)** so editing a single building rebuilds only that asset in seconds (`~86 KB` linked assembly + `portolago_town.usda`) rather than regenerating a 1.9 GB monolith.
- [x] **Adopt OS `flock` GPU scheduling (`pipeline/engine/gpu_queue.py`)** on the Mac M5 (`97c51cf`) using one shared parent-folder lock across clones and Unreal.

### Phase 3 — Complete 1938 Town-Centre & Outer Shells, Rooms, and Streetscape (Layers 5–6)
**Goal:** Bring every standing, altered, and 1943-lost building of 1938 Portolago to judged Layer 5 completion, then dress verified interiors and street life.

- [ ] **Build and blind-judge remaining shells** via the maker/judge dual-desk workflow (`standards/shell.md`), running `mesh_audit.py blend` automatically before every visual clay pass:
  - Older two-storey neoclassical house west of Town Hall's lost wing (`townhall.py` + `O0615` camera solve via `photogrammetry.py`),
  - School (`school.py` rebuild from drawings + `school-front.jpg`),
  - Casa del Balilla (`unbuilt.py` / surveyed shell),
  - Petty officers' flats (`palazzine.py`), workers' houses (`workers.py`), Caserma Regina (`regina.py`), Gonia warehouses (`gonia.py`), Officers' Club, Naval Hospital (`hospital.py`), Sailors' Barracks (`barracks.py`), and Church of San Francesco (`church.py`).
- [ ] **Metric facade baseline via multi-view SfM (`pycolmap`):** Run `photogrammetry.py:run_colmap_sfm` + Sim(3) alignment over a clean set of modern public/owner-approved street & aerial photographs of surviving 1938 facades (kept outside Git) to generate a sub-5 cm ground-truth reference cloud.
- [ ] **Complete Layer 6 interiors & verifiable details** (e.g., Customs House upstairs graniglia tile floor from `O0679`–`O0691`, Cinema auditorium, Market stalls, Hotel *salone*, School classrooms) with every inferred element tagged `grade = "D"`.
- [ ] **Rotate `messages.md` into monthly archives** (`coordination.py rotate`, matching the `answers.md` split completed in `1406396`) to keep agent context lean while preserving full Git history.

### Phase 4 — Trilingual Public Study (`EN` / `EL` / `IT`) & 1938 Documentary Film (`PLAN.md` Steps 4–5)
**Goal:** Publish an authoritative, evidence-graded public work in English, Greek, and Italian, paired with 4K architectural stills and the silent/natural-sound 1938 documentary film.

- [ ] **Rewrite and grade the English public page (`Step 4a`):** Fold in all 12 factual audit corrections and all 20 myth-checks from Mission Dossier 23, with explicit per-claim provenance grades (`A–E`) and citations linked directly to the 1,721-record catalogue.
- [ ] **Produce idiomatic, native-reviewed Greek (`Ελληνικά`) and Italian (`Italiano`) editions (`Step 4b`):** First-principles writing (never literal machine translation), preserving authentic Lerian Greek terminology and 1930s Italian architectural/naval vocabulary.
- [ ] **Render final 4K stills and documentary film (`Step 5`):**
  - Hero stills and look-dev on the Mac M5 Max.
  - Optional **owner-approved cloud GPU burst sharding** (`gpu_queue.py shard` + containerised `farm.py`) to turn multi-week 4K walk renders into an overnight batch.
  - Final editorial review of every cut, caption, light match (`lightcheck.py`), and historical year check before going live (owner gate).

---

## Long-Term Horizon (v3.0+ · Open Digital-Heritage Platform)

### 1. Closing Primary Archival Gaps (`research/wanted.md`) *(Owner-Gated Correspondence)*
Direct archival enquiries to resolve the remaining `not known` questions documented across the 24 dossiers:
* **Università di Padova / Fondo Petracco & Pellegrini:** Original Portolago civic elevations, Town Hall *Casa Littoria* wing plans, and construction dates.
* **GAK Leros (*Catasto di Lero* & Municipal Archives):** Ownership and pre-1934 cadastral history of the bombed neoclassical house west of the Town Hall, expropriation decrees, and local Lerian shopkeepers' names.
* **Archivio Centrale dello Stato (ACS, Rome), Ufficio Storico della Marina Militare (USMM), and Istituto Luce:** 1934–1940 inauguration newsreels, Lepida/San Giorgio naval base drawings, and 1943 damage logs.

### 2. Academic & Surveyor Interoperability
* **Versioned Open GIS Releases:** Publish `portolago_canon.gpkg` (`EPSG:32635` UTM 35N + `EPSG:2100` Greek GGRS87 + `EPSG:4326` WGS84) with every tagged release so Greek conservation architects, archaeologists, and historians can open Portolago's sealed 1938 plan directly in **QGIS** alongside Hellenic Cadastre (*Ktimatologio*) and modern orthophotos.
* **Bibliographic & Heritage Standards:** Publish versioned **CSL JSON** (`research/catalogue.json`) for Zotero/BibTeX citation, and map the catalogue schema toward **CIDOC-CRM** / **IIIF** interoperability for museum and university collections.
* **OpenUSD Asset Release:** Publish modular, provenance-annotated `.usd` building packages alongside Blender releases so downstream researchers can inspect Portolago in Blender, Unreal Engine, Houdini, or web viewers without custom converters.

### 3. Interactive Real-Time 1938 Exploration & "Lakki's Potential Future" Chapter
* **Interactive 1938 Walk-Through:** Leverage the modular OpenUSD + Unreal 5.9 (or WebGPU/Three.js) pipeline to let visitors walk freely along 1938 Lungomare, Piazza Roma, Via Querini, and the Mercato courtyard, toggling between 1938 historical photography and the metric model.
* **Architectural Conservation & *Glory Recaptured* Overlay (`state = "proposed"`):** As a clearly separated, owner-guided closing chapter — **strictly isolated from the 1938 historical base canon** — explore what sensitive, historically faithful restoration of Lakki's threatened Rationalist waterfront (Cinema, Hotel Roma, Mercato, School, Via Querini, Customs House) could look like for Leros's cultural and civic future, giving local stakeholders and conservation bodies a concrete visual benchmark grounded in exact 1938 dimensions.
