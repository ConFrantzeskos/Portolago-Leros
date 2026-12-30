# Blind Placement Test of the School (`E0051`, `E0050`, and `O0693` Joint Solution)

- **Desk:** Antigravity (`antigravity/evidence`)
- **Date:** 29 December 2026
- **Brief:** `film/site/review/briefs/antigravity.md` (`7af3b20`, *First now: does the school stand where `places.toml` has it?*)
- **Blind status:** **STRICTLY BLIND.** All plain-picture readings, single-camera solves, and joint solutions were completed and written before opening Codex's school/O0693 work or Claude's sealed file (`sha256: 886ab72a40478fdba56219bb4990a7e9306e14937186d20090b6960f6db7fd7c`).
- **Building file projected:** `pipeline/vision/school.py` at `07e2c56` (built cleanly via `bench.py build school`; canon `places.toml` anchor `sheet = [54.4, 26.45]`, `grid = [2937.97, -3986.65]`, `turn = -104.37°`, `level = 1.30 ± 0.70 m`). Standing-building reference corners for `E0051`, `E0050`, and `O0693` extracted directly from current `bench.py` builds of `customs.blend`, `querini.blend`, and `cinema.blend` (plus `market` and `hotel` tower tops from `E120`).

---

## Summary Verdict

**No — the School does NOT stand where `places.toml` has it.** Both `E0051` (which never used the School) and `O0693` (when solved strictly from Customs + Querini + Cinema + Mercato with zero School ties) independently prove that `places.toml` sits **`~3.2–3.4 m` too far west/inland, `~1.3 m` too far north, and `~0.36–0.45 m` too high** — while its rotation (`turn`) agrees within `< 0.5°` with `walls24` (`-104.6 ± 0.2°`).

1. **Correction of our `E120` remark:** In `E120` we glanced at a dense solid-green wireframe over `E0051` where **Arch 2's** green lines happened to land across **Arch 1**, creating a false impression of a 3–5 px fit. Reading the plain picture at **8×** and projecting clean single-arch lines from `school.blend` reveals an unmistakable **`−65 to −79 px` leftward (`~2.4 m`) and `−14 to −30 px` upward (`~0.4–0.9 m`)** miss across the entire School facade — even though all 12 centre + Customs ties on `E0051` lock to `2.23 px` (`held_rms = 3.15 px`).
2. **Joint School placement (`E0051` + `O0693`, adopted):**
   - **New canon anchor (`sheet = [54.40, 26.45]`):** **`grid = [2941.12, -3987.93]`** (`dE = +3.15 ± 0.77 m`, `dN = -1.28 ± 0.81 m` vs `places.toml`), **`level = 0.94 ± 0.15 m`** (`dH = -0.36 m`, inside `places.toml`'s stated `±0.70 m` margin), **`turn = -104.78 ± 0.46°`** (`dT = -0.41°`).
   - **School middle (`sheet = [31.45, 17.52]`):** shifts from `(2935.02, -3962.20)` to **`(2938.34, -3963.46)`** (`+3.33 m` E, `−1.25 m` N; **`3.56 m`** total horizontal shift toward the sea/bend).
   - **Fit quality across both cameras simultaneously:** `E0051` centre RMS **`2.14 px`** (held `2.82 px`), `E0051` School RMS **`1.48 px`** (13 points), `O0693` centre RMS **`2.93 px`** (held `3.08 px`), `O0693` School RMS **`2.73 px`** (5 parapet/terrace corners).
3. **Why the bend readings parted by `1.6 m` at `s = 495`:** In `E122`, tying `O0693` to `places.toml`'s misplaced School dragged the drone `~6 m` west and `~3.7 m` north (`2943.4, -4019.3, f = 1056` instead of `2949.7, -4023.0, f = 1142`), pulling the foreground sea wall `1.3–1.5 m` seaward at `s = 490–500` while barely moving `s = 415–450` (`≤ 0.15 m`). Re-projecting our exact `O0693` coping picks through the joint camera keeps `s = 405–450` at **`−0.77 to −1.13 m`** and moves `s = 485–500` inland to **`−2.08 to −2.86 m`** (`−2.62 m` at `s = 495`), reconciling `O0693` directly with `E0050`/`E0051` (`E120`) and preserving a smooth **`2.51–3.54 m`** footpath width throughout.
4. **Bonus shell finding for `school.py`:** Relative to the front `MID = 10.00 m` parapet, the real built portico intrados openings sit **`−0.34 ± 0.09 m` lower** than `school.py`'s `SPRING = 7.95 m`, and the outer barrel vaults are shallower segmental arcs (`extrados −0.11 ± 0.09 m`, valleys sitting higher than `school.py`'s semicircular cusp).

---

## 1. Plain `E0051` 8× Readings vs. `school.blend` Projection (Camera Locked on Centre + Customs Only)

- **Image:** `E0051_full.jpg` (`1998 × 1466 px`, Canon PowerShot A70, EXIF `focal_mm = 6.59375 mm` → nominal `~2500–2556 px`).
- **`E0051` camera (ZERO School ties, updated to current `customs.blend` `Z = 9.305 m`):**
  `E = 2963.88 ± 1.25`, `N = -4047.06 ± 1.24`, `H = 11.63 ± 0.40 m`, `az = 316.62 ± 0.15°`, `down = 3.08 ± 0.16°`, `roll = -0.57 ± 0.34°`, `f = 2542.7 ± 25.2 px`; **8 fitted + 4 held-back ties** across Mercato, Hotel, Via Querini, and Customs House; `fit_rms = 2.23 px`, `held_rms = 3.15 px`, `8/8` RANSAC inliers. *(Note: using the older `Z = 9.22 m` Customs parapet changes `E0051` projections at the School by `< 1 px` in `x` and `~2.5 px` in `y`.)*
- **Model projected:** `pipeline/vision/school.py` (`work/bench/school.blend`, `07e2c56`), verified against `Walls` vertices to `< 9 mm`. All **15 firm points** were read blindly at **8× nearest-neighbour magnification** on the plain print before projecting the model:

| # | School feature (`school.py` sheet coords) | Plain 8× reading `(x, y)` | Model projection `(x, y)` | `dx` (proj − obs) | `dy` (proj − obs) |
|---:|---|---:|---:|---:|---:|
| 1 | West pier outer shoulder `(52.90, 4.80, 7.95)` | `(1457.0, 686.5)` | `(1387.5, 666.7)` | **`-69.5`** | **`-19.8`** |
| 2 | Arch 1 extrados crown `(52.90, 6.49, 9.24)` | `(1495.5, 645.5)` | `(1423.4, 626.4)` | **`-72.1`** | **`-19.1`** |
| 3 | Arch 1 intrados crown `(52.90, 6.49, 8.74)` | `(1495.5, 668.0)` | `(1423.4, 642.4)` | **`-72.1`** | **`-25.6`** |
| 4 | Arch 1 left springing `(52.90, 5.70, 7.95)` | `(1477.0, 697.0)` | `(1406.5, 667.2)` | **`-70.5`** | **`-29.8`** |
| 5 | Arch 1 right springing `(52.90, 7.28, 7.95)` | `(1515.0, 697.0)` | `(1440.7, 668.2)` | **`-74.3`** | **`-28.8`** |
| 6 | Arch 2 extrados crown `(52.90, 8.97, 9.24)` | `(1554.5, 645.5)` | `(1478.5, 626.8)` | **`-76.0`** | **`-18.7`** |
| 7 | Arch 2 intrados crown `(52.90, 8.97, 8.74)` | `(1555.0, 669.0)` | `(1478.5, 643.2)` | **`-76.5`** | **`-25.8`** |
| 8 | Arch 2 left springing `(52.90, 8.18, 7.95)` | `(1536.0, 698.5)` | `(1460.6, 668.7)` | **`-75.4`** | **`-29.8`** |
| 9 | Arch 2 right springing `(52.90, 9.76, 7.95)` | `(1575.0, 698.5)` | `(1496.7, 669.7)` | **`-78.3`** | **`-28.8`** |
| 10 | Arch 3 extrados crown `(52.90, 11.45, 9.24)` | `(1615.0, 646.5)` | `(1536.7, 627.2)` | **`-78.3`** | **`-19.3`** |
| 11 | Arch 3 intrados crown `(52.90, 11.45, 8.74)` | `(1615.5, 670.5)` | `(1536.7, 644.1)` | **`-78.8`** | **`-26.4`** |
| 12 | Arch 3 left springing `(52.90, 10.66, 7.95)` | `(1596.5, 700.0)` | `(1517.8, 670.3)` | **`-78.7`** | **`-29.7`** |
| 13 | Front `MID` parapet SW `(50.00, 4.80, 10.00)` | `(1521.0, 615.0)` | `(1455.9, 601.3)` | **`-65.1`** | **`-13.7`** |
| 14* | Cusp 1–2 valley `(52.90, 7.73, 8.00)` | `(1525.0, 665.5)` | `(1450.6, 666.8)` | **`-74.4`** | `+1.3` |
| 15* | Cusp 2–3 valley `(52.90, 10.21, 8.00)` | `(1585.0, 666.5)` | `(1507.2, 668.3)` | **`-77.8`** | `+1.8` |

*Notes on the table:*
- At `D ≈ 80.5 m` and `f = 2543 px`, the image scale is `0.0317 m/px` (`31.6 px/m`). A systematic `dx = -70` to `-79 px` across all 15 features equals **`2.2–2.5 m` laterally** (normal to the sightline), while the bay-to-bay pitch is `59.8 px` observed vs `56.6 px` projected (`+5.6%` larger in the photo → the real School stands closer to the camera than `places.toml`!).
- Rows `14*–15*` (the two cusps) match the exact same `-74` to `-78 px` horizontal error, but have `dy ≈ +1.5 px` instead of `-19` to `-30 px` because `school.py` draws full `r = 1.24 m` semicircular extrados valleys down to `SPRING = 7.95 m`, whereas the built vaults are shallower segmental curves whose valleys sit just above the intrados crown (`y = 665.5` vs `668.0`). Rows `1–13` are used for pose fitting below.

---

## 2. Free School Pose on `E0051` Alone (Camera Held Fixed on Centre + Customs) and 3-Fold Jackknife

Holding `cam_E0051` strictly fixed (`2963.88, -4047.06, 11.63, f = 2542.7`), we free the School's rigid placement `(dE, dN, dH, dTurn)` about its canon anchor `(54.40, 26.45)` and leave out each third of the 13 points in turn (both spatial thirds West / Mid / East and interleaved thirds `mod 3`):

| Subset (`n` points) | Free turn: `dE` (m) | `dN` (m) | `dH` (m) | `dTurn` (°) | RMS (px) | Fixed turn (`-104.37°`): `dE, dN, dH` (m) | RMS (px) |
|---|---:|---:|---:|---:|---:|---|---:|
| **All 13 points** | `+4.30 ± 0.92` | `-3.11 ± 1.97` | `-0.60 ± 0.07` | `-0.71 ± 1.24` | `3.17` | `+3.93 ± 0.66, -2.17 ± 1.09, -0.63 ± 0.05` | `3.20` |
| Drop West third (pts 1–4) | `+5.34 ± 1.15` | `-4.88 ± 2.32` | `-0.54 ± 0.08` | `-0.66 ± 1.25` | `3.05` | `+4.98 ± 0.92, -3.97 ± 1.55, -0.57 ± 0.06` | `3.08` |
| Drop Mid third (pts 5–9) | `+7.14 ± 1.22` | `-10.79 ± 2.96` | `-0.38 ± 0.10` | `-6.82 ± 1.95` | `2.15` | `+3.25 ± 0.67, -1.05 ± 1.11, -0.68 ± 0.05` | `2.82` |
| Drop East third (pts 10–13) | `+4.93 ± 1.21` | `-3.36 ± 2.30` | `-0.57 ± 0.08` | `+0.74 ± 1.47` | `3.17` | `+5.13 ± 1.10, -4.06 ± 1.77, -0.55 ± 0.07` | `3.20` |
| Drop interleaved `i%3==0` | `+4.79 ± 1.22` | `-3.82 ± 2.50` | `-0.56 ± 0.08` | `-0.47 ± 1.47` | `3.38` | `+4.55 ± 0.96, -3.21 ± 1.58, -0.57 ± 0.07` | `3.39` |
| Drop interleaved `i%3==1` | `+3.63 ± 1.12` | `-1.64 ± 2.35` | `-0.62 ± 0.08` | `+0.11 ± 1.41` | `3.16` | `+3.69 ± 0.79, -1.79 ± 1.30, -0.62 ± 0.06` | `3.16` |
| Drop interleaved `i%3==2` | `+7.26 ± 1.26` | `-10.95 ± 3.05` | `-0.39 ± 0.11` | `-6.79 ± 2.02` | `2.06` | `+3.41 ± 0.69, -1.28 ± 1.13, -0.71 ± 0.06` | `2.59` |

**What `E0051` alone tells us, and how surely:**
- **Lateral East shift and height are rock-solid** across every fold: `E0051` demands **`+3.2 to +5.1 m` East**, **`−1.1 to −4.1 m` South**, and **`−0.55 to −0.71 m` lower** when `turn` is held fixed (`RMS = 2.6–3.4 px`).
- **Why `Drop Mid` and `Drop mod3==2` jump to `dT = -6.8°` when `turn` is free:** Both of those folds drop the single depth-anchor point `Front MID parapet SW (50.00, 4.80)` (`2.9 m` behind the portico face)! When all remaining points lie on ONE flat 6.6 m facade plane (`x = 52.90`) seen obliquely from `80 m` away, depth along the camera ray and facade rotation (`dT`) are mathematically collinear (`corr ≈ 0.99`). Including `Front MID SW` pins `dT` straight back to **`-0.71 ± 1.24°`**, and adding `O0693` (which views the full 3D depth of the School from overhead) breaks that coupling completely.

---

## 3. `E0050` Check

**No part of the School appears in `E0050_full.jpg` (`1989 × 971 px`).**
- Visual inspection of the right border (`x = 1650..1989`) shows Customs SE corner at `x = 1647`, the modern white apartment house behind Customs, and the round white harbour lamp globe at `x = 1850..1989`.
- `E0050` camera (updated to current `customs.blend` `Z = 9.305 m`): `E = 2936.60 ± 1.08`, `N = -4018.91 ± 1.01`, `H = 4.00 ± 0.39 m`, `az = 305.48°`, `down = 2.64°`, `roll = -0.33°`, `f = 2114.0 ± 27.2 px` (`fit_rms = 2.57 px`).
- Projecting `school.blend` into `E0050`: even the westernmost portico corner `(52.90, 4.80, 7.95)` projects to **`x = 2139.5 px` (`+150.5 px` off the right edge)**, Arch 1 crown to `x = 2225.9 px`, and the classroom wing SW corner to `x = 3546.6 px`. Moving the School east pushes it further off-frame. `E0050` therefore contributes zero School ties, but serves as an independent foreground road-kerb cross-check below.

---

## 4. Joint Solution (`E0051`, `E0050`, and `O0693` Together) and Recomputed Wall (`s = 405–500 m`)

### 4.1 Independent Zero-School-Tie Check on `O0693`
Before running the joint bundle, we solved `O0693` (`2000 × 1499 px`) **strictly with zero School ties**, using **15 standing-building corners** across the town centre: Customs House (4 parapet corners + SE foot), Via Querini (5 parapet corners + SW foot), Cinema NE roof corner, and Mercato clock tower (SW, SE, NE tops — 11 fitted + 4 held back):
- **Pinhole (`k1 = k2 = 0`):** `E = 2950.43 ± 4.62`, `N = -4023.19 ± 4.25`, `H = 27.03 ± 0.62 m`, `az = 329.03°`, `down = 19.49°`, `roll = -1.19°`, `f = 1152.3 ± 68.2 px`; `fit_rms = 3.00 px`, `held_rms = 3.40 px`.
- **With `k1, k2` free:** `E = 2949.45, N = -4023.58, H = 27.25 m, f = 1165.4 px, k1 = -0.085, k2 = +0.077`; `fit_rms = 2.86 px`, `held_rms = 2.73 px`.
- Projecting `places.toml`'s unshifted `school.blend` onto this zero-school-tie `O0693` camera misses the real School by **`−32 to −152 px` left** and **`−20 to −58 px` high** — independently confirming `E0051`'s direction and magnitude!

### 4.2 Simultaneous Joint Bundle Adjustment (`E0051` + `O0693` + One School Pose)
We jointly solve `cam_E0051`, `cam_O0693`, and ONE rigid School pose `(dE, dN, dH, dTurn)` using all 8 fitted centre+Customs ties on `E0051` (plus EXIF focal prior `2556 ± 25 px`), all 11 fitted centre+Querini+Customs ties on `O0693`, all 13 `E0051` School points, and **5 unobstructed, exact `O0693` School parapet/terrace corners** spanning the full 3D footprint (`Front MID SW (50.0,4.8,10)` → `(963,687)`, `North HIGH NW (43.65,18.1,11)` → `(1284,696)`, `North HIGH SE (43.65,34.8,11)` → `(1707,793)`, `North HIGH NE (37.75,34.8,11)` → `(1751,746)`, `Inner ring NE (48.95,30.95,5.65)` → `(1503,945)`):

| Joint Model | New School Anchor `(54.4,26.45)` `[dE, dN]` | New `level` `[dH]` | New `turn` `[dT]` | School Middle Shift `(31.45,17.52)` | `O0693` Camera `(E, N, H, f)` | RMS (px): `E51_ctr / O693_ctr / E51_sch / O693_sch` |
|---|---|---:|---:|---|---|---|
| **A. Adopted (free cams + arch `dz` nuisance)** | **`2941.12, -3987.93`** `[+3.15±0.77, -1.28±0.81]` | **`0.94 ± 0.15 m`** `[-0.36]` | **`-104.78 ± 0.46°`** `[-0.41°]` | **`+3.33, -1.25 m`** (`2938.34, -3963.46`) | `2949.66, -4022.98, 26.44, f=1142.2` | **`2.14 (2.82) / 2.93 (3.08) / 1.48 / 2.73`** |
| **B. `E0051` camera fixed + arch `dz` nuisance** | `2941.27, -3987.92` `[+3.30±0.37, -1.27±0.64]` | `0.89 ± 0.08 m` `[-0.41]` | `-104.68 ± 0.40°` `[-0.31°]` | `+3.43, -1.26 m` (`2938.45, -3963.46`) | `2949.98, -4023.15, 26.40, f=1147.3` | `2.23 (3.15) / 2.94 (3.21) / 1.55 / 2.76` |
| **C. Strictly rigid (zero arch `dz` nuisance)** | `2941.09, -3988.17` `[+3.12±0.94, -1.52±1.00]` | `0.82 ± 0.17 m` `[-0.48]` | `-104.97 ± 0.56°` `[-0.60°]` | `+3.38, -1.49 m` (`2938.40, -3963.69`) | `2949.62, -4023.21, 26.23, f=1142.0` | `2.32 (2.94) / 2.99 (3.12) / 3.10 / 2.72` |
| **D. 8-corner `O0693` + `k1/k2` distortion** | `2940.65, -3988.18` `[+2.68±1.29, -1.53±1.36]` | `0.91 ± 0.23 m` `[-0.39]` | `-105.43 ± 0.71°` `[-1.06°]` | `+3.13, -1.48 m` (`2938.14, -3963.68`) | `2949.09, -4023.27, 25.75, f=1152.6` | `2.46 (2.78) / 3.14 (3.30) / 3.07 / 5.88` |

*(Held-back RMS values for `E0051` and `O0693` centre ties are in parentheses. In Models A and B, the arch-opening nuisance offsets against `school.py`'s parapet are `dz_extrados = -0.11 ± 0.09 m` and `dz_intrados = -0.34 ± 0.09 m`, cutting `E0051` School RMS in half from `3.10 px` to **`1.48 px`** while changing the School's `(E, N)` by `< 0.24 m` and `O0693`'s camera by `< 0.23 m`. Visual overlays confirm the shifted School lands to `1–3 px` across every visible wall, parapet, arch, and rotunda edge on both `E0051` and `O0693`.)*

### 4.3 Updated Sea-Wall Coping & Road-Kerb Table (`s = 405–500 m`)
Re-casting our exact plain-print `O0693` outer coping picks (under the bollards) and inner white road-edge kerb picks through the **Adopted Joint `O0693` Camera (Model A: `E = 2949.66, N = -4022.98, H = 26.44 m, az = 329.41°, down = 19.31°, roll = -0.82°, f = 1142.2 px`)**, resampled every `5 m` along `edge.toml` normals *(negative `off` = real outer coping sits **INLAND** of `edge.toml`)*:

| `s` (m) | `edge.toml` `(E, N)` | Joint `O0693` Coping `(E, N)` (`Z=0.80`) | `off` (`Z=0.80`) | `off` (`Z=1.10`) | `off` (Model B, `E0051` fixed) | `E122` old (School fixed) | Footpath `pathW` | Joint Road Kerb `(E, N)` (`Z=0.90`) |
|---:|---|---|---:|---:|---:|---:|---:|---|
| **405** | `2836.60, -3962.83` | `2836.89, -3962.12` | **`-0.77 m`** | `-0.58 m` | `-0.78 m` | `-0.84 m` | `2.51 m` | `2837.83, -3959.79` |
| **410** | `2841.23, -3964.71` | `2841.56, -3963.93` | **`-0.85 m`** | `-0.66 m` | `-0.87 m` | `-0.91 m` | `2.61 m` | `2842.55, -3961.52` |
| **415** | `2845.84, -3966.66` | `2846.23, -3965.76` | **`-0.98 m`** | `-0.80 m` | `-1.00 m` | `-1.01 m` | `2.71 m` | `2847.31, -3963.27` |
| **420** | `2850.41, -3968.68` | `2850.83, -3967.74` | **`-1.03 m`** | `-0.91 m` | `-1.05 m` | `-0.98 m` | `2.81 m` | `2851.99, -3965.18` |
| **425** | `2854.96, -3970.77` | `2855.41, -3969.81` | **`-1.06 m`** | `-0.95 m` | `-1.08 m` | `-1.00 m` | `2.90 m` | `2856.64, -3967.18` |
| **430** | `2859.47, -3972.92` | `2859.94, -3971.94` | **`-1.09 m`** | `-1.00 m` | `-1.11 m` | `-0.99 m` | `2.96 m` | `2861.24, -3969.28` |
| **435** | `2863.95, -3975.14` | `2864.45, -3974.15` | **`-1.11 m`** | `-1.04 m` | `-1.13 m` | `-1.00 m` | `3.00 m` | `2865.80, -3971.48` |
| **440** | `2868.39, -3977.43` | `2868.91, -3976.44` | **`-1.12 m`** | `-1.07 m` | `-1.15 m` | `-0.98 m` | `3.02 m` | `2870.32, -3973.76` |
| **445** | `2872.80, -3979.79` | `2873.34, -3978.81` | **`-1.12 m`** | `-1.09 m` | `-1.15 m` | `-0.97 m` | `3.07 m` | `2874.80, -3976.11` |
| **450** | `2877.18, -3982.21` | `2877.74, -3981.22` | **`-1.13 m`** | `-1.11 m` | `-1.17 m` | `-0.98 m` | `3.04 m` | `2879.22, -3978.57` |
| **455** | `2881.52, -3984.69` | `2882.15, -3983.60` | **`-1.26 m`** | `-1.22 m` | `-1.29 m` | `-1.13 m` | `2.92 m` | `2883.62, -3981.08` |
| **460** | `2885.82, -3987.24` | `2886.56, -3986.01` | **`-1.44 m`** | `-1.42 m` | `-1.47 m` | `-1.30 m` | `2.81 m` | `2888.02, -3983.60` |
| **465** | `2890.08, -3989.86` | `2890.95, -3988.51` | **`-1.61 m`** | `-1.60 m` | `-1.64 m` | `-1.43 m` | `2.79 m` | `2892.45, -3986.16` |
| **470** | `2894.24, -3992.63` | `2895.24, -3991.25` | **`-1.71 m`** | `-1.75 m` | `-1.76 m` | `-1.43 m` | `2.87 m` | `2896.92, -3988.92` |
| **475** | `2898.17, -3995.71` | `2899.35, -3994.32` | **`-1.82 m`** | `-1.93 m` | `-1.89 m` | `-1.40 m` | `2.99 m` | `2901.29, -3992.04` |
| **480** | `2901.85, -3999.10` | `2903.20, -3997.74` | **`-1.92 m`** | `-2.08 m` | `-2.01 m` | `-1.30 m` | `3.19 m` | `2905.46, -3995.49` |
| **485** | `2905.24, -4002.77` | `2906.82, -4001.42` | **`-2.08 m`** | `-2.27 m` | `-2.19 m` | `-1.35 m` | `3.45 m` | `2909.45, -3999.18` |
| **490** | `2908.33, -4006.70` | `2910.25, -4005.31` | **`-2.37 m`** | `-2.59 m` | `-2.50 m` | `-1.45 m` | `3.50 m` | `2913.08, -4003.26` |
| **495** | `2911.10, -4010.86` | `2913.34, -4009.49` | **`-2.62 m`** | `-2.90 m` | `-2.79 m` | `-1.33 m` | `3.51 m` | `2916.33, -4007.67` |
| **500** | `2913.53, -4015.23` | `2916.03, -4013.84` | **`-2.86 m`** | `-3.14 m` | `-3.04 m` | `-1.42 m` | `3.54 m` | `2919.12, -4012.12` |

### 4.4 Triple-Camera Cross-Check (`E0051` and `E0050` Foreground Road Kerbs)
- Projecting the Joint `O0693` road kerb (`s = 490–500`, `Z = 0.90 m`) into `E0051` (locked on centre + Customs, `H = 11.63 m`) lands within **`~3 px`** of our `E122` observed `E0051` road-kerb curve (`(720.8, 1025.2)` vs `(710, 1028)`; `(654.5, 1067.6)` vs interpolated `y = 1070.3`; `(543.4, 1118.8)` along the exact same kerb line!).
- On `E0050` (`H = 4.00 ± 0.39 m`), the same kerb lands within **`4–6 px`** if `Z_kerb ≈ 1.40 m` (or if `cam_E0050` sits `~0.4 m` lower within its `±0.39 m` vertical uncertainty, i.e., `H ≈ 3.60 m` with `Z_kerb ≈ 1.00 m`). Thus all three cameras (`E0051`, `E0050`, and `O0693`) now tell **one consistent geometric story** from the Customs House all the way past the School (`s = 405–500 m`).
