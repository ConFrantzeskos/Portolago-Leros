# How Portolago-Leros Is Built

This note explains how the archive, the measurements, the Blender scenes, the checking tools, and the desks fit together. Operational rules live in [`AGENTS.md`](AGENTS.md) and [`pipeline/vision/standards/`](pipeline/vision/standards/README.md); work order lives in [`PLAN.md`](PLAN.md).

---

## 1. The chain from source to picture

```mermaid
flowchart TD
    S["Primary Sources & Archives<br/>(Full Working Library Outside Git · Selected Credited Prints in film/site/archive/)"] --> R["Research Library (research/)<br/>Per-Desk CSV Catalogues · Mission Dossiers · One door (library.py)"]
    R --> P["Photogrammetry & Geodesy (pipeline/engine/)<br/>OpenCV RANSAC, Lens Distortion & Covariance (photogrammetry.py)<br/>pyproj UTM35N / GGRS87 & QGIS GeoPackage (gis.py)"]
    P --> C["Shared Canon (pipeline/vision/canon/)<br/>Layers 0 to 5 (Frame .. Shells) · canon.py · adjust.py"]
    C --> B["3D Building & Town Scripts<br/>pipeline/vision/*.py · bench.py · scene_graph.py"]
    B --> M["Automated Geometry Checks<br/>BVH / trimesh Ground Contact, Thin-Wall & Albedo Audit (mesh_audit.py)"]
    M --> Q["Rendering & GPU Queue<br/>Shared OS flock Lock (gpu_queue.py) · Blender Cycles · Unreal Pilot"]
    Q --> O["Outputs<br/>Trilingual Page (film/site/, docs/) · Walks · Two Films (Five-Act Main Film & 1943 Raid)"]

    CI["Checks & Hooks<br/>.github/workflows/ci.yml · scripts/check_repo.py · pytest · ruff"] -.-> R
    CI -.-> C
    CI -.-> B
```

---

## 2. What each kind of tool does

We let people and language models do what requires reading, judgement, and historical knowledge, and let proven libraries do the arithmetic and geometry:

| Job | Handled by | Where it lives |
| --- | --- | --- |
| Archival reading, Greek/Italian/English prose, identifying 1938 masonry vs later alterations, judging photographs | Desks (Antigravity, Codex, Claude) | `research/dossiers/`, `film/site/`, blind review notes |
| Camera resection, radial lens distortion, RANSAC screening, parameter margins, ray-to-ground projection | OpenCV, SciPy, NumPy | [`pipeline/engine/photogrammetry.py`](pipeline/engine/photogrammetry.py) |
| Coordinate transforms (`local ↔ UTM 35N ↔ GGRS87 ↔ WGS 84`) and QGIS export | `pyproj`, GeoPackage / GeoJSON | [`pipeline/engine/gis.py`](pipeline/engine/gis.py) |
| Ground-contact, broken-mesh, thin-wall, and albedo checks before a shell goes to the judge | Blender `BVHTree`, `trimesh` | [`pipeline/engine/mesh_audit.py`](pipeline/engine/mesh_audit.py) |
| Layer checks, version fingerprints, and joint placement adjustment | `canon.py`, `adjust.py` | [`pipeline/vision/canon.py`](pipeline/vision/canon.py), [`adjust.py`](pipeline/vision/adjust.py) |
| Modular linked `.blend` scenes and OpenUSD stage export | Blender `bpy`, SHA-256 cache | [`pipeline/engine/scene_graph.py`](pipeline/engine/scene_graph.py) |
| Path-traced rendering and single-GPU sharing on the Mac M5 | Blender Cycles, Unreal (pilot), OS `fcntl.flock` | `farm.py`, [`pipeline/engine/gpu_queue.py`](pipeline/engine/gpu_queue.py) |
| One question to everything we say, cite and hold, in three languages; what we hold and haven't read | SQLite FTS5 | [`research/library.py`](research/library.py) |
| The same picture on several sites | 64-bit dHash | [`research/twins.py`](research/twins.py) |
| Table, canon, privacy, path, media, and unit-test checks on every push | GitHub Actions (`ubuntu-latest`, free on public repos) & local pre-push hook | [`.github/workflows/ci.yml`](.github/workflows/ci.yml), [`scripts/check_repo.py`](scripts/check_repo.py), [`tests/`](tests/) |
| Editorial direction, publishing live, spending, outside letters, and film approval | The owner | [`AGENTS.md`](AGENTS.md) |

---

## 3. The layer model (`pipeline/vision/canon/`)

Every ground coordinate and building placement lives once in `pipeline/vision/canon/*.toml`. Nothing above a layer is considered finished while the layer under it is still open; the target accuracy in the town centre is half a metre.

| Layer | File | What it holds |
| --- | --- | --- |
| **0 · Frame** | `frame.toml` | Geodetic anchor, registered orthophotos and plans, and reading margins. |
| **1 · Land** | `land.toml`, `ground.npz` | Natural ground surface and written spot heights aiming for two independent roots (carrying a shared sea-datum uncertainty of about `0.4 m`). |
| **2 · Water's edge** | `edge.toml` | Sea wall (`town_wall`), naval quay, and mole curves tested against solved photographs. |
| **3 · Streets** | `streets.toml` | Block kerbs, carriageways, and street gutters. |
| **4 · Places** | `places.toml` | Building footprints, drawing zero (`level`, usually pavement — a floor may stand above it), turns, and corner readings solved jointly by `adjust.py`. |
| **5 · Shells** | `shells.toml`, `cameras.json` | Building shells checked on `bench.py` against real photographs from the photographer's own standpoint, then passed by a second desk. |
| **6 · Rooms** | `arredi.py` | Verified rooms (`layers.md`); fittings, street life, and period changes (`dress.py`, `ruin.py`, `raid.py`) follow separate rules. |

No layer is locked until independent blind checks agree and the builder records the seal (the first seal creates `seals.toml`).

---

## 4. Coordinate system

To keep coordinates small and free of floating-point drift in 3D viewports, Blender scenes use a local metre grid (`E` east, `N` north, `H` height above sea datum) tied to WGS 84 / UTM Zone 35N (`EPSG:32635`):

- **Origin (`pipeline/atlas/grid.py` and `pipeline/engine/gis.py`):**
  `E_UTM = 484248.95010324265 + E_local`, `N_UTM = 4113389.371344496 + N_local`
- **Transforms (`pipeline/engine/gis.py`):** Bidirectional conversion between the local grid, `EPSG:32635` (UTM 35N), `EPSG:2100` (Greek Grid GGRS87), and `EPSG:4326` (WGS 84 lon/lat). Running `make gpkg` writes the canon layers and camera stations to a QGIS-ready GeoPackage (`work/portolago_canon.gpkg`) and GeoJSON.

---

## 5. How the desks work together

Three AI desks and one Mac M5 render machine work through Git branches so nobody overwrites another desk's files:

| Branch / host | Role | Owned paths |
| --- | --- | --- |
| `claude/eloquent-lamport-3ip2o5` | **Builder (Claude)** | Briefs (`film/site/review/briefs/`), merges, canon seals, shared integration, `research/catalogue/builder.csv`. |
| `codex/review` (Mac M5) | **Codex** | Building & judging, `film/site/review/findings.md`, `survey/`, `research/catalogue/codex.csv`, Unreal pilot (`PortolagoUE`). |
| `antigravity/evidence` | **Antigravity** | Building & judging, evidence ledger (`film/site/review/evidence/`), `research/catalogue/antigravity.csv`, `research/dossiers/`, prose & trilingual text, `pipeline/engine/`, `tests/`. |
| Mac M5 local (`out/`, `town/`) | **Renderer (Claude on M5)** | Heavy Cycles renders under `gpu_queue.py`; never pushes to Git. |

Whoever builds a building or leads a dossier, the other desk judges it blind on plain prints before opening any peer notes. Commit order can be checked with `python3 pipeline/engine/coordination.py verify-blind`, and a compact cross-branch snapshot can be generated at any time with `make board`.
