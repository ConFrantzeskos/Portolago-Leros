# Whole town, 29 December · independent blind review by Antigravity

**Method and blind protocol:** Written **strictly blind** on 29 December 2026 in response to [`whole-29-questions.md`](whole-29-questions.md) — **before** opening `bare-29.md`, Codex's `322` vote, `strips-29.md`, `open.md`, or commit `faa2aab`.

1. **Plain upper halves read and locked first:** Every pixel coordinate and uncertainty below for `whole-29-air.jpg` (`y < 4256`), `whole-29-square.jpg` (`y < 1648`), `whole-29-hotel.jpg` (`y < 4216`), and local `O0619` (`centre-before-the-raids`) was measured on gridded plain-only crops and logged locally before viewing any pixel of the lower overlay halves.
2. **Local bare build (`0062a31`):** Our machine (15 GiB RAM, 4 vCPUs, Blender 4.5.18 headless) built the mended bare central town from `origin/claude/eloquent-lamport-3ip2o5` at `0062a31` (`town.py -- bare_centre.blend bare townhall cinema hotel querini customs villas`, `2,239` objects, `1.9 GB`, peak render RAM `6.1 GB`) to produce the strictly local `O0619` overlay (`6000 × 6760`, `times=4`), the two Q3 north-east clay renders, a Piazza Littoria clay view, and a mended Layer 3 clay view of the villa streets and gardens. *(No copy of `O0619` or its overlay enters this repository.)*
3. **Sheet scales (`px/m` at `times=4`, from `pipeline/vision/canon/cameras.json`):**
   - `air-1940` (`6440 × 4256` plain): sea wall west `28.5–32.9 px/m`, sea wall east `39.4 px/m`, Mercato kerb `37.1 px/m`, Via Querini `38.8 px/m`, Customs south front `49.2 px/m`.
   - `square` (`3328 × 1648` plain): Town Hall feet `47.0 px/m`, Hotel feet `58.2 px/m`, Cinema front steps `112.5 px/m`.
   - `hotel-1938` (`8216 × 4216` plain): Hotel left wing `447.6 px/m`, Hotel right wing `240.5 px/m`.
   - `centre-before-the-raids` (`O0619`, `6000 × 3376` plain at `4×`): Mercato kerb `39.4 px/m`.

*(Note on compass axes in `air-1940`, `az = 280.9°` looking west: **left = south/bay**, **right = north/inland**, **up = west**, **down = east**.)*

---

## 1. Sea wall runs and Mercato kerbs (`air-1940` and local `O0619`)

### A. Two outside runs of the sea wall on `air-1940` (distinguishing shadow, railing, rock, and wall)

- **West run (north-west / upper-left in image, `y = 300..1200`, opposite Hotel/Town Hall down to main jetty at `y ≈ 1420`; scale `28.5–32.9 px/m`):**
  - **Plain print reading:** Three distinct parallel bands run along the arc: (i) a ragged pale boulder/riprap toe apron `60–110 px` seaward (left) meeting dark bay water; (ii) a **sharp, continuous dark curved line** — the cast shadow of the sea-wall parapet/railing onto the seaward crest — tracing the true outer wall edge at `(x=685±10, y=300)`, `(782±8, 500)`, `(815±8, 600)`, `(840±8, 700)`, `(855±8, 800)`, `(862±10, 1000)`, `(838±12, 1200)`; (iii) a pale sunlit promenade strip `~55–65 px` wide inland (right) of that dark line.
  - **Lower overlay test (prediction vs. plain):** The model's outer sea-wall coping (right edge of the modelled red boulder bank) lies systematically **seaward (left)** of the dark railing/parapet shadow line:
    - `y = 500`: model `x = 755` vs. plain `782 ± 8` → **`−27 px` (`0.95 m` seaward)**
    - `y = 600`: model `x = 787` vs. plain `815 ± 8` → **`−28 px` (`0.95 m` seaward)**
    - `y = 800`: model `x = 835` vs. plain `855 ± 8` → **`−20 px` (`0.65 m` seaward)**
    - `y = 1000`: model `x = 845` vs. plain `862 ± 10` → **`−17 px` (`0.54 m` seaward)**
    - `y = 1200`: model `x = 822` vs. plain `838 ± 12` → **`−16 px` (`0.49 m` seaward)**
  - The modelled stone bank (`stones.py`) tracks the real pale riprap apron and its two gaps (`y = 820..900` landing and `y = 1420` jetty) well in shape, shifted seaward with the wall.
- **East run (south-east / lower-left in image, `y = 1500..2600`, south of main jetty past Via Querini; scale `39.4 px/m`):**
  - **Plain print reading:** No continuous dark railing shadow is distinguishable along this run. Directly south of the jetty (`y = 1500..1750`), a bright sloped stone/riprap strip borders the water (`outer edge x = 630±12@1600`, `565±12@1700`), while from `y = 1900` to `2600` a narrow pale coping strip separates dark water (left) from darker tarmac (right) at `(415±15, 2000)`, `(315±15, 2200)`, `(215±15, 2400)`, `(120±18, 2600)` (soft/invisible near the left margin below `y = 2700`).
  - **Lower overlay test:** South of the jetty the sign flips — the model's outer coping sits **inland (right)**:
    - `y = 1600–1700`: model outer wall at `x = 665` (`y=1600`) and `615` (`y=1700`) sits along the *inland* edge of the pale riprap band (real wall miss here `~10 px` / `0.25 m`, because the seaward bright band is riprap rock).
    - `y = 2000`: model `x = 455` vs. plain `415 ± 15` → **`+40 px` (`1.0 m` inland)**
    - `y = 2200`: model `x = 348` vs. plain `315 ± 15` → **`+33 px` (`0.84 m` inland)**
    - `y = 2400`: model `x = 232` vs. plain `215 ± 15` → **`+17 px` (`0.43 m` inland)**
    - `y = 2600`: model `x = 118` vs. plain `120 ± 18` → **`−2 px` (`0.05 m`, spot on)**

### B. Mercato north kerb and returns (`air-1940` and local `O0619`)

- **On `air-1940` (scale `37.1 px/m`):**
  - **North kerb before the Mercato** (right side of Mercato, facing the broad northern avenue):
    - Plain: `(x=4080±10, y=670)` → `(4220±10, 820)` → `(4380±10, 1030)`.
    - Overlay: `(4090, 670)` (**`+10 px` / `0.27 m`**), `(4222, 820)` (**`+2 px` / `0.05 m`**), `(4380, 1032)` (**`+2 px` / `0.05 m`**). Tight fit.
  - **East return** (bottom front of Mercato facing the Via Querini block):
    - Plain: SE corner `(4380, 1030±10)`, east-centre `(4000, 1165±8)`, mid-east `(3700, 1205±8)` (occluded by dark tree `x = 3780..3900`), SW rounded corner `(3420, 1185±8)`.
    - Overlay: SE corner `+2 px` (`0.05 m`), east-centre `y = 1170` (**`+5 px` / `0.13 m`**), mid-east `y = 1218` (**`+13 px` / `0.35 m`**), SW corner `y = 1205` (**`+20 px` / `0.54 m`** east/down).
  - **South/SW return** (left side facing Cinema/palm): visible from `(3290, 1000±10)` to `(3420, 1185±8)`; north-west flank behind the palm (`x = 3200..3360`) and the west rear flank behind the upper roof are **invisible / occluded**. Overlay tracks the visible SW arc cleanly (`~10–15 px` / `0.27–0.40 m`).
- **On local `O0619` (`centre-before-the-raids`, `6000 × 3376` at `4×`, scale `39.4 px/m` at Mercato):**
  - **Mercato's own north kerb** (grazing/foreshortened along the north flank): plain `(3320, 1008±12)` → `(3680, 1100±12)`; local overlay `(3320, 1000)` → `(3680, 1100)` → **`0–8 px` (`0.00–0.20 m`)**.
  - **Mercato east return:** only a short sunlit strip is visible between the shopfront and foreground block (`x = 3380..3660, y = 1120..1160`); local overlay sits within **`5–10 px` (`0.13–0.25 m`)**. West and south kerbs of the Mercato are **invisible / occluded** behind the foreground blocks.
  - **Broad northern avenue kerb** sweeping east from the Mercato: plain `(3520, 1000±12)` → `(4000, 1215±12)` → `(4400, 1420±12)`; local overlay `(3520, 1005)` (`+5 px`) → `(4000, 1190)` (`−25 px`) → `(4400, 1380)` (**`−40 px` / `~1.0 m` north/uphill** near the right margin), while the curved foreground corner kerb (`x = 4200..4400, y = 1500..1700`) fits within `5–15 px`.

---

## 2. What meets the ground at the five buildings (and cross-exposure tests)

1. **Hotel (`square` `58.2 px/m`, `hotel-1938` `240.5–447.6 px/m`, `air-1940` `28.7 px/m`):**
   - **Plain prints:** Inside all arcade bays on all three exposures is **pitch-black shadow** — interior thresholds and arcade floors are **invisible**. What is measurable is the outer pier plinth/foot meeting the pale apron/paving, plus the separate outer kerb line. On `hotel-1938` right wing (`x = 5300..8000`), protruding stone plinth blocks sit cleanly at the foot of each white pier (`x=5920: y=3975±8`; `6560: 3945±8`; `7100: 3925±8`; `7660: 3905±8`) above a sunlit arcade apron bounded by a distinct outer paving kerb/step along `y = 4110–4130 ± 15`. On `hotel-1938` left wing (`x = 600..3900`), a continuous dark low step/base band (`y = 3950..4075`) meets bright square paving sharply at `y = 4065–4080 ± 10`. On `square`, a parked car blocks `x = 415..575`; clear pier feet sit at `(50, 1376±8)` and `(300, 1372±8)`.
   - **Overlay & cross-exposure test:**
     - On **`hotel-1938` right wing (`240.5 px/m`)**: vertical fit of all four pier plinth bases is **sub-3 cm** (`model y = 3968, 3942, 3922, 3902` → **`−3 to −7 px` = `0.01–0.03 m`**!), and on the left wing (`447.6 px/m`) the outer step line matches within `10–25 px` (`0.02–0.06 m`). **However, the model's outer footpath kerb along the right wing sits `70–165 px` closer to the building than the print's real outer kerb** (`y=4045` vs. `4115` at `x=6000`; `4000` vs. `4120` at `7000`; `3960` vs. `4125` at `8000`) and draws a **spurious rounded kerb corner at `(x=6150, y=4050)`** where the plain print runs straight!
     - On **`square` (`58.2 px/m`)**: model Hotel pier feet/footpath sit at `y = 1345..1355` vs. plain `1372–1376 ± 8` → **`17–25 px` (`0.29–0.43 m`) HIGH** (whereas on `air-1940` at `28.7 px/m` they match within `−7 to −12 px` / `0.24–0.42 m`).
2. **Town Hall (`square` `47.0 px/m`, `air-1940`):**
   - **Plain print (`square`):** Interior portico bays are pitch black (invisible). Sunlit outer pier feet meet the square paving cleanly at `(585, 1378±8)`, `(710, 1380±6)`, `(820, 1382±6)`, and `(1365, 1388±6)` (palm trunk base at `(1100, 1380±8)`; car blocks `x = 1220..1330`). On `air-1940`, the ground floor is mostly occluded by the palm and foreground wing.
   - **Overlay (`square`):** Model pier bases / ground edge sit at `y = 1358, 1362, 1368` (left) and `1375` (right) → systematically **`10–20 px` (`0.21–0.43 m`) HIGH** across the whole front. *(Note also: the older two-storey house immediately west of the lost wing on `air-1940`, `x = 1000..1200, y = 100..300`, carries no model lines yet.)*
3. **Cinema (`square` `112.5 px/m`, `air-1940`):**
   - **Plain print (`square`):** Clearly distinguishes **four curved white entrance steps** (`x = 2320..3080`, left end blocked by car `x = 2050..2380`) from the **dark grey smooth plinth** wrapping the right drum (`x = 3000..3300`): top doorway threshold `(2400, 1438±6)` to `(2950, 1468±6)`; bottom step nose meeting paving `(2400, 1495±6)` to `(3050, 1538±6)`; right drum plinth base `(3200, 1540±6)` (plinth top `y = 1460`). On `air-1940`, the west drum foot lies in deep canopy shadow (`1400, 1515±15`) and the south flank base is hidden behind Via Querini's north block.
   - **Overlay (`square`):** Top threshold sits at `y = 1420..1448` (**`18–20 px` / `0.16–0.18 m` HIGH**); bottom step nose at `y = 1482..1525` (**`13 px` / `0.12 m` HIGH**); right drum plinth base at `y = 1538` (**`−2 px` / `0.02 m`, dead-on**, though plinth top `y = 1445` is `15 px` / `0.13 m` high).
   - **Solid red horizontal band across Piazza Littoria on `whole-29-square.jpg` (`y = 1425..1490, x = 650..2050`):** Inspected in local clay (`clay_square.png`): Piazza Littoria has no vertical cliff in the middle of the square — the band is a grazing-angle projection of a low paving/step edge across the front of the square viewed nearly edge-on from `H = 2.7 m`.
4. **Customs House (`air-1940` `49.2 px/m`):**
   - **Plain print:** Sunlit south front wall foot meets the ground cleanly from `(215, 4145±8)` to `(1015, 4175±8)`, interrupted by two pulled-up boats (`x = 340..570`, `670..990`), flanked by crisp SW and SE protruding white corner plinths/ramps (`x = 115..215, y = 4180±8`; `x = 1015..1130, y = 4195±8`). The east wall foot lies inside deep black cast shadow (invisible except at corners).
   - **Overlay:** All three south-front windows (`x = 330, 625, 920`) and both corner ramps sit **`20–30 px` (`0.41–0.61 m`) LEFT (south)** of the print (SW outer ramp `x = 90` vs. `115`, `−25 px`; SE outer ramp `x = 1100` vs. `1130`, `−30 px`), and the south wall foot runs **`10–15 px` (`0.20–0.30 m`) HIGH** (`y = 4130..4165` vs. `4145..4175`).
5. **Via Querini shops (`air-1940` `38.8 px/m`):**
   - **Plain print:** Outer footpath kerbs are razor-sharp on both blocks. On the **west block**, curved arcade and straight pier feet are visible (`1400, 3060±10`; `2000, 3090±10`; dark doorways invisible inside). On the **east block**, white canvas shop awnings (`x = 2750..3500`) occlude and shadow the true wall foot along the straight front (only the outer kerb at `y = 3175..3195` is readable there), whereas the round SE corner (`x = 3650..4180`) has no awnings and shows crisp pier feet at `(3800, 3095±8)` and `(4000, 3045±8)`.
   - **Overlay:** Best ground-to-building tie on the sheet — west kerbs `0 to +3 px` (`0.00–0.08 m`), east kerbs `0 to +5 px` (`0.00–0.13 m`), visible pier feet `0 to ±5 px` (`0.00–0.13 m`).

---

## 3. Paving breaks visible from the north-east in grey (mended `0062a31` bare build)

Rendered locally with `bench.py clay` from `/tmp/bare_test/bare_centre.blend`:
- **Camera A `(2840, −3810, 102) → (2839, −3820, 2)`, lens 48 (`clay_ne_1.png`):**
  1. **Acute dark slit under the commercial corner house** (top centre): where the acute west corner of the block meets the curving footpath, a narrow dark triangular gap/overhang cuts across the footpath strip.
  2. **Pinch on the SW kerb of the triangular planted island** (lower-left): the outer kerb makes a slight inward kink before the lower bend.
  3. **Carriageway surface:** Continuous and hole-free, showing only faint `1.25 m` mesh grid lines (no open vertical drops in the roadway).
- **Camera B `(2766, −3810, 70) → (2765, −3825, 2)`, lens 44 (`clay_ne_2.png`):**
  1. **Mercato NE step/kerb join (top-right):** Double parallel seam line and two tiny dark gap specks right where the Mercato's outer step/plinth meets the street kerb.
  2. **Inner footpath-to-plot boundary bevel (centre-left & bottom-right):** A faint, continuous angular step line runs `~2 m` inside the rounded street kerbs where the raised footpath meets the eased interior plot surface; the carriageway between the corners is clean.
- **Additional Layer 3 villa check from `0062a31` (`(2655, −3830, 45) → (2678, −3725, 3)`, lens 35, `clay_villas_L3.png`):**
  - **Streets and footpaths around the villas:** Smooth, crisp kerbs and footpaths running cleanly right up to the villa walls (`OLD ROADS LEFT 0 m2`).
  - **Major break in the earth behind the villas:** Stark **pitch-black vertical trenches/voids** run along the east/rear perimeter wall of `villa-02` and across the boundary between `villa-01` and `villa-02`, where the recessed villa garden terraces drop below and fail to close against the surrounding ground mesh.

---

## 4. Separate votes and limiting observations for Layers 0 to 4

*(Grading both the assembled bare surfaces above and the canon tables in `pipeline/vision/canon/{frame,land,edge,streets,places}.toml`; lost buildings kept separate.)*

| Layer | Vote | Limiting observations (assembled surfaces + canon tables) |
|---|---|---|
| **Layer 0 · Frame** (`frame.toml`) | **YES** | Ready to lock. Grid matches PROJ to `0.0001 m`; `ruler.py` proved to `0.007 m`; `esri-2024` shape/scale independently confirmed by `esri-2021`, `kaaf-2024` (`≤0.02 m` sensitivity), and 2021 State survey (constant `0.86 m E, 0.59 m N` datum shift properly documented). |
| **Layer 1 · Land** (`land.toml`) | **NO** | 1. **Open trenches behind the villas (`clay_villas_L3.png`, `0062a31`):** Dark vertical voids along the rear/side garden walls of `villa-01`/`villa-02` where the surrounding earth fails to join the recessed gardens.<br>2. **Quay & square vertical zero unconfirmed:** `QUAY = 0.80 ± 0.30 m` lacks an independent blind second reading (`land.toml` `[quay]`), and Hotel/Town Hall/Cinema feet on `square` all sit systematically `0.12–0.43 m` high. |
| **Layer 2 · Water's edge** (`edge.toml`) | **NO** | 1. **Three ~10 m sea-wall stretches** (`E 2536 N −4014`, `E 2808 N −3955`, `E 2897 N −3998`) still awaiting camera-solved verification against `edge.toml` (resolving prints now delivered in [`seawall-three-antigravity.md`](seawall-three-antigravity.md)).<br>2. **Measured `air-1940` sea-wall residuals:** Model coping sits `0.49–0.95 m` seaward of the dark railing shadow on the west run (`y = 500..1200`) and `0.43–1.0 m` inland of the pale coping strip on the east run (`y = 2000..2400`).<br>3. **`naval_quay` north corner open** (`up to 3.5 m` curved vs. straight in 1943); `mole_end` Grade B (`4.0 m`). |
| **Layer 3 · Streets** (`streets.toml`, judged from mended `0062a31`) | **NO** | Villa streets and footpaths pass cleanly in `0062a31` (`clay_villas_L3.png`), as do Via Querini kerbs (`≤0.13 m`) and Mercato N/SE kerbs (`≤0.27 m`). Held by:<br>1. **Hotel right-wing footpath kerb on `hotel-1938` (`240.5 px/m`) & `clay_square.png`:** Model kerb sits `70–165 px` closer to the building than the print's real outer kerb and adds an unattested rounded jog at `(6150, 4050)`.<br>2. **Mercato SW kerb** (`+20 px` / `0.54 m` on `air-1940`) and **NE avenue kerb drift** (`25–40 px` / `0.6–1.0 m` on `O0619`), plus table margins (`hotel_and_cinema` `1.5 m`, `shore_road` `2.7 m`, `market` Grade B) and the corner-house footpath gap (`clay_ne_1.png`). |
| **Layer 4 · Places** (`places.toml`) | **NO** | **Standing buildings:** Via Querini (`≤0.13 m`) and Hotel right-wing `y` (`≤0.03 m`) fit tightly, but (1) **Customs House** sits `20–30 px` (`0.41–0.61 m`) south on `air-1940` across all three windows and both corner ramps; (2) **Hotel, Town Hall, and Cinema** feet sit `0.12–0.43 m` high on `square`; (3) **no standing building is Grade A yet** (`places.toml` has all built shells at Grade B, with `palazzina-09` and `workers-12` Grade C at `2.0 m`, `rifugio` Grade D at `3.0 m`, and `z_out = 0.6–1.5 m` across 10+ outlying buildings).<br>**Lost buildings (separate):** Older two-storey house west of Town Hall's lost wing is not yet in `places.toml` (visible bare on `air-1940`); `club` is Grade C (`4.0 m`, no `z_out`); `balilla` is Grade A in plan (`1.2 m`, no `z_out`). |
