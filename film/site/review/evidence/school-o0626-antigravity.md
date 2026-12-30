# Blind 3-Photo School Solution (`O0626` + `O0693` + `E0051`) and Sea-Wall / Kerb Readings

**Date:** 30 December 2026 (written blind before opening `ground-30.md`, `wall-check.md`, or Claude's sealed `O0626` answer `027f9fb77e9a7fac9a244978381aca78ca6d5d73f9a7a38952664bcc6e719def`)  
**Desk:** Antigravity (Evidence Desk)  
**Shared ties:** [`o0626-ties.json`](o0626-ties.json), [`e0051-ties.json`](e0051-ties.json), [`o0693-ties.json`](o0693-ties.json)

---

## 1. Fresh Camera Solve of `O0626` (`centre-north-east`, 1200×746)

`cameras.json["centre-north-east"]` (`f = 1934.1 px`, fixed on middle/right buildings only) drifts by `7–9 px` across the left half of the print (`Gonia-26` and `Workers-15`). Re-solving `O0626` afresh across the full image width (`u = 215..1144`) from **17 non-Customs ties** (`Gonia-26`, `Workers-15`, `Via Querini`, `Town Hall tower`, `Mercato clock tower`, `Casa del Balilla`) with all **6 Customs House corners held out** via [`pipeline/engine/photogrammetry.py`](../../../../pipeline/engine/photogrammetry.py):

- **Adopted `O0626` pinhole camera (`o0626-ties.json`, `fit_rms = 0.938 px`):**
  - `east = 3020.36 ± 0.67 m`, `north = -3937.34 ± 0.12 m`, `height = 28.93 ± 0.12 m`
  - `azimuth = 270.612 ± 0.019°`, `down = 4.312 ± 0.019°`, `roll = -0.561 ± 0.059°`, `focal = 1913.5 ± 3.8 px`, `centre = [599.5, 372.5]`
  - **Diagnostics:** `17/17` RANSAC inliers (`0` outliers); all 5 multi-start costs identical (`5.31`); max `loo_cam_shift_m = 0.53 m` (`Gonia-26 S parapet`); `0` high-leverage ties.
- **Held Customs House corners (6 corners, `held_rms = 3.635 px`):**
  - All four front/parapet/foot corners sit `+2.8` to `+7.3 px` right of the print, consistent with Customs moving within its `0.8 m` margin.
  - Letting Customs move within `±0.8 m` alongside the 17 full-width ties yields **`Customs shift = (+0.03, -0.37) m`** (`0.37 m` south — matching our `0.35–0.45 m` south reading on `air-1940`), and shifts the camera by only `0.40 m` east / `0.01 m` north (`E = 3020.76, N = -3937.35, H = 29.02, az = 270.604°, f = 1914.9 px`, `RMS = 1.73 px`).

---

## 2. Blind `O0626` Readings of the Elementary School

Read at 4×–6× on plain gridded crops of `O0626` (no overlays):

| Feature (`school.py` sheet coords) | `O0626` pixel `(u, v)` | Notes |
| --- | --- | --- |
| Central block outer coping corner `(38.60, 3.25, 10.00)` | `(31.0, 569.5)` | Crisp sunlit vertical edge beside semicircular apse |
| Central block wall at street-parapet junction `(38.65, 3.30, 6.10)` | `u = 31.5` (`v = 644.5`) | Vertical silhouette edge |
| Central block upper east window, seaward jamb top `(38.65, 4.55, 8.30)` | `(20.0, 604.0)` | Dark glazed opening right at left margin |
| Central block upper east window, seaward jamb bot `(38.65, 4.55, 7.20)` | `(20.0, 625.0)` | Crisp horizontal sill |
| Long classroom street parapet line `(y = 4.75, z = 6.30, x = 38.65→2.20)` | `(100, 647.5)`, `(200, 652.0)`, `(300, 656.5)`, `(400, 661.5)`, `(500, 666.5)`, `(600, 672.0)` | 500 px continuous white coping line across foreground |

**Architectural note for `school.py` (Shell Layer 5):** Both `O0626` (late 1940s: back classroom coping sits `31.0 px` below street coping at `u = 100`, corresponding to `~6.0–6.2 m` width rather than `8.30 m`, with a lower roof/hood below at `v = 735`) and `O0693` (2021) independently show that the classroom wing's full-height flat roof (`LOW = 6.30 m`) ends at the classroom/corridor wall (`y ≈ 10.7–10.9 m`), while the corridor on the yard side steps down to the lower lavatory roof height (`WC = 4.50 m`). Accordingly, only the verified `street` parapet (`y = 4.75`), central block corner, and upper window were used in the placement solution below.

---

## 3. Three-Photo Joint School Solution (`E0051` + `O0693` + `O0626`)

Simultaneous bundle adjustment over all active cameras (`7` parameters each), shared Customs House offset `(dE_c, dN_c)` bounded within `±0.8 m` (soft prior `σ = 0.8 m`), and Elementary School placement (`sheet = [54.40, 26.45]`, ring-court centre = `places.toml` `school.grid`).
- **`E0051`:** 10 non-intrados portico/parapet points (`E124`).
- **`O0693`:** 6 verified 4× main-block & nursery-drum points: `MID SW (50.00, 4.80, 10.00)` at `(967.0, 689.5)`, `HIGH SE (43.65, 34.80, 11.00)` at `(1707.0, 785.0)`, `HIGH NE (37.75, 34.80, 11.00)` at `(1751.0, 742.0)`, and the three circular porthole centres (`C = (54.40, 26.45), R = 8.35, z = 4.00`, `w = -19°, +19°, +60°`) at `(1111.0, 1054.0)`, `(1264.0, 1132.0)`, `(1465.0, 1136.0)`.
- **`O0626`:** 3 corners + 6 street-parapet line points + vertical corner edge above.

Reference positions (ring-court centre `sheet = [54.40, 26.45]`):
- **Pre-370 canon:** `(2937.97, -3986.65)`, `level = 1.30 m`, `turn = -104.37°`
- **Codex `370` (`places.toml`):** `(2939.50, -3986.07)` (`+1.53 m E, +0.58 m N` from pre-370; `allowed = 0.5 m`)

| Run | School `grid` `(E, N)` (ring centre) | Shift vs pre-370 `(dE, dN)` | `level` (m) | `turn` (°) | `1σ` margin (along @ az / across) | Customs `(dE, dN)` (m) | School RMS `E51 / O693 / O626` (px) |
| --- | --- | --- | ---: | ---: | --- | --- | --- |
| **ALL 3 (`dZ` free, turn fixed, Customs free ±0.8 m)** | **`(2940.81, -3987.47)`** | `+2.84, -0.82` | `1.22` | `-104.37` | **`0.64 m` @ `120°` / `0.29 m`** | `+0.59, -0.49` | `4.8 / 4.5 / 1.5 (line 1.5)` |
| ALL 3 (`level = 1.30` fixed, Customs free ±0.8 m) | `(2940.92, -3987.47)` | `+2.95, -0.82` | `1.30` | `-104.37` | `0.62 m` @ `122°` / `0.28 m` | `+0.66, -0.50` | `4.8 / 4.6 / 1.5 (line 1.2)` |
| ALL 3 (`dZ` & `turn` free, Customs free ±0.8 m) | `(2941.11, -3987.34)` | `+2.94, -0.71` | `1.19` | `-103.90` | `0.64 m` @ `120°` / `0.31 m` | `+0.69, -0.51` | `4.9 / 4.1 / 1.7 (line 1.3)` |
| ALL 3 (`O0693 k1` free, Customs free ±0.8 m) | `(2940.62, -3987.48)` | `+2.65, -0.83` | `1.22` | `-104.37` | `0.64 m` @ `120°` / `0.29 m` | `+0.50, -0.48` | `4.8 / 4.5 / 1.5 (line 1.4)` |
| ALL 3 (**Customs fixed at canon**) | **`(2940.01, -3986.72)`** | `+2.04, -0.07` | `1.21` | `-104.37` | **`0.28 m` @ `122°` / `0.17 m`** | `0.00, 0.00` | `4.8 / 4.7 / 1.6 (line 1.7)` |
| LOO: **NO `O0626`** (`E0051 + O0693`) | `(2941.76, -3988.10)` | `+3.79, -1.45` | `0.83` | `-104.37` | `1.78 m` @ `133°` / `0.39 m` | `+0.38, -0.13` | `4.9 / 3.8 / (held 36.3)` |
| LOO: **NO `O0693`** (`E0051 + O0626`) | `(2939.61, -3987.34)` | `+1.64, -0.69` | `1.21` | `-104.37` | `0.65 m` @ `112°` / `0.31 m` | `+0.15, -0.37` | `4.9 / (held 62.4) / 1.4` |
| LOO: **NO `E0051`** (`O0693 + O0626`) | `(2941.30, -3987.27)` | `+3.33, -0.62` | `1.54` | `-104.37` | `0.58 m` @ `110°` / `0.30 m` | `+0.72, -0.48` | `(held 32.5) / 4.7 / 1.5` |

### Key Conclusions on School Placement (Before Unsealing Claude's Hash)
1. **`O0626` cuts the along-sight uncertainty nearly in three:** dropping `O0626` blows the `1σ` major axis from `0.64 m` out to `1.78 m` along `az 133°` (`E0051`'s line of sight). With `O0626`, the school is locked to **`±0.64 m` along `az 120°` and `±0.29 m` across (`az 30°`)** (`1σ`), or `±1.2 m × ±0.6 m` at `2σ` — and **every leave-one-out pair stays within `0.53–1.21 m` of `(2940.81, -3987.47)`**.
2. **Recommended blind school place:**
   - With Customs free inside its `0.8 m` margin: **`grid = (2940.8, -3987.5)`**, **`level = 1.22 ± 0.12 m`** (`1.30 m` fits equally well), **`turn = -104.4 ± 0.5°`**, **margin `±0.7 m` along `az 120°`, `±0.35 m` across (`az 30°`)** (conservative `allowed = 1.0 m` until Customs' `0.4–0.6 m` south-east drift is settled).
   - Even with Customs rigidly pinned to canon, the 3-photo solution is **`(2940.01, -3986.72)`** — still **`0.51 m` east and `0.65 m` south (`0.83 m` SE)** of `370` (`2939.50, -3986.07`).
3. **Why `370` misses on `O0626`:** `370` moved the school `+0.58 m` **north** (`-3986.07`) instead of south, which pushes the central block corner and upper window **`~23 px` (`~1.2 m`) too far right (north)** on `O0626` and lifts the 500 px street parapet line `~8–10 px` too high. Every single LOO pair (`-3987.27`, `-3987.34`, `-3988.10`) and the Customs-fixed bundle (`-3986.72`) place the school south of `370`.

---

## 4. Sea-Wall Coping & Kerb Height Across `O0626`, `O0693`, `E0051`, and `E0050`

Blind readings on `O0626` (`u = 40..400`, outer coping edge and street kerb):
- **Outer coping (`O0626`):** `(40, 594.0)`, `(80, 582.5)`, `(120, 571.0)`, `(160, 559.5)`, `(200, 548.5)`, `(240, 537.5)`, `(280, 526.0)`, `(320, 514.5)`, `(360, 502.5)`, `(400, 491.0)`.
- **Street kerb (`O0626`):** `(40, 602.5)`, `(80, 590.5)`, `(120, 578.5)`, `(160, 567.0)`, `(200, 555.5)`, `(240, 544.0)`, `(280, 532.5)`, `(320, 520.5)`, `(360, 509.0)`, `(400, 497.0)`.

Visual and numeric check of `370`'s true outer sea-wall edge (`raw_wall`) and outer kerb (`pback + 0.32 m`, giving total footpath width `3.00 m` at Customs and `3.40 m` at the bend before the school, tapering over `20 m` to `2.18 m` at both quay joins):
- **Plan line (`340`–mole) & footpath width:** Fits `E0050`, `E0051`, `O0693`, and `O0626` closely (`~0.15–0.35 m` on `O0693`; `~0.4–0.5 m` seaward at the bend apex on `E0051`; kerb meets the road edge across all four photographs, passing right under the front tyres of the three parked cars in `O0626`).
- **Common wall coping height (`Z_wall`):**
  - `town.py` places the coping top at `QUAY + 0.02 = 0.82 m` (walk at `0.80 m`).
  - On `E0050` (camera `H = 4.0 m`, sharpest vertical lever) and `O0626`, `Z = 0.82 m` runs `~0.10–0.20 m` below the coping top in the foreground of `E0050` and opposite Customs in `O0626`, whereas `Z = 1.15 m` floats visibly up on the iron rail in `E0050` and across the bollard tops in `O0626`.
  - **Height that suits all four photographs (`E0050`, `E0051`, `O0693`, `O0626`) best:** **`Z_coping = 0.95 ± 0.10 m`** (`0.82 m` sits `~0.13 m` low — within the `±0.4 m` datum uncertainty noted in `about.toml`, though raising `QUAY` by `+0.10` to `+0.15 m` would centre `E0050` and `O0626` simultaneously without hurting `O0693` or `E0051`).
