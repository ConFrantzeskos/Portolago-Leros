# Audit of `[hotel]` and `[cinema]` Cards in `pipeline/vision/canon/shells.toml` (`E70`)

**Order:** `film/site/review/briefs/antigravity.md` (27 December 2026, 16:26 UTC), Item 3  
**Branch:** `antigravity/evidence`  
**Target audited:** [`pipeline/vision/canon/shells.toml`](../../../../pipeline/vision/canon/shells.toml) (`[hotel]` lines 17–23 and `[cinema]` lines 25–31, from commit `a8e4b61`).  
**Questions answered:**
1. Is every source named on each card real, and is it said truly what it shows?
2. Is any measured drawing or photograph missing that the evidence desk knows of?

---

## 1. `[hotel]` Card (`shells.toml` L17–23)

### 1a. Verification of Every Named Source & Statement

| Field & Named Source in `shells.toml` | Real? | Accurate about what it shows? / Corrections needed |
|---|---|---|
| `searched`: `"The archive's index"` | **Yes** | Real (`film/site/archive/` + `data/atlas/`). |
| `searched`: `"the pencil sheet and the ground plan"` | **Yes, but underspecified** | **Name both explicitly so they cannot be conflated:** (1) The **pencil sheet** is GAK Leros, reproduced in **Raspollini (2020), `Figura 17` (PDF p. 28)** — and **printed twice by mistake in Raspollini as `Figura 18`** (whose caption wrongly calls it `"pianta pt albergo Roma"`!). It shows ONLY the **1st & 2nd floors of the corner tower (`I° PIANO`, `II° PIANO`) + `PROSPETTO NELLA SEZIONE A-B`** (`4.65 m` wing floor-to-roof, `+0.30` 2nd floor, `8.5 × 8.5 m` tower). (2) The **ground plan (`Pianta del piano terreno`)** is in **Martinoli & Perotti (1999), p. 251** (GAK Rhodes) — `[cinema]` names Martinoli & Perotti p. 251 explicitly, whereas `[hotel]` does not. |
| `searched` / `pictures`: `"the exhibition panels"` / `"exhibition panel 23"` | **Yes** | Real (`https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-23.jpg`). **Caveat to note:** panel 23 is slightly later than `albergo-roma.jpg` (winter 1938–39 to 1940–41) and shows the **white 3-bar emblems already mounted** above both tower doors (`archive-round2.md` §4f, Codex `overlays-codex.md`), whereas `albergo-roma.jpg` shows those panels empty. |
| `searched` / `pictures`: `"L'Italia a Rodi 1946"` (`"albergo-roma.jpg"`, `"square.jpg"`, `"aerial.jpg"`) | **Yes** | Real (*L'Italia a Rodi*, Rome 1946: p. 93 = `albergo-roma.jpg` & `square.jpg`, p. 90 = `aerial.jpg`; also M&P pp. 226, 261, 265). |
| `searched`: `"Pitsinos 2015 for the neighbour's end wall"` | **Yes** | Real (Neilos G. Pitsinos, ETEPAM 2015, `https://issuu.com/aial.leros/docs/n._u_`, documenting the measured party wall & bend between Cinema and Hotel from his 1992–94 pre-restoration survey). |
| `searched`: `"the photographs of the tower restored"` | **Yes, with 1938 caveat** | Real (2017–2021 Phase I structural work & 2025–2026 Phase II restoration: *BauNetz* Aug 2019, `lerosisland.gr`, `dimokratiki.gr`, `lerosnews.gr`, plus 2021 concrete frame photos cited in `hotel.py` L26). **Caveat:** the building suffered 1943 war damage, heavy 1954–55 Greek rebuilding, and full Phase I/II modern reconstruction — modern restored photos cannot be treated as unaltered 1938 fabric. |
| `inferred`: `["The back of the sea wing, which 1940 shows only at an angle", "Doors and windows of the court on the ground floor"]` | **Mostly accurate; one refinement** | In `overlay-hotel-cinema-1940-print.jpg`, the **east/north-east ground-floor courtyard wall IS partly visible** (two dark ground-floor openings clearly appear beneath the upper courtyard windows); only the **south-west/west courtyard ground floor** (back of the sea wing and recessed shadow side) is hidden. Refine to: *"Doors and windows on the hidden sides of the court's ground floor."* |
| `off`: `"Depth of the sea front behind the tower: 1.9 m by the photographs, 1.5 m on the printed plan. Built as photographed"` | **Needs update after `E68`** | Update `off` and `judged` with the `E68` visual findings (`judge-hotel-cinema.md`: `antigravity = "hold"` — curved NW inner courtyard corner in 1940, tall wing balcony rails on both wings, sea-wing upper door heads low & bays 3–4 + both oculi slightly left, sea-wing coping slightly low by tower). |

### 1b. Missing Photographs and Drawings for `[hotel]` That We Know Of

1. **HIGH VALUE — Missing straight-on 1944–1949 seafront photograph:** **AIAL exhibition panel 24 (`https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-24.jpg`; same exposure on *The Leros Way* `https://the-leros-way.com/wp-content/uploads/2023/12/cinema-5.jpg`)** — already listed in `canon/photographs.md` L10, **missing from `[hotel]` `pictures` and `solved`!** This is the **only** straight-on elevation photograph of the entire 6-bay south-east seafront of *Albergo Roma* from the harbour (showing all 6 ground portico bays, all 6 first-floor balconies, all 4 oculi, coping, tower, and the Mercato tower behind it — directly testing the sea-wing door/oculus horizontal spacing flagged in `E68`!).
2. **HIGH VALUE — Missing c. 1938–1940 west-front ground photograph:** **Greek News Agenda (`https://www.greeknewsagenda.gr/wp-content/uploads/sites/2/2023/09/Municipality_and_Albergo_Roma.jpg`, `1200 × 783`)** — clean ground photograph across *Piazza Littoria* showing *Albergo Roma*'s entire west (square) front (tower + all 3 paired-window bays + ground portico) beside the Town Hall. Not in `[hotel]` `searched` or `pictures`.
3. **Missing c. 1939–early 1943 wide square photograph:** **AIAL 80th Battle of Leros booklet (2023), p. 11 top (*"Piazza Littoria"*, `https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3.pdf#page=11`)** — wide ground view of the west front and tower from across the square.
4. **Source of the uncredited `"2002"` red-coping photo (`hotel.py` L33–34):** **Raspollini (2020), `Figura 19` (PDF p. 30, *"Hotel Roma, vista dalla ex piazza Littoria, fotografie 1930, 2002 e oggi"*)** — plus pre-restoration CC0 photos on Wikimedia Commons (`File:Lakki_2005_01.jpg`–`11.jpg`, 13 Oct 2005, documenting the 1954–55 altered state) and modern harbour view **SAH (Nov 2025) Fig. 24 (`https://sah.org/wp-content/uploads/2025/11/24_Elfallah_Amalie_SAHfellow_R4-2-Large.jpg`)**.
5. **Known offline measured drawings (not in repo / not published online — log so they are never missed):**
   - **Greek Ministry of Culture (`ΥΝΜΤΕΔ`, Rhodes) 2016–2022 measured pathology & restoration survey drawings** of Hotel Leros / *Albergo Roma* (referenced in `culture.gov.gr` 18 Apr 2022 & Decision `Α.Π. 412910 / 15-09-2026`).
   - **At least three 1934–1937 archival design variants** of the combined Hotel–Cinema complex reported in GAK Leros / GAK Rhodes (`lerosisland.gr`; Pitsinos 2015, p. 1).

---

## 2. `[cinema]` Card (`shells.toml` L25–31)

### 2a. Verification of Every Named Source & Statement

| Field & Named Source in `shells.toml` | Real? | Accurate about what it shows? / Corrections needed |
|---|---|---|
| `searched`: `"The archive's index"` | **Yes** | Real (`film/site/archive/{cinema-door.jpg,square.jpg,aerial.jpg,plan-1934.jpg}`). |
| `searched`: `"Martinoli and Perotti pp. 250 and 251"` | **Yes** | Real: p. 250 = `cinema-door.jpg` (1:50 front entrance elevation & details `A`/`B`, showing unbuilt rectangular piers & unbuilt carved frieze/lettering); p. 251 = ground plan (`15.00 m` hall width, drawing only 3 street-side exits vs 5 built, wider `1.3 m` portico piers, and unbuilt porch ticket booths & rear boxes). |
| `searched` / `solved`: `"the restorers' survey of 1994 in Pitsinos 2015"` | **Yes** | Real (Neilos G. Pitsinos, ETEPAM 2015, `https://issuu.com/aial.leros/docs/n._u_`, Figs. 17–32 pre-restoration measured survey & Figs. 38–46 restoration drawings: `41.10 × 15.15 m`, `19 m` with portico, `~11 m` avg. height, 5 exits per side, slanted rear wall, 3 dressing-room levels; field trenches began Aug 1992, survey drawings completed 1994). |
| `searched`: `"the exhibition panels"` | **Real, BUT UNUSED in `solved` & `pictures`!** | **Major omission:** `[cinema]` lists `"the exhibition panels"` under `searched`, yet **neither AIAL panel 19 nor AIAL panel 24 appears in `solved` or `pictures`!** See §2b #1–2 below — panel 19 is the **only** 1930s close-up ground view of the entire east/south street flank! |
| `searched` / `pictures`: `"The Leros Way's prints"` / `"The Leros Way, the front from the hotel's side"` (`"the photograph from the hotel's side after the raids"`) | **Yes** | **Verified directly by eye** (`https://the-leros-way.com/wp-content/uploads/2023/12/cinema-3.webp`): post-1943 shrapnel-pocked west curve of the drum with a filled street crater, showing the west portico entrance bay joining the hotel, the pierced honeycomb ventilation grille, dark plinth, curved entrance canopy, two round columns, 5 curved steps, and lower portal arch (**note:** top roof coping is cropped off above the arch). *(Bonus: right background also clearly shows the NW curved corner of `upper_shops`!)* |
| `pictures`: `"two private photographs of today"` | **Allowed by `layers.md`** | Permitted under `layers.md` ("Private photographs may be used as a check and never enter this repository. Only the result is written down, as 'a private photograph of today'"). Cannot be verified independently by the evidence desk. |
| `inferred`: `["Depth of the light well at the back, which is on a plan of unknown date and isn't built", "Two round lights high in the back wall on the restorers' drawings, which no photograph shows and which aren't built"]` | **Accurate, with one Pitsinos footnote check** | Fair to keep both unbuilt if no 1938–40 photograph shows them, **but note for the record:** Pitsinos (2015, p. 4) explicitly states that **circular dressing-room portholes were walled up post-war** (and that the rear north wall had a separate entrance plus a low-ceilinged basement opening walled up post-war). Verify whether those two high round lights sit on Pitsinos's 1994 *as-found survey* (reflecting physical traces of walled-up 1938 openings) or only on his *restoration* elevations. |
| `off`: `"Openings of the side portico 0.1 m. Today's coping is 0.75 m higher than in 1938, the canopy shorter at both ends and the west grille lower, so the edges are meant to miss there"` | **Needs update after `E68`** | Update `off` and `judged` with `E68` findings (`judge-hotel-cinema.md`: `antigravity = "hold"` — front drum niche three upper slits, outer jambs, and central arch left edge shifted right on `square.jpg`; proud rectangular panel above south canopy missing modelled left/top edges in 1940; front canopy nose projecting slightly too far left/outward). |

### 2b. Missing Photographs and Drawings for `[cinema]` That We Know Of

1. **HIGHEST VALUE — Missing 1930s close-up ground photograph of the entire south/east street flank (+ 2025 repeat!):**
   - **AIAL exhibition panel 19 (`https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-19.jpg`)** AND ***The Leros Way* "Then & Now" card `20.webp` (`https://the-leros-way.com/wp-content/uploads/2024/10/20.webp`, `"1937"` vs `"2025"`)**.
   - **What it shows:** Ground-level view looking east along the side street directly along the **entire street flank of Cinema-Teatro Roma**: all **5 dark exit bays** under the projecting **side canopy**, the **proud bright white rectangular wall panel** rising above the canopy (directly confirming our `E68` catch on `overlay-hotel-cinema-1940.jpg`!), **both stacked round oculi**, all **3 stacked rear-right rectangular windows**, the **original 1938 coping height** (and in `20.webp`'s `2025` half, the exact post-restoration raised coping & walled-in exits!).
   - **Why it matters:** This is the **single best ground photograph of the Cinema's long flank in existence**, and it is currently absent from `[cinema]` `solved` and `pictures` (and from `canon/photographs.md` L13)!
2. **Missing 1944–1949 bombed shell beside Hotel:** **AIAL exhibition panel 24 (`https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-24.jpg`)** / ***The Leros Way* `cinema-5.jpg` (`https://the-leros-way.com/wp-content/uploads/2023/12/cinema-5.jpg`)** — straight-on seafront view showing the Cinema's front drum and bombed west wall (with the lost west portico and ground-floor west openings visible) directly beside *Albergo Roma*. Listed in `canon/photographs.md` L10, missing from `[cinema]` `pictures`.
3. **Uncropped wider print of `square.jpg`:** ***The Leros Way* `cinema-roma-1-e1702807334381.jpg` (`https://the-leros-way.com/wp-content/uploads/2023/12/cinema-roma-1-e1702807334381.jpg`)** — extends significantly further left than `film/site/archive/square.jpg`, showing the two stacked round portholes of the seaward *Casa Littoria* wing and clearly revealing the **white 3-bar emblem already mounted on Albergo Roma's tower** in this shot.
4. **Missing wide 1939–1943 square print:** **AIAL 80th Battle of Leros booklet (2023), p. 11 top (*"Piazza Littoria"*, `https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3.pdf#page=11`)** — catches the Cinema drum at right alongside Hotel and Town Hall.
5. **Pre-restoration sequence & public-domain modern checks (for verifying what changed vs stayed unaltered):**
   - **Pitsinos (2015) Figs. 7–16** (`https://issuu.com/aial.leros/docs/n._u_`): 1948 post-demolition ruins, 1952–54 repairs, 1966–2002 open-air cinema state, and 1992–2005 pre-restoration survey photographs.
   - **Raspollini (2020), `Figura 16` (PDF p. 27, *"cinema teatro G. Puccini, prospetto lungomare, fotografie 1930 2002 e oggi"*)** — the published source of the `"2002"` red-paint trace cited in `cinema.py` L36.
   - **Wikimedia Commons `File:Cinema_anni_Trenta_a_Lakki,_a_Leros.jpg` (10 Oct 2025, CC0, Luca Aless)** and ***The Leros Way* `Cinema-in-Lakki-e1702809907486.webp`** (clean modern restored front + south flank).
6. **Known archival drawings cited in Pitsinos (2015) (offline at GAK Rhodes — relevant to Layer 6 Rooms & verification of unbuilt elements):**
   - **Pitsinos Figs. 2, 3, 5, 6** (earlier 1st & 2nd GAK Rhodes complex design variants), **Fig. 23** (foundation strip-footing detail), and **Fig. 37 + p. 5 fn. 24** (two alternative longitudinal auditorium ceiling sections — one with 5 transverse 55 cm sandblasted-glass lighting strips, one without; plus foyer false-ceiling profile).

---

## 3. Summary Checklist for Updating `canon/shells.toml`

1. **`[hotel]`:**
   - Spell out `"the pencil sheet (GAK Leros, Raspollini Fig. 17 [duplicated as Fig. 18]) and the ground plan (Martinoli and Perotti p. 251)"`.
   - Add **AIAL panel 24 (`mostra_razion.-24.jpg`)**, **Greek News Agenda `Municipality_and_Albergo_Roma.jpg`**, and **AIAL Battle 80 p. 11** to `searched` (and add panel 24 + GNA to `pictures` when re-solving sea-wing oculi/doors and west wing!).
   - Note that **panel 23** shows the later mounted 3-bar tower emblems while `albergo-roma.jpg` shows empty panels.
   - Refine `inferred` court ground floor to *"hidden sides of the court's ground floor"* (east court ground-floor openings show in 1940).
   - Log the offline **2016–2022 `ΥΝΜΤΕΔ` restoration survey** and **3 archival variants** as known unretrieved drawings.
2. **`[cinema]`:**
   - Add **AIAL exhibition panel 19 (`mostra_razion.-19.jpg` / *The Leros Way* `20.webp`)** to `solved` and `pictures` — it is the **best 1930s ground photograph of the entire street flank** (confirming the proud white wall panel, 5 exits, side canopy, both oculi, 3 rear windows, and original 1938 coping height)!
   - Add **AIAL exhibition panel 24 (`mostra_razion.-24.jpg` / `cinema-5.jpg`)** to `pictures` (bombed west wall & front beside Hotel).
   - Note the uncropped `cinema-roma-1` print of `square.jpg`, Raspollini `Fig. 16` (`2002` red-paint trace), and verify whether the two rear round lights sit on Pitsinos's 1994 *as-found* survey (given Pitsinos p. 4's note on post-war walled-up dressing-room portholes).
