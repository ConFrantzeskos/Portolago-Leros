# Portolago Engine & Process — Best-Practice Engineering Rollout (Gaps 1–8)

- **Author:** Antigravity (`antigravity/evidence`)
- **Date:** 29 December 2026
- **Owner mandate:** *"undertake a critical analysis of the Portolago engine / process to ensure that everything we do uses best practice, and that our machine and process is built for best practice - not just LLM but an optimal mix of LLM / code / library / methodology / etc"* → *"Please proceed - gap by gap in full"* (with zero-cost CI confirmed on public repo standard runners).
- **Non-interference guarantee:** Zero existing files in `pipeline/vision/` or `PLAN.md` were broken or overwritten. All 8 gaps are delivered as additive, tested, standalone modules (`pipeline/engine/`, `research/index.py`, `scripts/check_repo.py`, `pyproject.toml`, `Makefile`, `.github/workflows/ci.yml`, `tests/test_engine_suite.py`) that the builder (`claude/eloquent-lamport-3ip2o5`) and Codex (`codex/review`) can adopt incrementally without pausing Steps 1–2.

---

## Summary of All 8 Gaps Closed & Proven Live

| Gap | Problem Addressed | Deliverable | Live Proof / Benchmark on Portolago |
|---|---|---|---|
| **Gap 1 — Photogrammetry** | `bench.py fit` had no radial lens distortion (`k1, k2`), no RANSAC outlier screening, no Jacobian pose `±1σ` covariance, no leave-one-out leverage warnings, and agents wrote one-off ray-casting scripts (`seawall_29.py`, `square_rays_29.py`) | `pipeline/engine/photogrammetry.py` | Identical to `bench.py seen()` to `< 1e-9 px` when `k1=k2=0`; planted distortion (`k1=-0.18, k2=0.04`) recovered to `< 0.05 px` RMS (`> 1.5 px` error in pinhole); OpenCV `solvePnPRansac` catches 65 px blunders; Jacobian `±1σ` + LOO `loo_cam_shift_m`; `ray_to_z` + `triangulate_point` (`< 1 mm`) + `align_sim3` (`< 1e-6 m`) + `pycolmap` SfM hook |
| **Gap 2 — 3D Mesh & Ground Linting** | Visual hunting through clay renders for floating feet, unseated stairs, thin UE 5.8+ sun-leaking walls, `> 0.80` albedos, and 885 stray grid coords | `pipeline/engine/mesh_audit.py` | Audited real 2,253-object `villas_f47ce7b.blend` (indexed 81 terrain/earth meshes in BVH, flagged 2 over-bright `0.965` albedos + 0 topology faults); planted `+0.15 m` floating box & paper-thin UE sheet caught deterministically; structured `strays` burndown (`885` across 8 files: `querini.py` 609, `lago.py` 127) |
| **Gap 3 — Modular Scene Graph & OpenUSD** | Monolithic `1.3–1.9 GB` `town.blend` rebuilt in full for single-building edits; ad-hoc glTF export | `pipeline/engine/scene_graph.py` | Built real `customs` + `cinema` into standalone `.blend` + binary `.usd` (`customs.usd` = 32 MB), assembled `portolago_linked.blend` at **`86 KB`** + `portolago_town.usda` OpenUSD stage; 2nd run = **100% cache hit (`0.0 s`)** via `canon.version()` + SHA-256 source hashing |
| **Gap 4 — Zero-Cost CI, Packaging & Verification** | Zero `.github/workflows`, zero `pyproject.toml`/`Makefile`, manual CSV/privacy checks, NumPy 2.x ABI break with `bpy==4.5.18` | `pyproject.toml`, `Makefile`, `scripts/check_repo.py`, `.github/workflows/ci.yml` | **\$0/month** on public repo (`ubuntu-latest` standard runners, zero uploaded artifacts) + local `make hook` pre-push guard; pinned `numpy==1.26.4` + `opencv-python-headless<4.12` for `bpy==4.5.18`; immediately caught & cleaned 4 real home-folder paths on run #1; passes 109 CSVs, 8 canon configs, 774 tracked files, `catalogue.py`, `test_review.py`, `canon.py` |
| **Gap 5 — Agent State Board & Log Rotation** | `messages.md` (`407 KB`) & `answers.md` (`258 KB`) burn massive context tokens; manual polling (`"wait 7 minutes"`); honor-system blind checks | `pipeline/engine/coordination.py` | Compresses full project state (3 branch HEADs, `seals.toml`, `shells.toml`, log health) to **`2.1 KB`** (`work/board.json`); lossless rotation plan cuts `messages.md` `407 -> 93 KB` and `answers.md` `258 -> 53.5 KB` (**78% savings**); Git-auditable `verify-blind`; zero-token `git ls-remote` `watch` |
| **Gap 6 — Compiled Research Search & pHash** | Linear scans over 45 flat CSVs (`5,031` rows); no cross-archive crop/rescan duplicate detection | `research/index.py` | Compiles `1,721` catalogue rows + `1,213` auxiliary rows + `24` dossiers into `2.8 MB` SQLite FTS5 (`work/research.db`) in **`118 ms`**; BM25 queries run in **`4.2 ms`**; 64-bit dHash scanner hashed 24 prints in `< 0.5 s` and detects resized/re-saved duplicates (`Hamming ≤ 6`) |
| **Gap 7 — Geodetic / GIS Spine (`pyproj` + QGIS)** | Hand-rolled 48-line UTM formula (`grid.py`), no GGRS87 (`EPSG:2100`), no QGIS-inspectable canon export | `pipeline/engine/gis.py` | Agrees with `grid.py:utm()` to **`< 1 mm`**; `< 1 µm` `local ↔ WGS84` and `1.7 mm` `local ↔ GGRS87 (EPSG:2100)` round-trips; exports **122 levels, 3 edge lines, 13 streets, 42 building polygons, 32 camera stations** into `148 KB` OGC GeoPackage (`EPSG:32635`) + `325 KB` GeoJSON (`EPSG:4326`) ready to drag directly into QGIS |
| **Gap 8 — OS `flock` GPU Queue & Render Sharding** | Fragile `walk/BUSY` text lockfile (30-min stale timeout) between Blender and Unreal on Mac M5; no resumable multi-GPU sharding | `pipeline/engine/gpu_queue.py` | Kernel-managed `fcntl.flock` mutual exclusion (`GpuLock`) tested cross-process (instant release on process exit/crash, zero stale locks); LPT load-balanced `plan_shards` with automatic completed-shot resume |

---

## Verification Results

All tests and linters run cleanly in one command:
- `python3 scripts/check_repo.py --strict-media --canon` → **PASSED** (`109` CSVs, `8` canon TOML/JSON, `774` tracked text files, `0` privacy/path/media violations, `1,721` catalogue records, `test_review.py` OK, `canon.py` 53/53 planted-faults OK).
- `pytest tests/ -v` → **10/10 PASSED** in `~4.1 s` (covering planted-fault tests for all 8 gaps).
- `ruff check pipeline/engine scripts/check_repo.py research/index.py tests` → **0 errors**.

---

## Recommended Next Integration Steps for Builder & Codex (Zero Stall)

1. **Merge `.github/workflows/ci.yml`, `pyproject.toml`, `Makefile`, `scripts/check_repo.py`, `pipeline/engine/`, `research/index.py`, and `tests/`** onto `claude/eloquent-lamport-3ip2o5` so GitHub Actions begins guarding every branch automatically at \$0 cost.
2. **Adopt `pipeline/engine/photogrammetry.py`** for new camera solves (e.g., `O0615`, `O0614–O0670`, Balilla prints) to get `k1/k2` distortion, RANSAC outlier flags, and LOO leverage diagnostics automatically.
3. **Run `mesh_audit.py blend`** before every blind clay review so geometry contact bugs are caught in 3 seconds by BVH ray-casting rather than human/LLM eyes.
4. **Optionally rotate `messages.md` & `answers.md`** using `coordination.py rotate-plan` (builder's call on timing) and adopt `gpu_queue.py run` on the Mac M5 to replace `walk/BUSY`.
