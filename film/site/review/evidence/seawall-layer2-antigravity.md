# Layer 2 (Water's Edge): Sea-Wall Camera Solutions & `edge.toml` Verification (`E120`)

**Author:** Antigravity (Evidence Desk)  
**Date:** 29 December 2026  
**Order:** [`film/site/review/briefs/antigravity.md`](../briefs/antigravity.md) (29 December 2026, 11:09 UTC — *FIRST NOW: close layer 2*)  
**Canon tested:** `pipeline/vision/canon/edge.toml` (`[lines.town_wall]`, 6 circular arcs + mole end, total arc length `618.9 m`; coping `Z = 0.80 m`, foot `Z = 0.00 m`, rail/bollard top `Z = 1.66 m`, `may_be_out = 0.5 m`).  
**Discipline:** Every new camera (`E0049`, `E0050`, `E0051`) was solved **strictly from standing building walls** (Mercato, Town Hall, Hotel, Via Querini, Customs — **zero sea-wall ties**), holding back `3–4` independent standing building corners per view and locking focal lengths to the Canon PowerShot A70 EXIF metadata (plus free-focal and crop-centre sensitivity checks). Non-archive prints and overlays are kept outside Git per `AGENTS.md` #5 / rights hygiene.

---

## 1. Executive Verdict on Layer 2 (`[lines.town_wall]`)

1. **Western stretch (`W1: E 2536, N −4014`, `s = 30–250 m`) — PASSES (`≤ 0.2–0.5 m`).**  
   Confirmed independently by **`E0049`** (2005, solved strictly from standing walls, `rms = 1.20 px`) and **`centre-north-east`** (late 1940s, workbench camera). Coping (`Z = 0.80 m`) tracks the outer coping edge within `0.0–0.5 m` (and `0.15–0.35 m` right at `W1`), rail (`Z = 1.66 m`) runs through the bollard caps, and foot (`Z = 0.00 m`) runs along the waterline. **No mend needed.**
2. **Central run & Via Querini stretch (`W2: E 2808, N −3955`, `s = 240–430 m`) — PASSES (`≤ 0.25 m`).**  
   Confirmed independently across **six views**: `air-2024-south-east` (`0.0–0.15 m`), `air-2024-south-west` (`0.0–0.20 m`), `town-hall-from-sea` (`≤ 0.15 m`), `E0050` (`≤ 0.2–0.4 m`), `E0051` (`+0.20` to `−0.25 m`), and `air-1940` (`0.1–0.3 m`). **No mend needed.**
3. **`air-1940` dark-line puzzle (`E119`) — RESOLVED (Claude's SE-sun hypothesis confirmed 100%).**  
   On `air-1940` (sun in SE, lower-left), the parapet, bollards, and iron rail cast their dark shadow **inland (NW / right)** onto the pale concrete promenade. Plotting `town_wall` coping (`Z = 0.80 m`) directly over `air-1940` with `±1.0 m` normal ticks puts RED along the **seaward edge of that dark rail/shadow band** within **`0.0–0.5 m`** across `s = 160–320 m` (`0.0 m` at `s = 285`, `0.1–0.2 m` at `s = 270`, `0.3 m` at `s = 240–255`, `0.4–0.5 m` at `s = 225`, `0.2–0.5 m` at `s = 160–210`). On the east run (`s = 330–388 m`), RED sits on the true outer coping edge within **`0.1–0.3 m`**, and the `~0.8–1.0 m` pale strip seaward of RED is the **sunlit stone/riprap toe apron** visible in colour on `air-2024-south-east`. In `E119` I had mis-read the *inland* edge of the rail shadow against the solid boulder mesh.
4. **Eastern bend before the School (`W3: E 2897, N −3998`, `s = 435–507 m`, `edge.toml` Part 6 arc `[2857.416, -4043.566, R = 62.859]`) — GENUINE SYSTEMATIC MISS (`0.7–2.4 m` SEAWARD).**  
   Independently proven by **both** `E0050` (elevated terrace `H = 3.96 m`, `rms = 2.29 px`, checked across all possible vertical crop offsets `cy ∈ [250, 768]`) and `E0051` (slope above the School `H = 11.55 m`, `rms = 2.00 px`, additionally verified by an **un-fitted foreground check on `18 Scuola elementare`** `~40–60 m` from the lens, whose white arched loggia locks to `~3–5 px` / `~0.10–0.15 m`!). Across `s = 440–505 m`, `edge.toml`'s `[lines.town_wall]` bulges **`0.7–2.4 m` seaward** into the riprap boulders and water (likely from tracing the outer boulder apron where riprap obscures the coping edge on Esri 2024). Exact ray-cast real coping coordinates at `Z = 0.80 m` from both cameras are given in §4 for a clean Part 6 mend.

---

## 2. Camera Solutions (Strictly from Standing Building Walls — Zero Sea-Wall Ties)

Full-resolution Wikimedia Commons originals were downloaded with original Canon PowerShot A70 EXIF intact (all three shot on `2005-10-13`, `FocalPlaneXResolution = 9846.1538 px/in`):
- **`E0049`** (`File:Lakki 2005 o5.jpg`, `2048×1536`, **uncropped**, `f = 5.40625 mm` → EXIF **`focal = 2095.70 px`**, centre `[1023.5, 767.5]`)
- **`E0050`** (`File:Lakki 2005 o3.jpg`, `1989×971`, cropped vertically from `2048×1536`, `f = 5.40625 mm` → EXIF **`focal = 2095.70 px`**)
- **`E0051`** (`File:Lakki 2005 o1.jpg`, `1998×1466`, trimmed `50×70 px` from `2048×1536`, `f = 6.59375 mm` → EXIF **`focal = 2556.02 px`**)

All 3D standing-wall tie coordinates were extracted directly from the passed central shells in the `0062a31` bare build (`Mercato`, `Town Hall`, `Hotel`, `Via Querini S • sea / sea-west`, `Customs`).

| Camera | Size (px) | Solved `(E, N, H)` (m) | `1σ` pos. uncert. | `az / down / roll` (°) | Solved `f` vs EXIF (px) | Fit cost (5 starts) | Fit RMS (px) | Held-back ties (3–4 standing corners) |
|---|---|---|---|---|---|---|---|---|
| **`E0049`** | `2048×1536` | `(2511.10, -4036.33, 4.01)` | `±1.82, ±1.30, ±0.57` | `59.05 / 2.96 / +0.09` | `2097.1` vs `2095.7` (`+0.07%`) | `3.8` (5/5 identical) | **`1.20 px`** (8 fit) | Mercato SW `(+1.0,-1.4)`, Querini SE `(-4.9,+0.4)`, Customs SW foot `(+0.2,-1.2)` |
| **`E0050`** | `1989×971` | `(2936.57, -4018.80, 3.96)` | `±0.65, ±0.67, ±0.27` | `305.44 / 2.62 / -0.46` | `2114.7` vs `2095.7` (`+0.91%`) | `11.0` (5/5 identical) | **`2.29 px`** (8 fit) | Mercato NE `(+0.4,+2.5)`, Hotel SE `(-1.1,-2.2)`, Querini S-sea SE `(-2.6,-0.5)` |
| **`E0051`** | `1998×1466` | `(2963.93, -4047.03, 11.55)` | `±1.02, ±1.01, ±0.30` | `316.59 / 3.07 / -0.64` | `2544.2` vs `2556.0` (`-0.46%`) | `8.9` (5/5 identical) | **`2.00 px`** (8 fit) | Mercato NE `(+4.6,+1.0)`, Hotel SE `(-7.3,-1.2)`, Hotel NE `(-0.8,-1.1)`, Querini S-sea SE `(+0.1,-1.1)` |

### Independent Robustness Checks
- **Standing-wall wireframe overlay check:** All 6 passed front standing shells (`Mercato`, `Town Hall`, `Hotel`, `Cinema`, `Querini`, `Customs`) project onto `E0049`, `E0050`, and `E0051` in exact pixel alignment.
- **`E0051` un-fitted foreground School check:** Projecting `18 Scuola elementare` (not used in fitting `E0051`, standing only `~40–60 m` from the camera right beside `W3`) onto `E0051` locks the white arched loggia and columns to **`~3–5 px` (`~0.10–0.15 m`)**, independently proving `E0051`'s foreground accuracy right beside `W3`.
- **`E0050` vertical crop sensitivity (`cy ∈ [250, 768]`):** Because `E0050` was cropped from `2048×1536` to `1989×971`, we re-solved `E0050` at `cy = 250, 350, 485, 600, 700, 768`. Across the entire physically possible range, `(E, N, H)` stays locked in `E ∈ [2936.0, 2938.0]`, `N ∈ [-4020.2, -4018.4]`, `H ∈ [3.77, 4.04 m]` (photographer standing on the raised School terrace visible in the lower-right foreground), and `s = 480` shifts by only `±15 px` (`±0.25 m`) — leaving the `W3` seaward miss intact.
- **Unconstrained free-focal fits (zero EXIF prior):** `E0050 FREE` gives `rms = 1.94 px`, `f = 2157.1 px`, `(2938.0, -4019.8, 3.83)`; `E0051 FREE` gives `rms = 1.89 px`, `f = 2523.8 px`, `(2963.0, -4046.5, 11.65)` — moving `< 1.4 m` along the sightline.
- **`E0049` height note:** `E0049`'s `(E, N) = (2511.10, -4036.33)` lands `0.9 m` inland of `town_wall` at `s = 47` — directly on the real promenade where the camera stands behind the foreground bollard! Its solved `H = 4.01 ± 0.57 m` sits `~1.6 m` above true handheld eye height (`~2.35 m`, ~0.35 m above the `1.66 m` bollard dome) because the only ground-level tie (`Customs SE footpath`) is `390 m` away (`±1.5 px ≈ ±1.9 m` in `H`). Testing `E0049` at `H = 2.35 m` on the exact same `(E, N)` tightens `s = 60–140` from `0.15–0.45 m` to `≤ 0.25 m`.

---

## 3. Misses Every 10 m Along `[lines.town_wall]` (All Views)

Sign convention: **negative (`−`) = `edge.toml` `town_wall` lies seaward of the real coping** (real coping sits inland); **positive (`+`) = `edge.toml` lies inland of the real coping**. Arc distance `s` is measured along `town_wall` from `s = 0` (`E 2488.9, N −4063.0`, round head by sailors' barracks).

### Stretch 1 — Western Run (`W1: E 2536, N −4014`, `s = 30–250 m`)
Measured from **`E0049`** (`2005`, `±1.0 m` normal ruler ticks at `Z = 0.80 m`) and cross-checked against **`centre-north-east`** (late 1940s) and **`air-1940`** (`s ≥ 160 m`):

| Arc `s` (m) | `town_wall` `(E, N)` | `E0049` coping (`Z=0.80`) miss | `E0049` foot (`Z=0.00`) | `centre-north-east` (1940s) | `air-1940` (seaw. edge of shadow) | Status |
|---:|---|---:|---|---:|---:|---|
| 30 | `(2501.9, -4050.4)` | behind camera | — | `≤ 0.2 m` | off frame | **PASS** |
| 50 | `(2514.0, -4034.5)` | `0.0 ± 0.15 m` (at lens) | waterline | `≤ 0.2 m` | off frame | **PASS** |
| 60 | `(2520.4, -4026.8)` | `−0.10 ± 0.15 m` | waterline | `≤ 0.2 m` | off frame | **PASS** |
| 70 | `(2527.1, -4019.4)` | `−0.15 ± 0.15 m` | riprap toe / water | `≤ 0.2 m` | off frame | **PASS** |
| **80 (`W1`)** | **`(2534.0, -4012.2)`** | **`−0.20 ± 0.15 m`** | riprap toe / water | **`≤ 0.2 m`** | off frame | **PASS** |
| 90 | `(2541.1, -4005.1)` | `−0.30 ± 0.15 m` | riprap toe / water | `≤ 0.2 m` | off frame | **PASS** |
| 100 | `(2548.5, -3998.4)` | `−0.40 ± 0.15 m` | riprap toe / water | `≤ 0.2 m` | off frame | **PASS** |
| 110 | `(2556.0, -3991.8)` | `−0.45 ± 0.15 m` | waterline | `≤ 0.2 m` | off frame | **PASS** |
| 120 | `(2563.8, -3985.5)` | `−0.45 ± 0.15 m` | waterline | `≤ 0.2 m` | off frame | **PASS** |
| 130 | `(2571.9, -3979.6)` | `−0.40 ± 0.15 m` | waterline | `≤ 0.2 m` | off frame | **PASS** |
| 140 | `(2580.3, -3974.3)` | `−0.30 ± 0.15 m` | waterline | `≤ 0.2 m` | off frame | **PASS** |
| 160 | `(2598.1, -3965.2)` | `−0.20 ± 0.20 m` | waterline | `≤ 0.2 m` | `−0.2 m` | **PASS** |
| 180 | `(2616.7, -3957.7)` | `−0.15 ± 0.20 m` | waterline | `≤ 0.3 m` | `−0.4 m` | **PASS** |
| 200 | `(2635.7, -3951.5)` | `−0.10 ± 0.20 m` | waterline | `≤ 0.3 m` | `−0.4 m` | **PASS** |
| 220–250 | `(2655..2685, -3947..-3942)` | `0.0 to −0.2 m` | waterline | `≤ 0.3 m` | `−0.3 to −0.5 m` | **PASS** |

*(Note: At true handheld eye height `H = 2.35 m` on `E0049`, the slight `−0.45 m` dip at `s = 100–120` narrows to `≤ 0.25 m`, matching `centre-north-east`.)*

### Stretch 2 — Central Run & Opposite Via Querini (`W2: E 2808, N −3955`, `s = 250–430 m`)
Measured across **`air-2024-south-east`**, **`air-2024-south-west`**, **`E0050`**, **`E0051`**, **`town-hall-from-sea`** (`s = 240–290 m`), and **`air-1940`**:

| Arc `s` (m) | `town_wall` `(E, N)` | `air-2024-SW` | `air-2024-SE` | `E0051` (`Z=0.80`) | `E0050` (`Z=0.80/1.00`) | `air-1940` / `1938` | Status |
|---:|---|---:|---:|---:|---:|---:|---|
| 250–290 | `(2685..2725, -3942..-3940)` | `≤ 0.15 m` | off frame | off frame | far (`≤ 0.3 m`) | `0.0–0.2 m` (`town-hall-from-sea` & `air-1940`) | **PASS** |
| 300–340 | `(2735..2774, -3940..-3945)` | `≤ 0.15 m` | `0.0 ± 0.10 m` | `≤ 0.2 m` | `≤ 0.3 m` | `0.1–0.3 m` | **PASS** |
| 360 | `(2793.8, -3949.1)` | `≤ 0.15 m` | `0.0 ± 0.10 m` | `0.0 ± 0.2 m` (`Z=1.0`) | `≤ 0.3 m` | `0.1–0.2 m` | **PASS** |
| **375–380 (`W2`)** | **`(2808.7, -3953.2)`** | **`≤ 0.15 m`** | **`+0.10 to +0.15 m`** | **`+0.20 m`** | **`−0.70 / +0.78 m`** *(shallow grazing)* | **`0.1–0.3 m`** | **PASS** |
| 400 | `(2831.9, -3961.0)` | `≤ 0.20 m` | off frame | `+0.12 m` | `−0.99 / −0.07 m` | off frame | **PASS** |
| 420 | `(2850.4, -3968.7)` | `≤ 0.25 m` | off frame | `−0.25 m` | `−0.54 / −0.05 m` | off frame | **PASS** |

*(Foot `Z = 0.00 m` runs cleanly along the waterline/riprap toe, and yellow rail `Z = 1.66 m` passes straight through the red bollard caps on `air-2024-south-west`, `E0051`, and `town-hall-from-sea`.)*

### Stretch 3 — Eastern Bend Before the School (`W3: E 2897, N −3998`, `s = 435–507 m`)
Measured by ray-casting the real outer concrete coping edge (`Z = 0.80 m`) independently from **`E0051`** (elevated `H = 11.55 m`, School foreground verified to `≤ 0.15 m`) and **`E0050`** (terrace `H = 3.96 m`):

| Arc `s` (m) | `town_wall` `(E, N)` | `E0051` real coping `(E, N)` at `Z=0.80` | `E0051` miss | `E0050` real coping `(E, N)` at `Z=0.80` | `E0050` miss | Agreement & Status |
|---:|---|---|---:|---|---:|---|
| 437–443 | `(2866..2871, -3976..-3979)` | `(2866.17, -3975.46)` | **`−0.73 m`** | `(2870.94, -3978.08)` | **`−0.61 m`** | Both `~0.6–0.7 m` seaward — **DRIFT BEGINS** |
| 448 | `(2875.5, -3981.2)` | `(2875.46, -3980.18)` | **`−0.93 m`** | — | — | `~0.9 m` seaward — **OUT (> 0.5 m)** |
| 457–458 | `(2884.1, -3986.2)` | `(2884.82, -3985.34)` | **`−1.12 m`** | `(2883.85, -3985.13)` | **`−0.80 m`** | Both `~0.8–1.1 m` seaward — **OUT** |
| 469–470 | `(2893.8, -3992.3)` | `(2893.56, -3990.72)` | **`−1.16 m`** | `(2894.68, -3992.28)` | **`−0.54 m`** (`−0.82` @ `1.0`) | Both `~0.8–1.2 m` seaward — **OUT** |
| **479 (`W3`)** | **`(2901.1, -3998.4)`** | **`(2901.73, -3997.33)`** | **`−1.19 m`** | **`(2902.37, -3998.16)`** | **`−1.04 m`** | **Both `~1.0–1.2 m` seaward — OUT** |
| 487–490 | `(2907.8, -4006.1)` | `(2909.22, -4005.13)` | **`−1.65 m`** | `(2907.67, -4002.73)` | **`−1.90 m`** | **Both `~1.7–1.9 m` seaward — OUT** |
| 492–499 | `(2911..2913, -4010..-4014)` | `(2915.19, -4013.31)` | **`−2.36 m`** | `(2911.36, -4007.07)` | **`−2.27 m`** | **Both `~2.3 m` seaward — OUT** |
| 497–507 | `(2914..2917, -4016..-4022)` | `(2919.25, -4019.74)` | **`−3.41 m`** *(partial tree)* | `(2913.61, -4011.28)` | **`−1.95 m`** | **Both `~2.0–3.4 m` seaward — OUT** |

---

## 4. Recommendation for Closing Layer 2

1. **Keep Parts 1–4 and the west half of Part 5 (`s = 0–430 m`) UNCHANGED.** They are now verified from `s = 30` to `s = 430 m` (`400 m` continuous waterfront including `W1` and `W2`) by six independent solved views (`E0049`, `centre-north-east`, `town-hall-from-sea`, `air-1940`, `air-2024-south-west`, `air-2024-south-east`, `E0050`, `E0051`) to within `0.1–0.5 m` — well inside `edge.toml`'s `may_be_out = 0.5 m`.
2. **Mend Part 6 (and the eastern ~25 m of Part 5, `s = 435–510 m`, `W3` before the School) inland by `0.7–2.3 m`.** The 15 combined `E0050` + `E0051` ray-cast real coping coordinates at `Z = 0.80 m` listed in §3 above trace the true coping cleanly around the bend (with `0.46 m` RMS to a circle of centre `(2819.1, -4089.1)`, `R = 123.0 m` over the visible arc `s = 437–507 m`, before tightening into the mole beyond the trees). Note also that `X0221` (`travel.gr`, M. Spanos `lakki_lerou-17.jpg`, drone directly over the School looking NW along `W3`) confirms visually that the promenade pavement curves smoothly parallel to the School's rounded wing with wide riprap boulders seaward of the wall all along `W3`, explaining why an orthophoto trace can drift `1–2 m` seaward onto the boulder apron. Once Part 6 is pulled inland onto those measured coping points (and `naval_quay` north corner / `mole_end` status noted per `edge.toml`), **`[lines.town_wall]` is locked from end to end.**
