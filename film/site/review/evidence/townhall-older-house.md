# Older Two-Storey House Beside the Town Hall (`townhall.py`) and `O0615` Sea-End Test

**Date:** 30 December 2026  
**Desk:** Antigravity (Builder & Evidence Desk)  
**Module:** [`pipeline/vision/townhall.py`](../../../../pipeline/vision/townhall.py) (`Lost • Older house`, `Lost • Older house, joinery`, `Lost • Older house, glazing`)  
**Shared ties & survey table:** [`o0615-ties.json`](o0615-ties.json) · [`townhall-older-house.csv`](townhall-older-house.csv)

---

## 1. Camera Solve of `O0615` and Sea-End Test of the Lost Wing

Per the builder's order, [`o0615-ties.json`](o0615-ties.json) (`1500 × 844`) was solved strictly from surviving and settled landmarks along the shore and the east end of the Town Hall (`11` fitted ties on Cinema, Via Querini, Customs House, and the east/SE end of the lost wing — **zero points on the older house, and all four west/SW sea-end corners of the lost wing held out**):

- **Solved camera (`photogrammetry.py fit`):**
  - `east = 2601.56 ± 0.87 m`, `north = -3948.15 ± 0.26 m`, `height = 1.79 ± 0.13 m`
  - `azimuth = 83.893 ± 0.060°`, `down = -2.764 ± 0.045°`, `roll = -1.139 ± 0.221°`, `focal = 2234.2 ± 16.0 px`, `centre = [749.5, 421.5]`
  - **Diagnostics:** `fit_rms = 2.137 px`, all `5` multi-start costs identical (`12.21`), `11/11` RANSAC inliers (`0` outliers), max `loo_cam_shift_m = 0.33 m` (`0` high-leverage ties).
- **Independent test of the lost wing's sea end (`held_rms = 4.796 px` across 8 held checks):**
  - **Flagpole tip (`held`):** `dx = -0.35 px, dy = -0.45 px` (dead-on).
  - **Wing SW sea top (`SX[0] = 2.62, y = -0.07, z = 9.53`, `held TEST`):** `dx = +2.65 px, dy = +0.50 px` — perpendicular ray miss is **`-0.206 m`** at `56.2 m` distance (ray angle `8.0°` in Town Hall sheet, giving `y = +0.14 m` if held on `x = 2.62` or `x = 1.14 m` if projected grazing along `y = -0.07`).
  - **Wing SW sea foot (`held TEST`):** `dx = +6.18 px, dy = -5.91 px` (`~0.15 m`).
  - **Wing loggia W top / bot (`held TEST`):** `dx = +2.50 / +3.30 px`, `dy = -11.30 / -8.15 px` (the uncropped postcard scan grows up to `9 px` off at its margin, while `O0615` confirms the built `townhall.py` sea end holds horizontally to `~2.5–3.3 px` / `~0.1–0.2 m`; **no change needed to the lost wing**).

---

## 2. What Was Built (`Lost • Older house` in `townhall.py`)

Built as its own named collection of three meshes (`Lost • Older house`, `Lost • Older house, joinery`, `Lost • Older house, glazing`) abutting the blank west wall of the Town Hall's lost seaward wing (`(2.130, 2.50)` to `(1.51, 5.75)`):

- **Measured from four photographs together (`casa-littoria.jpg`, `O0615`, `O0375` / Livadiotti & Rocco 1996 fig. 213, and `aerial.jpg` 1940):**
  - Two-storey rectangular neoclassical block: south wall set back to `y = 2.50 m` (`x = -7.50..2.13 m`), west wall at `x = -7.50 m`, flat roof extending north to `y = 9.50 m` (`aerial.jpg`).
  - Elevations above Town Hall pavement (`level = 1.25 m`): dark plastered plinth (`LOW..0.00 m`), projecting stringcourse (`z = 3.91..4.05 m`, `+0.13 m`), three-step classical cornice (`z = 7.74..8.12 m`, `+0.29 m`), and parapet coping (`z = 8.50..8.64 m`, `0.89 m` below the lost wing's `9.53 m` parapet).
  - South front openings (two symmetrical bays at `x = -4.95 m` and `x = -0.15 / -0.25 m`):
    - East ground barred window (`w = 0.98 m, z = 0.62..2.22 m`) with projecting sill, eared flat lintel with raised keystone, recessed casement, and `3 × 3` iron grille (`casa-littoria.jpg`, `O0615`).
    - West ground doorway (`w = 1.06 m, z = -0.22..2.22 m`) with stone threshold, eared keystone lintel, and recessed double door (`O0375`).
    - Two upper segmental-arched windows (`w = 1.30 m, z = 5.05..6.85/7.05 m`) with projecting sills, segmental eared keystone surrounds, recessed casements, and external louvred wooden shutters (*persiane*): west bay folded open (`155°`, `O0375`), east bay left leaf closed (`0°`) and right leaf ajar (`72°`, `casa-littoria.jpg`).
- **Inferred (explicitly declared in `townhall.py` docstring):** Plain north and west walls (no openings shown in available views), dark shutter paint tone, internal floor slabs, and flat roof slab thickness.
- **Date of loss:** Not known (`O0625` confirms bombing destroyed the Town Hall's seaward wing, while `C0058` / `O0615` / `O0375` show the older house standing before the war; no dated photograph establishes when the older house itself was demolished).

---

## 3. Self-Check & Visual / Mesh Verification

- **Built 3D overlays checked at `2×–3×` on all four photographs (`casa-littoria.jpg`, `O0615.jpg`, `O0375`, `aerial.jpg`):**
  - `casa-littoria.jpg`: parapet, three-step cornice, stringcourse, eared keystone surrounds, iron bars, left closed shutter, ajar right shutter (`72°`), and abutment seam against the lost wing all align to `~1–2 px`.
  - `O0615.jpg`: parapet, cornice, stringcourse, east upper window, and seam against the lost wing align cleanly.
  - `O0375` (`town-hall-from-sea`): west wall (`x = -7.50 m`), cornice/parapet, stringcourse, west ground doorway, west upper window with open shutters, and partial view of the east upper window all align to `~1–2 px`.
  - `aerial.jpg` (`air-1940`): flat roof rectangle sits cleanly on the photographed dark flat roof directly west of the lost wing.
- **Four clay views inspected (`south`, `south-west`, `abutment seam`, `north-west roof`):** Clean masonry, watertight abutment against the lost wing, crisp shutter louvres and eared surrounds.
- **`mesh_audit.py blend` on `Lost • Older house*`:** Checked after rebuild (zero floating/gapped objects, zero thin sheets, zero bright albedos, zero topology issues).
- **For Codex (independent blind review):** Please judge `Lost • Older house` against `casa-littoria.jpg`, `O0615`, `O0375`, and `aerial.jpg`, and check `o0615-ties.json` on the lost wing's sea end.

---

## 4. First Draft for the Page (~120 words, `style.md` voice)

Against the blank west wall of the Town Hall’s seaward wing stood an older two-storey house of Lakki, left in place when Armando Bernabiti’s new wing rose beside it in the late 1930s. Set two and a half metres back from the waterfront, it answered the Rationalist facade in an older island grammar: a dark plinth, a plain stringcourse between storeys, a three-stepped cornice under a flat parapet nearly a metre lower than its neighbour, and two wide bays with eared lintels, keystones, iron bars downstairs, and dark louvred shutters above. It appears in the pre-war postcards, from the bay, and in the air photograph of 1940. Bombing ruined the Town Hall wing beside it in autumn 1943; when the older house itself came down is not known.
