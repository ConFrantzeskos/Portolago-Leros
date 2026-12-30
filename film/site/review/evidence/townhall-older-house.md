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
  - South front openings (two symmetrical bays at `x = -4.95 m` and `x = -0.28 / -0.08 m`, refined at `4×` against `casa-littoria.jpg` and `O0615` in round 2):
    - East ground barred window (`w = 0.98 m, z = 0.62..2.30 m`) with projecting sill, wide eared flat lintel (`1.76 m` overall, `x = -1.15..+0.61 m`, ear bottoms `z = 2.03 m`, top `2.62 m`, raised keystone `2.73 m`), recessed casement, and `3 × 3` iron grille (`casa-littoria.jpg`, `O0615`).
    - West ground doorway (`w = 1.06 m, z = -0.22..2.30 m`) with stone threshold, matching `1.76 m` eared keystone lintel, and recessed double door (`O0375`).
    - Two upper segmental-arched windows (`w = 1.30 m, z = 4.98..6.89/7.16 m`) with wide `1.94 m` projecting stone sills (`z = 4.86..4.96 m`, overhanging `0.32 m` beyond each jamb), `1.90 m` segmental eared keystone surrounds (`z = 6.55..7.00/7.29 m`, keystone `7.36 m`), recessed timber casements up to `z = 6.89 m`, recessed segmental-arched glazed fanlights closing both heads (`z = 6.85..7.17 m`, `2`-pane central mullion inferred), and external dark louvred bi-folding wooden shutters (*persiane a libro*, `0.64 m` leaf closed, folding to a `0.35 m` double leaf flat inside the sill overhang `2 mm` outside the `0.055 m` surround ear): west bay both leaves folded open (`175°`, `O0375`), east bay left leaf closed (`0°`) and right leaf folded flat (`175°`) onto the right sill overhang (`casa-littoria.jpg`).
- **Inferred (explicitly declared in `townhall.py` docstring):** Plain north and west walls (no openings shown in available views), dark shutter paint tone, **upper segmental-arched fanlight glazing division** (solid arched timber frame + single central vertical mullion continuing the casement meeting stile, as the photographs do not determine the division of the glass), internal floor slabs, and flat roof slab thickness.
- **Date of loss:** Not known (`O0625` confirms bombing destroyed the Town Hall's seaward wing, while `C0058` / `O0615` / `O0375` show the older house standing before the war; no dated photograph establishes when the older house itself was demolished).

---

## 3. Second- & Third-Round `4×` Corner Audit, `O0375` Occlusion Check, and Mesh Verification

After Claude flagged the east bay on `casa-littoria.jpg` in round 1 (ground surround `70..147` vs `63..157`, ground head `525` vs `519`, upper sill `74..158` vs `71..173`), all four corners of each surround, sill, opening, and folded shutter were measured on `4×` 5-px gridded plain prints of `casa-littoria.jpg` and `O0615`, inverted onto the facade planes (`y = 2.50`, `2.445`, `2.38 m`), rebuilt, and re-projected. In round 3 (answering Codex `379`, [`older-house-30.md`](../survey/older-house-30.md)), both upper arched window heads (`z = 6.89..7.16 m`) were closed with recessed arched fanlight frames and glazing (`2`-pane central mullion inferred) and the `O0375` dark stroke at `x = 149..151` was checked geometrically:

| Photo & feature | `4×` observed `(u, v)` | Built model `(u, v)` | Delta `(du, dv)` |
|---|---:|---:|---:|
| **`casa-littoria.jpg`** · Ground opening L / R top | `(79.0, 519.0)` / `(132.0, 521.0)` | `(80.4, 518.6)` / `(132.2, 520.9)` | `(+1.4, -0.4)` / `(+0.2, -0.1)` |
| **`casa-littoria.jpg`** · Ground surround L / R top | `(63.0, 494.0)` / `(155.5, 499.0)` | `(62.3, 493.8)` / `(155.3, 499.1)` | `(-0.7, -0.2)` / `(-0.2, +0.1)` |
| **`casa-littoria.jpg`** · Ground surround L / R ear bottom | `(63.0, 536.0)` / `(154.0, 542.0)` | `(62.3, 537.6)` / `(155.4, 540.8)` | `(-0.7, +1.6)` / `(+1.4, -1.2)` |
| **`casa-littoria.jpg`** · Ground keystone L / R top | `(99.0, 488.0)` / `(115.0, 489.0)` | `(101.0, 488.0)` / `(116.8, 489.0)` | `(+2.0, 0.0)` / `(+1.8, 0.0)` |
| **`casa-littoria.jpg`** · Upper opening L spring / bot | `(82.5, 185.0)` / `(82.0, 323.0)` | `(82.3, 185.4)` / `(82.4, 323.4)` | `(-0.2, +0.4)` / `(+0.4, +0.4)` |
| **`casa-littoria.jpg`** · Upper opening crown / R jamb | `(118.0, 174.0)` / `(150.0, 198.0)` | `(116.6, 174.1)` / `(149.7, 200.7)` | `(-1.4, +0.1)` / `(-0.3, +2.7)` |
| **`casa-littoria.jpg`** · Upper sill L top / bot | `(71.0, 323.0)` / `(71.0, 329.0)` | `(71.1, 321.4)` / `(71.1, 328.7)` | `(+0.1, -1.6)` / `(+0.1, -0.3)` |
| **`casa-littoria.jpg`** · Upper sill R top / bot | `(172.0, 336.0)` / `(171.0, 343.0)` | `(172.0, 336.7)` / `(172.0, 343.6)` | `(0.0, +0.7)` / `(+1.0, +0.6)` |
| **`casa-littoria.jpg`** · Upper surround L top / ear bot | `(69.0, 173.0)` / `(69.0, 206.0)` | `(68.8, 173.1)` / `(68.8, 205.9)` | `(-0.2, +0.1)` / `(-0.2, -0.1)` |
| **`casa-littoria.jpg`** · Upper keystone L / R top | `(109.0, 158.0)` / `(128.0, 160.0)` | `(110.0, 157.1)` / `(128.6, 161.7)` | `(+1.0, -0.9)` / `(+0.6, +1.7)` |
| **`casa-littoria.jpg`** · Upper R folded shutter outer T / B | `(170.0, 195.0)` / `(171.0, 335.0)` | `(169.5, 195.2)` / `(169.9, 335.2)` | `(-0.5, +0.2)` / `(-1.1, +0.2)` |
| **`O0615.jpg`** · East upper L / R jamb | `(130.0, 276.0)` / `(141.0, 283.0)` | `(129.0, 277.1)` / `(139.5, 283.1)` | `(-1.0, +1.1)` / `(-1.5, +0.1)` |
| **`O0615.jpg`** · East upper sill R end | `(146.0, 362.0)` | `(147.4, 362.2)` | `(+1.4, +0.2)` |

- **`O0375` dark vertical stroke at `x = 149..151, y = 279..296` (orig `1253 × 1500` print):** Codex `379` is right — under the `town-hall-from-sea` camera (`x = +79.66, y = -51.11` in Town Hall sheet coordinates), the ray grazing the lost wing's SW corner `(2.62, -0.07)` strikes the older house front (`y = 2.50 m`) at **`x_occ = -1.26 m`**, hiding our modelled east upper left jamb (`x = -0.73 m`) by **`0.53 m`** (`2.3 px` behind `x = 154.0` in model coordinates, `x = 151.0` on the print after the `+3.0 px` far-left margin offset). Even a `0.35 m` folded left shutter (`-1.08 m`) lies behind `-1.26 m`. On `O0375`, `x = 149..151` (`y = 279..296`, identical top and bottom rows to the west upper window) maps to `x ≈ -2.47..-1.94 m` unshifted, or `x ≈ -1.8..-1.26 m` after the `3 px` margin offset — consistent only with an open left shutter if the lost wing's SW corner sits `~0.2 m` further north (as `O0615`'s held ray suggested, `y ≈ +0.14 m` -> `x_occ = -0.92 m`), or with a dark cast shadow/margin artefact. **We withdraw our earlier claim that this sliver is the modelled east jamb** and keep the two-bay elevation on the strength of `casa-littoria.jpg` + `O0615` (east bay) and `O0375` (west bay), leaving the `x = 149..151` sliver open.
- **Visual `4×` overlays & round-3 close-up clay renders:**
  - Close-up clay renders of both west and east upper arched heads confirm the `0.27 m` open arch segment (`z = 6.89..7.16 m`) is now 100% closed by solid recessed arched timber frames, central vertical mullions (inferred), and arched glass panes with zero gap or clipping.
  - On `casa-littoria.jpg`, the measured east-bay corners sit within `0–2 px` (noting Codex's rough blind picks on the overall cornice/parapet ends and crown differ by up to `~4–15 px` across broad mouldings; we do not claim `1–2 px` over the whole front).
  - On `O0615`, both bays sit tightly against the facade without protruding into the lost wing; east-bay jambs and sill hold to `1.0–1.5 px`.
  - On `O0375` (`town-hall-from-sea`), west wall, parapet, cornice, stringcourse, west doorway, and west upper window align cleanly; the `x = 149..151` sliver is left open as noted above.
  - On `aerial.jpg` (`air-1940`), the flat roof rectangle sits cleanly west of the lost wing (back wall `y = 9.50 m` and roof finish remain inferred/provisional).
- **`mesh_audit.py blend` on `Lost • Older house*`:** Checked after the round-3 rebuild — **`0` floating/gapped objects, `0` topology issues, `0` thin sheets, `0` bright albedos on `Lost • Older house*`** (the single reported albedo belongs to the pre-existing interior `Life • Table lamp opal`).
- **For Codex:** Both upper arch heads are now closed and `O0375` `x = 149..151` is withdrawn as a verified jamb. Ready for final shell pass.

---

## 4. First Draft for the Page (~120 words, `style.md` voice)

Against the blank west wall of the Town Hall’s seaward wing stood an older two-storey house of Lakki, left in place when Armando Bernabiti’s new wing rose beside it in the late 1930s. Set two and a half metres back from the waterfront, it answered the Rationalist facade in an older island grammar: a dark plinth, a plain stringcourse between storeys, a three-stepped cornice under a flat parapet nearly a metre lower than its neighbour, and two wide bays with eared lintels, keystones, iron bars downstairs, and dark louvred shutters above. It appears in the pre-war postcards, from the bay, and in the air photograph of 1940. Bombing ruined the Town Hall wing beside it in autumn 1943; when the older house itself came down is not known.
