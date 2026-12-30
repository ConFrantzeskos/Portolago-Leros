# The Engine (`pipeline/engine`): What to Use, and When

Built by Antigravity at the owner's request ([full report](../../film/site/review/evidence/engine-best-practice-antigravity.md)), read line by line, mended, and merged by the builder on 29 December 2026 (`1406396`–`fa50f8b`). The canon, the workbench, and the standards stay what they were — these deterministic, library-backed tools serve them.

See [ARCHITECTURE.md](../../ARCHITECTURE.md) for how this suite connects to `pipeline/vision/`, `research/`, and the six-layer canon model.

---

## Quick Reference

| When | Command | What it tells you, and what it doesn't |
| --- | --- | --- |
| Before every push | `make check`, or once `make hook` | Tables, settings, catalogue, home-folder paths, pictures in the wrong place. Private names are checked only where the gitignored list lies in `work/private-words.txt` (or `$PORTOLAGO_PRIVATE_WORDS`); it warns clearly when the list is absent. |
| After a change to code | `make test BPY_PYTHON=…` with a Python that has `.[analysis,dev]` | Ten deterministic tests with planted faults (`tests/test_engine_suite.py`). |
| Finding a photographer | `python3 pipeline/engine/photogrammetry.py fit ties.json [--distortion]` | The same answer as `bench.py fit`, plus Brown-Conrady `k1`/`k2` lens bend, `±1σ` margins for every figure, RANSAC outlier flags, and leave-one-out leverage (`loo_cam_shift_m`). **It drops no tie.** Look at the print again and decide. |
| From a pixel to the ground | `python3 pipeline/engine/photogrammetry.py ray <camera> x y z` | `reading_error_m` is pixel-reading uncertainty alone; the camera's own pose margin comes on top. |
| Before a town or shell goes to the judge | `python3 pipeline/engine/mesh_audit.py blend <file> [--prefix name] [--ground pattern]` | Feet in the air with loose points, broken meshes, thin sheets (UE 5.8+ backface/ray leaks), and albedos `> 0.80`. ~20 s for 2,256 objects. Checks whether another piece carries the foot (`stands_on_another_piece_count`); pieces `≥ 1 m` up are listed (`aloft_not_judged`) and not misflagged. If it says `NO GROUND IN THIS FILE`, no foot was checked. **It takes nobody's look away.** |
| Stray coordinate burndown | `python3 pipeline/engine/mesh_audit.py strays` | Structured count of legacy hardcoded coordinates across `pipeline/vision/`. |
| Before searching the web | `python3 research/index.py query "words" [--kind photograph]` | Searches all three desks (`1,721` rows) and all 24 dossiers in ~4 ms (auto-rebuilds `work/research.db` when any table changes). `catalogue.py find` still works. |
| On the M5, for anything using the GPU | `python3 pipeline/engine/gpu_queue.py run --owner unreal --job "…" -- <cmd>`; `gpu_queue.py status` | One shared kernel `fcntl.flock` lock across clones and Unreal (`../work/gpu.lock` on the render Mac, or `$PORTOLAGO_GPU_LOCK`). Killing a wrapper keeps the lock held while the child process runs. Blender's queue takes it picture by picture via `gpu_queue.turn()`. |
| Several houses together, without the full town | `python3 pipeline/engine/scene_graph.py build customs cinema --out work/modular` | Linked `.blend` houses (`~86 KB` vs `1.9 GB` monolith) and an OpenUSD `.usda` stage with `canon.version()` + SHA-256 caching. `out_of_date_in_town` names houses built from older code. The Mercato still comes from `town.py` alone. |
| For somebody with QGIS / GIS | `make gpkg` (or `pipeline/engine/gis.py export` / `transform`) | Exports canon Layers 1–4 and 32 solved cameras as an OGC GeoPackage (`EPSG:32635`), WGS 84 GeoJSON (`EPSG:4326`), and transforms to/from GGRS87 (`EPSG:2100`). |
| Who has pushed, who came first | `python3 pipeline/engine/coordination.py board` / `watch` / `verify-blind` / `rotate` | Compact `~2 KB` `work/board.json`, zero-token `git ls-remote` watcher, lossless newest-first log rotator, and Git-ancestry `verify-blind` (shows commit order; cannot prove a judge saw nothing). |

---

## Installation

All dependency groups are defined in [`pyproject.toml`](../../pyproject.toml):

```bash
# Core verification, photogrammetry, GIS, mesh-linting, and pytest (Python 3.11–3.13)
uv venv .venv && source .venv/bin/activate
uv pip install -e ".[analysis,dev]"

# Headless Blender 4.5.18 LTS environment (strictly Python 3.11 + NumPy 1.26.4 ABI)
uv venv .venv-bpy --python 3.11 && source .venv-bpy/bin/activate
uv pip install -e ".[vision-bpy,dev]"

# Optional multi-view Structure-from-Motion (COLMAP)
uv pip install -e ".[sfm]"
```

Run checks and tests anytime with:

```bash
make check                                      # Zero-dependency stdlib gate
make canon                                      # 53 planted-fault canon checks
make test BPY_PYTHON=.venv/bin/python           # 10 planted-fault engine tests
ruff check pipeline/engine scripts/check_repo.py research/index.py tests
```

---

## Modules & Backing Libraries

| Module | Purpose | Backing Libraries |
| --- | --- | --- |
| [`photogrammetry.py`](photogrammetry.py) | `solvePnPRansac`, Brown-Conrady `k1`/`k2` distortion, EXIF focal auto-prior, Jacobian `±1σ` covariance, leave-one-out leverage, `cornerSubPix`, `ray_to_z`, multi-view triangulation, Umeyama Sim(3), optional `pycolmap` SfM | OpenCV (`cv2`), SciPy, NumPy, Pillow |
| [`mesh_audit.py`](mesh_audit.py) | BVH / `trimesh` ground-contact & carried-foot check, topology & UE 5.8+ thin-sheet audit, `> 0.80` albedo check, stray-coordinate burndown | Blender `bpy` / `mathutils.bvhtree`, `trimesh` |
| [`scene_graph.py`](scene_graph.py) | Content-addressed per-building `.blend` cache + linked scene + OpenUSD (`.usd`/`.usda`) stage | Blender `bpy`, `hashlib`, `pipeline.vision.canon` |
| [`gis.py`](gis.py) | Bidirectional transforms (`Portolago local ↔ EPSG:32635 ↔ EPSG:2100 ↔ EPSG:4326`) & pure-Python OGC GeoPackage / GeoJSON export | `pyproj`, `sqlite3`, `struct` |
| [`coordination.py`](coordination.py) | `work/board.json`, Git `verify-blind`, lossless log `rotate` / `rotate-plan`, zero-token `watch` | Python stdlib, `git` |
| [`gpu_queue.py`](gpu_queue.py) | Shared OS `fcntl.flock` GPU mutual-exclusion lock (`run`, `status`, `turn()`) & LPT render `shard` planner | Python `fcntl`, `subprocess`, `json` |

---

## What the Builder's Line-by-Line Audit Found and Mended (`1406396`–`20491f8`)

Ten of ten tests passed on Antigravity's machine, while the first run on GitHub Actions failed in both halves. These nine issues were mended during merge and each has a test unless noted:

1. The package couldn't be installed from a fresh copy (`[tool.setuptools] packages = []` fixed), so GitHub CI had never reached the tests.
2. The privacy checker printed matched text into a public log; it now prints only file and line number, reading private terms from gitignored `work/private-words.txt`.
3. Each clone had its own GPU lock so Blender and Unreal would not meet at it; on the render Mac it now sits in the parent folder (`../work/gpu.lock`, Codex's rule), and the child process inherits the file descriptor so killing the wrapper does not prematurely free the chip.
4. On a real town of 2,256 objects, `mesh_audit.py` originally missed a house 1.5 m up, ignored a wall with `"garden"` in its name, treated a Market `"street"` column as ground, and flagged 151 interior/upper objects; it now checks whether another piece carries the foot, leaving six real leads by the villas and customs house (verified on a planted Blender scene).
5. `verify-blind` previously returned "Blind, proven" for a nonexistent filename.
6. A cached building in `scene_graph.py` stayed stale when one of its imported helper modules changed.
7. `research/index.py` served stale results after CSV updates and broke FTS5 syntax on `dell'albergo`, `sea-wall`, and `O0616/X0016`; it now auto-rebuilds on mtime change and safely escapes queries.
8. Initial focal-length guesses could trigger false RANSAC suspicion on good ties, and non-square scan aspect ratios were dropped (mended; no separate test yet).
9. `coordination.py` now includes an executable `rotate` command alongside `rotate-plan`.
