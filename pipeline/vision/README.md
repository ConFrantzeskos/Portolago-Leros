# How the 1938 Town and Pictures Are Made (`pipeline/vision`)

Each Italian building of Portolago has its own Python module here and builds the structure in Blender 4.5 LTS directly from the surveyed canon (`canon/*.toml`) and the drawings, plans, and photographs named at its head. What rests on a drawing and what is inferred is stated explicitly in the same place.

Before editing or building anything here, read [`standards/README.md`](standards/README.md), [`PLAN.md`](../../PLAN.md), and [`ARCHITECTURE.md`](../../ARCHITECTURE.md).

---

## Core Modules

| File / Directory | What it does |
| --- | --- |
| `standards/` | **Read [`standards/README.md`](standards/README.md) before anything else.** Fixed rules on verification (`verified.md`), the six-layer order (`layers.md`), shell construction (`shell.md`), land, streets, buildings, lighting, materials, camera, nature, and rooms |
| `canon.py`, `canon/` | The single source of truth (`land.toml`, `edge.toml`, `streets.toml`, `places.toml`, `buildings.toml`) read by every builder, plus `canon.version()` and 53 planted-fault integrity tests |
| `school.py`, `cinema.py`, `hotel.py`, `townhall.py`, `church.py`, `customs.py`, `barracks.py`, `hospital.py`, `regina.py`, `gonia.py`, `villas.py`, `palazzine.py`, `workers.py`, `querini.py`, `mercato.py`, `scuola.py`, `incis.py` | The standing buildings of Portolago, each built in its surveyed 1938 state |
| `regina34.py` | The first design for the Caserma Regina, which was set aside; built standalone and not placed in the town |
| `unbuilt.py` | The Casa del Balilla, the officers' club with its paper extension, the unbuilt ginnasio, and the airmen's buildings |
| `bench.py`, `proof.py`, `trial.py`, `adjust.py`, `survey.py`, `ruler.py` | Single-building proof bench (`bench.py`), side-by-side archival camera matching (`proof.py`, `adjust.py`), photogrammetric trials (`trial.py`), and metric survey checks |
| `kit.py` | Walls, openings, stairs, roofs, parapets, and joinery shared across all building modules |
| `materials.py`, `gum.py`, `fetch.py`, `quilt.py`, `skins.py`, `ashlar.py`, `maiolica.py` | Lime render, stone, brick, glass, tiles, and ground; eucalyptus bark/foliage; CC0 scan fetcher with licences; wide masonry sheets assembled from small scans |
| `shore.py`, `streets.py`, `paving.py`, `hills.py`, `terraces.py`, `stones.py`, `drill.py` | Sea wall and riprap (`shore.py`, `stones.py`), kerbs and carriageways (`streets.py`, `paving.py`), hills and terraces, and the 1935 sailors' barracks parade ground (`drill.py`) |
| `light.py`, `lightcheck.py`, `veil.py` | Solar position and sky at 37.13° N (`light.py`), tonal calibration against real photographs of the same hour (`lightcheck.py`), and atmospheric haze (`veil.py`) |
| `phrygana.py`, `mastic.py`, `cypress.py`, `olive.py`, `palm.py`, `tamarisk.py`, `turf.py`, `litter.py` | Botanical fidelity: hills' thorny burnet, thyme, spiny spurge, and mastic built leaf by leaf; cypress, olive, palm, tamarisk, turf, and wind-trapped kerb leaves |
| `dress.py`, `arredi.py`, `rooms.py`, `shops.py`, `fronts.py`, `labels.py`, `wardrobe.py`, `sets.py`, `ruin.py` | Town dressed for April 1938, room furniture (`arredi.py`, `rooms.py`), shopfronts and flat-ink labels (`shops.py`, `labels.py`), draped cloth (`wardrobe.py`), market-ring sets (`sets.py`), and the bombed seaward wing of the Town Hall (`ruin.py`) |
| `farshore.py`, `ships.py`, `boats.py` | Seaplane harbour of Lepida and submarine base of San Giorgio across the bay (visibility gated by year), plus period vessels |
| `town.py` | Places every building, the market, quay, streets, hills, and planting in their surveyed coordinates |
| `moves.py`, `shoot.py`, `farm.py`, `reel.py`, `develop.py`, `plates.py`, `overlay.py` | Camera moves (`moves.py`), keyframe + depth rendering (`shoot.py`), single-machine render farm (`farm.py`; see [`SECOND_MACHINE.md`](SECOND_MACHINE.md)), frame interpolation (`reel.py`), photographic metering/printing (`develop.py`), clean plates (`plates.py`), and depth-aware compositing (`overlay.py`) |
| `alive/` | Moving details lit by the town's own sky: marsh reeds, flying boat, period cars, and flags |
| `raidplan.py`, `raid.py`, `plume.py`, `cloudlight.py`, `layers.py`, `volumes.py`, `destroyers.py`, `bombers.py`, `smoke.py` | The 26 September 1943 air raid: clock, cameras, ships, aircraft, fluid smoke/water, depth-layered cloud lighting, and slow volumetric reference (`volumes.py`); audio lives in `film/short/raidsound.py` |
| `REALISM.md`, `FREE_WALK.md`, `rounds.md`, `SECOND_MACHINE.md` | Visual realism standard, real-time Unreal Engine 5.8+ walk notes (`FREE_WALK.md`), round log, and Mac render-node setup |

---

## Companion Engineering Suite (`pipeline/engine`)

Deterministic verification, camera calibration, modular scene linking, GIS export, and render-queue locking live in [`pipeline/engine/`](../engine/README.md):

- **Photogrammetry:** `pipeline/engine/photogrammetry.py` (OpenCV `solvePnPRansac`, radial distortion `k1`/`k2`, `±1σ` covariance, leave-one-out leverage, multi-view triangulation).
- **3D mesh & material auditing:** `pipeline/engine/mesh_audit.py` (BVH/`trimesh` ground contact, UE 5.8+ one-sided wall check, `> 0.80` albedo guard, stray burndown).
- **Modular linked `.blend` & OpenUSD:** `pipeline/engine/scene_graph.py` (`canon.version()` + SHA-256 incremental caching; `86 KB` linked assemblies + `.usd`/`.usda` export).
- **QGIS export:** `pipeline/engine/gis.py` (exports `canon/*.toml` to GeoPackage + GeoJSON across `EPSG:32635`, `EPSG:2100` GGRS87, and `EPSG:4326`).
- **Crash-safe GPU lock:** `pipeline/engine/gpu_queue.py` (`fcntl.flock` mutual exclusion + LPT shard planner for Mac M5 Max / render nodes).

---

## From Nothing to a Film

```bash
# 1. Verify canon integrity first (53 planted-fault checks)
python3 pipeline/vision/canon.py

# 2. Fetch CC0 material scans and assets into work/
python3 pipeline/vision/fetch.py work/vision/assets

# 3. Build draped cloth / wardrobe assets
"$BLENDER" -b --python-exit-code 1 -P pipeline/vision/wardrobe.py -- work/wardrobe.blend

# 4. Assemble the town (monolithic) OR build modular linked/USD scene via pipeline/engine/scene_graph.py
"$BLENDER" -b --python-exit-code 1 -P pipeline/vision/town.py -- work/town.blend

# 5. Render key pictures and depth passes
"$BLENDER" -b work/town.blend --python-exit-code 1 -P pipeline/vision/shoot.py -- jobs.txt work/out

# 6. Interpolate frames between keyframes
python3 pipeline/vision/reel.py work/out/shots.json work/out
```

`film/short/` cuts the clips together with titles and sound, and `film/site/` holds the companion story and review pages.

A full town render uses roughly 13 GB of memory; a keyframe takes ~2 minutes on four CPU cores or ~30 seconds on Apple Silicon GPU.
