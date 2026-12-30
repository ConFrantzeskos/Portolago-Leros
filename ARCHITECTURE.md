# Portolago-Leros · System & Methodology Architecture

This document explains how Portolago's **epistemic rules**, **deterministic engineering libraries**, **3D scene pipeline**, **research database**, and **multi-agent / human workflows** fit together into one reproducible system.

---

## 1. End-to-End Architecture

```mermaid
flowchart TD
    S["Primary Sources & Archives<br/>(Prints, Drawings, Books, Orthophotos — Never Copyrighted Scans in Git)"] --> R["Research Library (research/)<br/>1,721 CSV Records · 24 Dossiers · SQLite FTS5 + dHash (index.py)"]
    R --> P["Photogrammetry & Geodesy (pipeline/engine/)<br/>OpenCV RANSAC + k1/k2 Distortion + Covariance (photogrammetry.py)<br/>pyproj UTM35N / GGRS87 / QGIS GeoPackage (gis.py)"]
    P --> C["Epistemic Canon (pipeline/vision/canon/)<br/>6 Sealed Layers (0 Frame .. 5 Shells)<br/>canon.py (53 Planted-Fault Tests) · adjust.py (Huber IRLS)"]
    C --> B["3D Procedural & Modular Authoring<br/>pipeline/vision/*.py · bench.py (twins/over/strip)<br/>Modular Linked .blend + OpenUSD (scene_graph.py)"]
    B --> M["Automated Geometry QA<br/>BVH / trimesh Ground-Contact, Thin-Wall & Albedo Linter (mesh_audit.py)"]
    M --> Q["Render & Compute Orchestration<br/>OS flock GPU Queue & Sharding (gpu_queue.py)<br/>Blender Cycles (4.5.18 / 5.2) · Unreal 5.9 Path Tracer · NVIDIA FLIP"]
    Q --> O["Public Outputs<br/>Trilingual Web Study (film/site/, docs/) · 4K Stills & Documentary Film<br/>QGIS GeoPackage · OpenUSD & Blender Releases · Zotero CSL JSON"]

    CI["Zero-Cost CI & Local Guards<br/>.github/workflows/ci.yml ($0 Public Repo) · scripts/check_repo.py<br/>pytest (tests/) · ruff · coordination.py (2 KB State Board)"] -.-> R
    CI -.-> C
    CI -.-> B
```

---

## 2. Optimal Division of Labour (LLMs vs. Code vs. Libraries vs. Human)

A core design principle of Portolago is allocating every task to the class of tool that performs it with the highest accuracy and lowest bias:

| Responsibility | Owned By | Concrete Implementation | Rationale |
|---|---|---|---|
| **Archival discovery, historiography, Italian/Greek/Lerian writing, semantic tie naming** | **LLMs** (Antigravity, Codex, Claude) | `research/dossiers/`, `film/site/`, blind reading workflows | Strongest at cross-document reasoning, multilingual nuance, and distinguishing 1938 masonry from 1955 alterations. |
| **Camera resection, lens distortion, outlier rejection, covariance & 3D triangulation** | **Proven CV Libraries** | [`pipeline/engine/photogrammetry.py`](pipeline/engine/photogrammetry.py) (`OpenCV`, `SciPy`, optional `pycolmap`) | Exact Brown-Conrady `k1/k2` math, `solvePnPRansac`, Jacobian `±1σ` uncertainties, and leave-one-out leverage diagnostics. |
| **Coordinate projections & surveyor interoperability** | **Proven GIS Libraries** | [`pipeline/engine/gis.py`](pipeline/engine/gis.py) (`pyproj`, OGC GeoPackage WKB, GeoJSON) | Sub-millimetre accuracy across `Portolago local ↔ EPSG:32635 ↔ EPSG:2100 (GGRS87) ↔ EPSG:4326`; drag-and-drop QGIS QA. |
| **Ground-contact, topology, UE 5.8+ thin-wall & albedo QA** | **Deterministic Code** | [`pipeline/engine/mesh_audit.py`](pipeline/engine/mesh_audit.py) (`BVHTree`, `trimesh`, `canon.py`) | 100% deterministic coverage in seconds; frees human/LLM eyes for proportion, history, and photographic realism. |
| **Epistemic validation, layer sealing & joint adjustment** | **Deterministic Code** | [`pipeline/vision/canon.py`](pipeline/vision/canon.py), [`adjust.py`](pipeline/vision/adjust.py) | 53 self-testing planted-fault mutations, SHA-256 layer hashes (`seals.toml`), and Huber IRLS across all buildings. |
| **Modular 3D assembly & cross-engine interchange** | **3D Industry Standards** | [`pipeline/engine/scene_graph.py`](pipeline/engine/scene_graph.py) (Linked `.blend` + **OpenUSD**) | `canon.version()` + SHA-256 incremental caching; `~86 KB` linked town assembly vs. 1.9 GB monolithic rebuilds. |
| **Final path-traced stills & 4K film rendering** | **Render Engines + GPU Queue** | `farm.py`, [`gpu_queue.py`](pipeline/engine/gpu_queue.py), Cycles / Unreal 5.9, `develop.py`, `NVIDIA FLIP` | Kernel `fcntl.flock` mutual exclusion on Mac M5 + balanced LPT shard planning for optional burst rendering. |
| **Research lookup & cross-archive crop deduplication** | **Compiled Local Index** | [`research/index.py`](research/index.py) (`SQLite + FTS5`, 64-bit `dHash`) | Preserves merge-free per-desk CSVs in Git while delivering `~4 ms` BM25 queries and visual duplicate detection. |
| **CSV schema, privacy, media & test regression guards** | **Automated CI & Hooks** | [`.github/workflows/ci.yml`](.github/workflows/ci.yml), [`scripts/check_repo.py`](scripts/check_repo.py), `pytest`, `ruff` | Zero-cost (`$0/month`) enforcement on every push across all branches + offline `make hook` pre-push guard. |
| **Editorial judgment, site publication, spend, outreach & film approval** | **Owner (Human)** | [`AGENTS.md` #8](AGENTS.md) | Irreplaceable artistic, ethical, legal, and strategic authority. |

---

## 3. The Six-Layer Sealed Canon (`pipeline/vision/canon/`)

Every geometric position in the 1938 town lives in one place (`pipeline/vision/canon/*.toml`) and is locked strictly from the ground up:

| Layer | File | Contents & Verification Standard |
|---|---|---|
| **0 · Frame** | `frame.toml` | Geodetic anchor, registered orthophoto/plan roots, survey reading margins, and systematic shift/lean bounds. |
| **1 · Land** | `land.toml`, `ground.npz` | Natural pre-street ground grid (`ground()`) and 122+ written street/garden elevations verified against `≥ 2` independent roots. |
| **2 · Water's edge** | `edge.toml` | Continuous curves (`arc`/`spline`) for `town_wall`, `naval_quay`, and mole geometry verified against historical & modern solved cameras (`E0049`–`E0051`, `O0693`, `air-1940`, `air-2024`). |
| **3 · Streets** | `streets.toml` | Carriageways, kerbs, and pavement surface (`pavement()`) constrained by written street marks and verified thresholds. |
| **4 · Places** | `places.toml` | Building footprints, floor elevations, rotations, and measured corner readings solved jointly by `adjust.py`. |
| **5 · Shells** | `shells.toml`, `cameras.json` | Architectural shells checked via blind `bench.py twins` eye calibration, 4×–8× overlays, `mesh_audit.py`, and independent maker/judge sign-off. |
| **6 · Inside & Overlays** | `arredi.py`, `dress.py`, `ruin.py`, `raid.py` | Interiors, April 1938 holiday dressing, 1943 damage overlays, and any clearly marked `proposed` future conservation studies. |

---

## 4. Coordinate Reference Spine

To prevent single-precision floating-point jitter in 3D viewports and path tracers, all Blender and OpenUSD scenes operate in a **local metre Cartesian grid** (`X` east, `Y` north, `Z` up) anchored to WGS 84 / UTM Zone 35N (`EPSG:32635`):

* **Origin (`pipeline/atlas/grid.py` & `pipeline/engine/gis.py`):**
  `E_UTM = 484248.95010324265 + E_local`, `N_UTM = 4113389.371344496 + N_local`
* **Exact bidirectional transforms (`pipeline/engine/gis.py`):**
  * Local metres ↔ `EPSG:32635` (WGS 84 / UTM Zone 35N)
  * Local metres ↔ `EPSG:4326` (WGS 84 Geographic lon/lat, `< 1 µm` round-trip)
  * Local metres ↔ `EPSG:2100` (Greek Grid GGRS87 / Hellenic Cadastre, `< 2 mm` Helmert datum round-trip)
* **QGIS export:** `make gpkg` exports Layers 1–4 and all 32 solved camera stations into a standards-compliant OGC GeoPackage (`work/portolago_canon.gpkg`) and WGS84 GeoJSON (`work/portolago_canon.geojson`).

---

## 5. Multi-Agent Collaboration & Zero-Cost CI Spine

Three AI desks and one dedicated Mac M5 renderer coordinate cleanly through Git branches without colliding on shared files:

| Branch / Host | Role | Owned Write Paths |
|---|---|---|
| `claude/eloquent-lamport-3ip2o5` | **Builder (Claude)** | Orders (`film/site/review/briefs/`), merges, canon seals, core scene integration, `research/catalogue/builder.csv`. |
| `codex/review` (Mac M5) | **Reviewer & Unreal/Blender Builder (Codex)** | `film/site/review/findings.md`, `survey/`, `research/catalogue/codex.csv`, Unreal look-dev (`PortolagoUE`). |
| `antigravity/evidence` | **Evidence Desk, Builder & Lead Writer (Antigravity)** | `film/site/review/evidence/`, `research/catalogue/antigravity.csv`, `research/dossiers/`, `pipeline/engine/`, `tests/`. |
| Local Mac M5 folder (`out/`, `town/`) | **Renderer (Claude on M5)** | Heavy Cycles renders & clips (`farm.py` under `gpu_queue.py`); never pushes to Git. |

* **Zero-Cost CI (`.github/workflows/ci.yml`):** Standard `ubuntu-latest` runners are free and unmetered on public GitHub repositories, and the workflow uploads zero artifacts (`$0/month`). Every push runs `scripts/check_repo.py --strict-media`, `pipeline/vision/canon.py`, `pytest tests/`, and `ruff check`.
* **Blind Verification Discipline:** Independent verdicts are committed before reading peer review files, auditable in Git history via `python3 pipeline/engine/coordination.py verify-blind <my_file> <peer_file>`.
