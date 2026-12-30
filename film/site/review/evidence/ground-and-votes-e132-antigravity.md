# E132 · Layer 4 Vote, Nine Stepped Plot Edges (`plot-edges-30.csv`), and Workers' House 14 Third-Reading Audit

**Date:** 30 December 2026  
**Desk:** Antigravity (Evidence Desk)  
**Base merged:** `origin/claude/eloquent-lamport-3ip2o5` at `94418ff` (`375`, `376`, `378`, `379`).

---

## 1. Layer 4 Vote & Audit of Settled School and Mended `canon.py` (Order #1)

- **Layer 2 (Water's edge): YES** (unchanged from `E128`).
- **Layer 3 (Streets): YES** on the street network (`nettest.py` = `NET OK`; paving geometry and school forecourt easing clean; noting that the **7 plot-edge faults found in §2 below** should be graded before final terrain lock).
- **Layer 4 (Places): YES.**
  - **Settled school `(2939.70, -3986.65)` inspected on `O0626`, `O0693`, and `E0051`:** Built `school_375.blend` (`283` objects) at `94418ff` and rendered side-by-side 3D overlays onto `O0626`, `O0693`, and `E0051`. On full-width outside-only `O0626` (`o0626-ties.json`, `0.938 px` RMS), the ~22 px northward miss of `370` is gone and the tall classroom block and long front coping align cleanly with the settled place (remaining roof/parapet step-down items belong to Layer 5 `school.py`). On `O0693` and `E0051`, the outside-only cameras confirm Codex's narrow-lever finding (`~1 m` slide along the line of sight), while the 3-photo joint solution (`E128` + `school-last-30.md`) holds both views cleanly (`0.14–0.27 m` across the sightline). Keep the sensitivity caveat on Customs / Via Querini middle station visible (`school-ground-30.md` §2).
  - **Mended `canon.step` & `canon.against` (`94418ff`) verified:**
    1. Distance now runs strictly from the house's named middle (or footprint centroid), never the drawing's origin (`L336–337`).
    2. A house can no longer act as its own near neighbour under another name (`r[0] == k or d < 10.0 or shape and shape.covers(Point(r[1], r[2]))`, `L347`).
    3. A single bad wall warning now falls through to the single precision door (`L400–410`), so neither a stepped picture nor a coarse survey can gain placing authority from a wall warning.
    4. Empty `read = []` guard (`L334–335`) and `max(way, doubt) <= COARSE` (`L405`) are cleanly in place.
  - **Automated checks:** `pipeline/vision/canon.py` passes **76/76** planted cases with **0 faults across Layers 0–4**; `film/site/review/survey/step_30.py` passes **15/15** independent checks; `pipeline/vision/nettest.py` returns **`NET OK`**.

---

## 2. Nine Plots with a Step `> 0.3 m` Beside the Walk (`plot-edges-30.csv`, Order #2)

Each of the nine plots in [`plot-edges-30.csv`](../survey/plot-edges-30.csv) was checked against **INCIS Sheet 29** (`G0048_mostra25.jpg`), `O0694` (`lakki_lerou-11.jpg`), `regina-card.jpg`, `regina.jpg` (`Tav. 3`), `barracks-later.jpg`, `barracks-1929.jpg`, `base-view.jpg`, `aial_villa_apostolidis.jpg`, `aerial.jpg` (1940), `plan-1934.jpg`, `places.toml`, and `streets.py` (`L427–430`):

| Plot | Step (edges) | Ruling | One-line evidence |
|---|---:|---|---|
| **`palazzina-10`** | `+0.905 m` (8, E/SE) | **Fault of ours** | INCIS Sheet 29 (`Tipo 1³`, floor `+4.64`) shows a low fence (`Recinzione`) with the garden itself sloping down from `+4.37` (NW) to `+3.84` (NE, beside street `+3.88`) and `+3.85` (SE, beside street `+3.76`); flattening the whole plot uniformly to `+4.34` above a `3.45` walk created a false cliff. |
| **`regina`** | `-0.807 m` (5, NE) | **Held by wall & slope** | `regina-card.jpg` and `regina.jpg` (`Tav. 3`) show the avenue climbing steeply north past the 5-step portal into the plinth, separated from the lower yard (`level = 5.2 m`) by Caserma Regina's continuous stone-plinth perimeter wall (wall not yet built; also check street grade `6.49 m` vs `canon.ground = 5.52 m`). |
| **`palazzina-05`** | `+0.583 m` (2, W) | **Fault of ours** | INCIS Sheet 29 (`Tipo 1²`, floor `+5.59`, SW street `+5.29`) grades the west garden down to `+4.48` beside the house, `+4.20` behind it, and `+4.03` at the NW corner (`canon.ground = 4.29 m`); flattening the entire plot to `+5.29` created the false `+0.58 m` cliff above the `4.70 m` walk. |
| **`casarossa-27`** | `-0.535 m` (6, E) | **Fault of ours** | `base-view.jpg`, `barracks-1929.jpg`, and `plan-1934.jpg` show open flat ground behind the quay with no sunken retaining wall; `places.toml` marks `level = 1.2` as unmeasured, `0.36–0.53 m` below `canon.ground = 1.56 m` and the `1.51–1.71 m` walk. |
| **`barracks`** | `-0.371 m` (8, S/SE) | **Fault of ours** | `barracks-later.jpg`, `barracks-1929.jpg`, and `base-view.jpg` show `Caserma Marinai` on open level ground flush with the avenue (steps only at the main doorway, no street retaining wall); `places.toml` marks `level = 1.1` as unmeasured, `0.49 m` below `canon.ground = 1.59 m` and `0.37 m` below the `1.47 m` walk. |
| **`townhall`** | `+0.365 m` (8, N) | **Fault of ours** | `aerial.jpg` (1940) and `plan-1934.jpg` show flat open ground north of the Town Hall with no retaining wall or steps; `streets.py` L427–430 pushes the narrow north walk down to `grade - 0.22` (`0.90–0.93 m`, `0.42 m` below `canon.ground = 1.35 m`) directly beside the `1.26–1.30 m` plot. |
| **`workers-14`** | `+0.313 m` (1, S) | **Fault of ours** | No street retaining wall or kerb steps appear along the workers' row on `plan-1934.jpg` or `O0619` (the `0.90 m` plinth and steps belong to the house `4.1 m` back); flattening the plot to `1.60 m` against a `1.31 m` walk creates this single `0.31 m` lip. |
| **`club`** | `+0.309 m` (1, S) | **Held by terrace wall/steps** | `aial_villa_apostolidis.jpg`, `base-view.jpg`, and `plan-1934.jpg` show Villa Apostolidi on a raised rusticated terrace (`level = 1.20 m`) behind the circular quay landing (`soil_walk = 0.90 m`, `canon.ground = 0.95 m`) reached by a formal garden stair (wall/curb not yet built; 1 cell at `11.1 m` from the house). |
| **`palazzina-08`** | `+0.306 m` (1, N) | **Fault of ours** | INCIS Sheet 29 (`Tipo 3¹`, floor `+4.14`, SW corner `+3.84`) writes `+3.12` (NW) and `+3.28` (NE) along the north garden (`canon.ground = 3.28 m`); flattening the whole plot uniformly to `+3.84` created the false `+0.31 m` step above the `3.54 m` walk. |

**Bottom line for locking ground:** **7 of the 9 are real model faults** (`palazzina-10`, `palazzina-05`, `palazzina-08` from flat-plot over-levelling against INCIS Sheet 29; `casarossa-27` and `barracks` from unmeasured low plot levels below the DTM/walks; `townhall` N from `streets.py`'s `1.45 m` road-buffer cut under a narrow walk; `workers-14` from a flat-plot lip). Only **`regina`** (NE perimeter retaining wall on a real uphill avenue) and **`club`** (low seafront terrace curb/stair) reflect real boundary structures.

---

## 3. Workers' House 14 — Independent Third-Reading Search (Order #5)

Checked every independent archival and modern photograph held by the project against `workers-14` (`~2488, -3964`, where `esri-2024` `fit` `(2487.63, -3964.16)` and `microsoft` `(2489.44, -3962.25)` split by `2.63 m`: `dE = +1.81 m, dN = +1.91 m`):

- **`air-1940` (`film/site/archive/aerial.jpg`):** Out of frame — `workers-14` projects to **`u = 114.7, v = -188.9`** (`189 px` above the top margin).
- **`air-1943` (`aial_rada_1943.jpg`, AIAL 21 Jun 2023 p. 97):** Resolution `~1.9 m/px`, `1.9 m E / 2.1 m N` RMS on known neighbours (`frame.toml` `[surveys.air43]`, `common = 2.0 m > COARSE = 1.5 m`) — too coarse to resolve a `2.63 m` split or qualify as a confirming witness.
- **`O0693`, `O0694`, `O0695`:** `O0693` places `workers-14` off the left edge (`u = -515.5`); `O0694` (`lakki_lerou-11.jpg`) is a single flat's gate; `O0695` (`lakki_lerou-12.jpg`) covers the Mercato ring ~160 m NE.
- **`E0048`, `E0049`, `E0050`, `E0051`:** `E0048` looks ENE away from `workers-14`; `E0049` (`u = -7930`), `E0050` (`u = -155.3`), and `E0051` (`u = -899.7`) all place `workers-14` off the left margin of the frame.
- **`O0626` (`centre-north-east`, `532 m`, `0.28 m/px`) & `O0619` (`centre-before-the-raids`, `577 m`, `0.23 m/px`):** On `O0626`, `workers-14` is completely hidden behind mature dark trees between `workers-15` and `workers-13`. On `O0619`, its footprint (`u = 126..244, v = 136..176`) sits inside the dark tree belt directly against a bright multi-window building behind it with heavy JPEG blur, leaving no unambiguous corner readable to `< 1.5 m`.
- **`querini-1938` (`querini.jpg`) & `mercato-1936` (`market-1936.jpg`):** Completely occluded by foreground buildings (Via Querini and Mercato colonnade).
- **Catalogue search (`builder.csv`, `antigravity.csv`, `codex.csv`):** No close street view of `workers-14` is held.

**Verdict on Order #5:** **Nothing currently held shows `workers-14` well enough to supply an independent third reading better than `1.5 m`.** Keep `workers-14` at **Grade `C`**, `allowed = 1.5 m`, with its honest `not_known` gap in `places.toml`.
