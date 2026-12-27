# Portolago Blind Survey — Documentary & Primary-Plan Evidence (Layers 0–4)

*Prepared blindly by the Evidence Desk (Antigravity, branch `antigravity/evidence`) on 27 December 2026 under [`pipeline/vision/standards/verified.md`](../../../../pipeline/vision/standards/verified.md), [`pipeline/vision/standards/layers.md`](../../../../pipeline/vision/standards/layers.md), and [`film/site/review/briefs/survey.md`](../briefs/survey.md). Companion coordinate & elevation table: [`film/site/review/survey/antigravity.csv`](../survey/antigravity.csv).*

> **Blindness declaration:** Until this report and `survey/antigravity.csv` are pushed, the Evidence Desk did **not** open `pipeline/vision/town.py`, `pipeline/vision/streets.py`, `pipeline/vision/shore.py`, any building's `SITES`, `pipeline/atlas/build.py`, `pipeline/vision/canon/`, or `film/site/review/survey/codex.*`. Only raw archival scans (`film/site/archive/*`), raw GIS files (`data/island/microsoft/footprints.geojson`, `data/island/osm/`, `data/island/copernicus/leros-dsm.tif`), external public sources opened directly, and the two authorised tools (`pipeline/atlas/grid.py`, `pipeline/vision/ruler.py`) were used.

---

## 0. Tool & Ruler Self-Tests (per `verified.md`)

Before recording any number, every measurement road used here was tested on a known ground truth:

1. **Grid & Esri imagery ruler (`python3 pipeline/vision/ruler.py test`, run on this Linux VM with `pyproj` installed):**
   - `square of   60 m: nine marks found, the worst 0.000 m from its place`
   - `square of  120 m: nine marks found, the worst 0.001 m from its place`
   - `square of  300 m: nine marks found, the worst 0.007 m from its place`
   - `square of  800 m: nine marks found, the worst 0.007 m from its place`
   - `the grid itself against PROJ: 0.10 mm at the most` → **`THE RULER IS TRUE`** (`verified`, Grade B).
2. **Coordinate inverse round-trip (`grid.utm` ↔ `EPSG:32635` → `EPSG:4326`):** Tested at Market centre `(2731.0, -3842.0)` → error `dE = 0.000 mm, dN = 0.094 mm` (`checked`).
3. **Copernicus DSM reader (`data/island/copernicus/leros-dsm.tif`, `540×540` float32, 1 arc-sec = `24.56 m E–W × 30.88 m N–S` at Leros):** Tested on open sea in Lakki Bay at `(2426.5, -4639.7)` and `(2560.5, -4196.1)` → nearest `0.000 m`, bilinear `0.000 m` (`checked`, Grade B for sea surface; Grade D in built-up town because 25×31 m pixels include roofs and trees).
4. **`plan-1934.jpg` (`Portolago — Piano Regolatore 1:1000`, `2052×1532` px) pixel-scale calibration:** Calibrated blindly from two buildings with independently known primary 1:100 sheet lengths:
   - `SCUOLA-ASILO` seafront length: `133.2 px` vs. Nov 1934 sheet `62.75 m` → **`0.4711 m/px`**
   - `MERCATO` core block E–W: `76.5 px` vs. July 1934 sheet `36.90 m` → **`0.4824 m/px`**
   - `MERCATO` core block N–S: `62.6 px` vs. July 1934 sheet `31.00 m` → **`0.4953 m/px`**
   - Adopted scale for `plan-1934.jpg`: **`0.482 m/px ± 4%`** (`checked`, Grade C).

---

## 1. Written Dimensions (Word for Word, with Sheet and Page)

### 1.1 Sea wall (*Lungomare*), streets, squares, and jetties

| Element | Verbatim written dimensions & inscriptions | Sheet / Page / Source | Grade / State |
|---|---|---|---|
| **Street-width hierarchy (Portolago masterplan)** | Legend on **GAK street-width plan** (*Portolago dimensioni strade 1933-34*, ΓΑΚ stamp): **`"LARGH. m. 16.00"`**, **`"m. 14.00"`**, **`"m. 11.00"`**. Thesis text: *"La larghezza delle strade è caratterizzata da una gerarchia: quelle principali sono di 16 m (lungomare Duce e viale del Re), le secondarie di 14 m (viale della Regina, viale 28 Ottobre, viale Vittorio Veneto, viale Impero, viale Savoia e via dei Templari) e quelle di minor importanza di 11 m (via Cavalieri di Rodi, via dei Veneziani e via Querini Stampalia) (fig. 4)."* | Eleni Raspollini (Politecnico di Torino MSc thesis, 2020, [`webthesis.biblio.polito.it/16504/1/tesi.pdf`](https://webthesis.biblio.polito.it/16504/1/tesi.pdf)), PDF p. 14 (thesis p. 26) & PDF p. 15 (thesis p. 28, `Figura 4`) | **C / checked** (second-hand reproduction of GAK drawing, cross-checked against Market street axes below) |
| **Streets bordering the Market (*Via dei Genovesi*, *Via dei Veneziani*, *Viale Duca degli Abruzzi*)** | Inscribed on ground plan: **`ASSE STRADA`** (north, south, east); total north-to-south axis spacing **`42.45`** (m) across a **`31.00`** m building → **`11.45 m`** combined half-street widths (`~11.45 m` face-to-face width if symmetric, corroborating `m. 11.00` class); exterior pavements **`1.50`** (m) around north, east, and south facades. | `film/site/archive/market-plan.jpg` (*PIANO TERRA*, `RODI · VII · 1934 · XII`, `SCALA 1:100`, GAK Leros; Martinoli & Perotti 1999, p. 259) | **C / verified** (primary 1:100 sheet + Raspollini Fig. 4 independent agreement) |
| **Sea wall (*Lungomare Duce*) height, thickness, radius, coping** | **Not known** on any open architectural or engineering drawing. No section, wall height above sea level, coping thickness, or written radius has been found online. Only the **`16.00 m`** planned street width (`Raspollini` Fig. 4) and the railing/lamp construction (*"i pali del lungomare, questi hanno come basamento i cippi in muratura che funzionano da montanti per la ringhiera metallica affacciata sulla baia"*, citing Fondazione Neri, p. 51) are documented in text. | Raspollini (2020), PDF p. 14 (thesis p. 26); no engineering section open online | **Not known** (engineering section held at GAK Rhodes / GAK Leros / USMM) |
| **Piazza Littoria & Piazza Roma** | **No written dimensions** inscribed on `plan-1934.jpg` (`1:1000`) or `plan-1933.jpg` (`1:1000`). Measured geometrically in §2 below. | `film/site/archive/plan-1934.jpg`; `plan-1933.jpg` | **Not known** as written figures (scaled plan only: C) |
| **Portolago town jetty (*pontile*) & school bathing piers** | **No written dimensions** on `plan-1934.jpg` (`1:1000`) or `plan-1933.jpg`. On `plan-1934.jpg`, one long jetty projects straight into the bay off the Cinema/Albergo gap (~`195 px` ≈ `94 m` long at `0.482 m/px` if the outer dotted extension is included; ~`95 px` ≈ `46 m` to the middle platform), plus two short piers off `SCUOLA-ASILO` labelled faintly `[Bagni / Pontile...]`. *(Separately, the naval masonry jetty at **Partheni** is reported as **75 m** by AIAL; not in Portolago town.)* | `film/site/archive/plan-1934.jpg`; `aerial.jpg` (~1940) | **Not known** as written figures (scaled plan/photo only: C/A) |

### 1.2 The nineteen town buildings (and archival sheet caveat)

Every written dimension transcribed directly from archival drawings we have opened (`film/site/archive/*`, Raspollini 2020, AIAL gallery, Martinoli & Perotti 1999, Greek Gov. Gazette D 433/2023). Where two documents contradict each other, **both** are given.

| # | Building | Written dimensions (verbatim from sheets/documents) | Sheet / Page / Source | Grade / State & Contradictions |
|---|---|---|---|---|
| 1 | **Market (*Mercato*)** | Plan (`PIANO TERRA`, `RODI · VII · 1934 · XII`, `SCALA 1:100`): outer frontages **`36.90`** (top & bottom, note left ends fall on different wall alignments), **`31.00`** (east wall = **`7.50` + `14.80` + `8.70`**), **`42.45`** (north-to-south `ASSE STRADA`), **`26.50`** (west side), **`10.00`** & **`12.50`** (SW tower block), **`16.70`** (east corner to south gate centre), **`8.70` × `8.70`** (`PESCHERIA` SE corner, corner curve `0.80`?), **`18.00`** (column-circle diameter, **`9.00`** radius, **`0.50`** column diam., **`5.00`** covered peristyle depth), **`14.30`** (middle circle), **`12.00`** (inner court sky opening), gates **`4.00`** (N & S), **`3.00`** (W `MACELLERIA` passage, shops `6.20`, `4.80`, `3.80`, `1.60`, walls `0.40`/`0.45`), **`2.00`** (E gate), exterior pavement **`1.50`**. Relative levels: **`±0.00`** (inside), **`+0.26`** / **`STRADA +0.11`** (N gate), **`-0.26`** / **`STRADA -0.41`** (S gate). **Contradiction on tower height:** Raspollini PDF p. 21 (thesis p. 40) states cupola **`8 m`** and tower **`19.50 m`**; KAAF Architects' modern measured section gives tower **`20.30 m`**. | `film/site/archive/market-plan.jpg` (Martinoli & Perotti 1999, p. 259); Raspollini (2020), PDF p. 21 (thesis pp. 40–41); KAAF section (`dimensions.csv`) | **C / verified** (plan numbers read directly on original scan; tower height conflict **19.50 m vs 20.30 m** recorded) |
| 2 | **Albergo Roma (Hotel)** | Plan (`Martinoli & Perotti` p. 251 traced plan; Raspollini Fig. 18, PDF p. 28): east wing **`35.80 m`**, west wing **`19.50 m`**, square tower **`8.50 m`**, west wing setback **`1.20 m`** (GAK Leros pencil sheet, Raspollini Figs. 17–18) vs **`2.00 m`** (traced plan, M&P p. 251). Parapet height **`10.30 m`**, tower crown **`13.96 m`** on drawings (`dimensions.csv`). **Contradiction:** aerial/drone photogrammetry indicates built east wing **`~34.9 m`**, west wing **`~17.8 m`**, heights ~5.5% lower than drawn (`dimensions.csv`). | Martinoli & Perotti (1999), p. 251; Raspollini (2020), PDF p. 28 (`Fig. 18`), p. 30 (`Fig. 19`); AIAL `mostra_razion.-22.jpg` | **C / checked** (sheet-vs-as-built contradictions noted) |
| 3 | **Cinema-Teatro Roma** | Plan (`Martinoli & Perotti` p. 251, Bernabiti): hall width figured **`15.00 m`** (and only **3** street-side exits drawn vs **5** built). Front elevation (`1:50`, M&P p. 250): coping **`11.40 m`**; Raspollini PDF p. 27 (thesis p. 53) writes *"circa 10 m (fig. 17)"* (citing Fig. 17, PDF p. 28). **Contradiction:** 3 exits on plan vs 5 exits built; height `~10 m` (Raspollini text) vs `11.40 m` (1:50 elevation) vs `10.6–11.0 m` (photo solve). | Martinoli & Perotti (1999), pp. 250–251; Raspollini (2020), PDF pp. 27–28 (`Fig. 16–17`); AIAL `mostra_razion.-22.jpg` | **C / checked** (3 vs 5 exits & height conflict recorded) |
| 4 | **Town Hall & Casa del Fascio (*Municipio / Casa Littoria*)** | GAK Leros sheets C–D (Raspollini pp. 36–37): section figures **`0.15 + 4.00 + 0.20 + 4.00 + parapet = 9.60 m`**; corner drum tower **`13.00 m`** (Raspollini p. 70); lost seaward wing piazza frontage **`16.75 m`** on sheet D. **Contradiction:** 1940 oblique aerial (`aerial.jpg`) shows the lost seaward wing built **`~18.75 m`** (+2.0 m longer than sheet D, with 3 bays). | GAK Leros sheets C–D via Raspollini (2020), pp. 36–37, 70; `aerial.jpg` | **C / checked** (as-built seaward wing contradiction recorded) |
| 5 | **Via Querini Stampalia commercial blocks (`1a ZONA` & `2a ZONA`) & `Edificio T.E.M.I.`** | AIAL `mostra_razion.-18.jpg`: block plan **`PORTOLAGO / SCALA 1:200`** showing **`1a ZONA`** and **`2a ZONA`** (plot subdivisions with owner names, no overall block dimensions legible at `771×600`). AIAL `mostra_razion.-20.jpg`: **`EDIFICIO T.E.M.I.`** / **`PROSPETTO SU STRADA`** carries written vertical heights **`5.80`** (first-floor cornice/band) and **`9.40`** (overall parapet). Street width **`11.00 m`** (`Raspollini` Fig. 4). | AIAL [`mostra_razion.-18.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-18.jpg), [`mostra_razion.-20.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-20.jpg); Raspollini Fig. 4 | **C / found** (single archive reproduction each; full Via Querini individual block dimensions **not known** online) |
| 6 | **Primary School & Nursery (*Scuola Elementare e Asilo*)** | GAK Leros Nov 1934 sheets Tav. 1, 2, 6 (Martinoli & Perotti pp. 269–270): overall **`62.75 m × 34.80 m`**, 5-bay wing **`2.48 m`** pitch, ring court outer radius **`8.35 m`**, heights **`6.30 m`** / **`10.00 m`** / **`11.00 m`**. Raspollini PDF p. 31 (thesis p. 60) rounds to *"62 m × 34 m"*, first storey **`4.5 m`**, second **`3.9 m`**, maximum **`11 metri`**. | Martinoli & Perotti (1999), pp. 269–270; Raspollini (2020), PDF p. 31 (thesis pp. 60–61, `Fig. 20`) | **C / verified** (sheet figures corroborated by Raspollini & `plan-1934.jpg`) |
| 7 | **Church of San Francesco (*Chiesa Parrocchiale*, today Agios Nikolaos)** | GAK Leros *"Chiesa a Lero"* sheets (Raspollini pp. 38–40): section gives interior nave length **`16.00 m`**, nave height **`~8.93 m`**, bell tower **`~16.00 m`**. **Contradiction:** foundation plan on same thesis pages draws nave **`~12.50 m`** (3.5 m shorter than section and surviving building); 1938–39 photo solve gives taller built heights (`~9.38 m` nave / `~16.45 m` tower). Local archive `film/site/archive/church-drawn.jpg` is an unscaled inked front elevation without written numbers. | GAK Leros via Raspollini (2020), pp. 38–40; `film/site/archive/church-drawn.jpg` | **C / checked** (foundation-vs-section contradiction noted) |
| 8 | **Customs House (*Dogana* of Portolago)** | Martinoli & Perotti (1999), p. 253 (`Prospetto sviluppato`, Feb 1933, `1:100`): vertical string **`0.15 + 3.50 + 0.15 + 3.50 + 0.40 + 0.30 = 8.00 m`**. Plan dimensions not figured on the published elevation (`~21.9 × 16.9 m` from roof detection). **CRITICAL ARCHIVAL CAVEAT:** `film/site/archive/dogana-plan.jpg` in this repository is titled **`PROGETTO PER L'AMPLIAMENTO DELLA DOGANA DI S. MARINA - LERO`** (`SALA D'ASPETTO STAZIONE MARITTIMA` **`16.80 × 6.00 m`**, section **`4.80`**) — that is **Agia Marina's** customs house, **NOT Portolago's**! Do not use `dogana-plan.jpg` for Portolago. | Martinoli & Perotti (1999), p. 253; `film/site/archive/dogana-plan.jpg` (checked directly — Agia Marina!) | **C / verified** (height 8.00 m; Portolago Dogana plan dimensions **not known** on open sheet) |
| 9 | **Sailors' Barracks (*Caserma Marinai*, Gonià)** | Official 2021 Greek cadastral survey published in Government Gazette **FEK D 433 (25 May 2023)**: **`61.25 m × 15.07 m`** along quay; 2-storey wings **`12.55 m`**, lost pre-1943 3-storey centre **`16.85 m`** (Martinoli & Perotti pp. 230, 243; photo solve). Parade ground behind barracks: **`+2.44 m`**; quay **`+1.60 m`** (`drain.md`). | Greek Gov. Gazette FEK D 433 (25 May 2023); Martinoli & Perotti (1999), pp. 230, 243 | **B / verified** (cadastral survey + Microsoft footprint `63.1×20.8 m` rotated bbox) |
| 10 | **Naval Hospital (*Infermeria Autonoma*, Gonià)** | Martinoli & Perotti (1999), PDF pp. 257 & 288: courtyard **`34.0 × 28.0 m`**, entrance bay **`10.70 m`**. Written elevation heights **not known** online (enlargement sheet I17 no. 008 requested from GAK Rhodes). | Martinoli & Perotti (1999), pp. 257, 288 | **C / found** (plan only; heights **not known**) |
| 11 | **Caserma Regina (*Caserma Mitraglieri*)** | Martinoli & Perotti (1999), pp. 243–244 (Petracco, 1934, `1:500`): front **`67.50 m`**, main depth **`14.00 m`**; parapet `~7.90 m`, tower `~9.88 m` read from elevation. | Martinoli & Perotti (1999), pp. 243–244 | **C / checked** (matches MS footprint `66.7 m` length) |
| 12 | **Officers' Villas (*Case Ufficiali I.N.C.I.S.*, Viale del Re)** | I.N.C.I.S. 1935 `1:100` sheets (Martinoli & Perotti pp. 234–237): 4 types, 2 storeys, 2 flats each, plinth `+0.60 m`: **Tipo A** `26.7 × 10.9 m` (`190 mq`), **Tipo B** `34.0 × 11.15 m` (`165 mq`), **Tipo B¹** `33.0 × 10.9 m` (`165 mq`). **I.N.C.I.S. Sheet 28 (`1:200`)** gives exact floor levels **`P. Pav. = +5.38`** (Tipo A¹), **`+4.70`** (Tipo B), **`+3.29`** (Tipo B¹), **`+4.59`** (Tipo A on high-res `officers-plan.jpg`; reads `+4.19` on lower-res Raspollini Fig. 51) plus ~30 yard/street levels (full table in §4). | `film/site/archive/officers-plan.jpg` (I.N.C.I.S. Tav. 28, `1:200`); Martinoli & Perotti pp. 234–237; Raspollini PDF p. 44 (`Fig. 51`) | **C / verified** (primary 1:200 sheet read directly + `ruler.py` match) |
| 13 | **Petty Officers' Flats (*Case Sottufficiali I.N.C.I.S.*, Viale Impero)** | I.N.C.I.S. 1935–36 `1:100` sheets (Martinoli & Perotti pp. 234–237; Raspollini PDF pp. 45–46, `Fig. 57–60`): 6 blocks (`Tipo 1, 1.1, 1.2, 1.3, 3, 3.1`), 2 storeys, 4 flats, `0.40 m` walls, areas `120 / 70 / 80 / 80 mq`. **I.N.C.I.S. Sheet 29 (`1:200`, AIAL `mostra_razion.-25.jpg`)** gives site levels **`+3.12` to `+5.64 m`**, `P. Pav.` **`+4.26` to `+5.84 m`**, sewer inverts **`+3.35 → +3.04 → +1.88 m`** (full table in §4; digits partially aliased at `815×600`). | AIAL [`mostra_razion.-25.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-25.jpg) (I.N.C.I.S. Tav. 29, `1:200`); Raspollini PDF pp. 45–46 | **C / found** (needs high-res GAK Leros scan for Sheet 29 last decimals) |
| 14 | **Workers' Flats (*Case economiche / Residenze per operai*)** | 1938–39 `1:100` sheets (Raspollini PDF pp. 41–43, `Fig. 46` `1:1000`, `Fig. 47–48` `1:100`; M&P p. 233): **Tipo 1** `24.06 × 10.20 m`, **Tipo 2** `22.60 × 10.10 m`, **Tipo A** `19.50 × 11.20 m`, windows `1.00 × 1.60 m`, storey height `4.5 m`, `100 mq`. | Raspollini (2020), PDF pp. 41–43; Martinoli & Perotti (1999), p. 233 | **C / checked** |
| 15 | **Casa del Balilla (Lost)** | Perspective drawing `LA CASA DEL BALILLA A LERO (EGEO)` (`OPERA NAZIONALE BALILLA E.F. XI`, Petracco & Bernabiti, M&P p. 232 / AIAL `mostra_razion.-09.jpg`) has **no scale and no written dimensions**. Built footprint from 1938 aerial ~`17.2 × 9.0 × 9.3 m`. | Martinoli & Perotti p. 232; AIAL `mostra_razion.-09.jpg` | **Not known** on sheet (photo-inferred: D) |
| 16 | **Secondary School (*Ginnasio*, Unbuilt)** | Martinoli & Perotti pp. 256–257 (Bernabiti, 1938, `1:100`): figured **`28.50 + 3.40 = 31.90 m`** length, **`14.30 / 13.70 m`** width, **`5.75 m`** low roof, **`8.95 m`** high roof. | Martinoli & Perotti (1999), pp. 256–257 | **C / checked** |
| 17 | **Officers' Club (*Circolo Ufficiali / Villa Apostolidi*, Lost)** | Martinoli & Perotti p. 252 (`1:100` side elevation, **no scale bar**, no written overall dimensions; 5 arched doors). | Martinoli & Perotti (1999), p. 252 | **Not known** (unverified scale: D) |
| 18 | **Casa Rossa & House No. 26 (*Villa / Palazzina*)** | **Not known** on any open architectural sheet in our archive or web sources. | Searched GAK/AIAL/Raspollini/M&P | **Not known** |
| 19 | **Naval Warehouse (*Grande Magazzino*, Gonià quay)** | **Not known** as written figures on open sheets (visible in `base-plan.jpg` and `barracks-1929.jpg`; military plans held at USMM Rome). | `film/site/archive/base-plan.jpg` | **Not known** (plan unscaled online) |

---

## 2. The Plans of the Town — Inventory, Availability, and Distances

### 2.1 Scaled plans known to exist and which can be opened now

| Plan / Map | Scale & Date | Can it be opened now? | Provenance & What it shows |
|---|---|---|---|
| **1. First *Piano Regolatore di Portolago*** | `1:1000` (graphic bar drawn, values cropped), **16 Sep 1933** | **YES** — `film/site/archive/plan-1933.jpg` (`1280×1048`) | Earlier concentric radial-arc scheme; **no circular Market yet**; pre-urban irregular marsh shore with **4 small jetties**; circular corner bastion where naval base meets town arc. |
| **2. Revised *Piano Regolatore di Portolago*** | **`1:1000`**, **20 Jan 1934** (decree date per Raspollini PDF p. 12 / M&P p. 264) | **YES** — `film/site/archive/plan-1934.jpg` (`2052×1532`) | Final masterplan by Rodolfo Petracco (GAK Rhodes / M&P p. 264): labels `MERCATO`, `ALBERGO TEATRO`, `POSTE`, `PIAZZA LITTORIA`, `LUNGOMARE`, `VIA QUERINI STAMPALIA`, `DOGANA`, `SCUOLA-ASILO`, `CHIESA PARROCCHIALE`, `CASERMA MITRAGLIERI`, hillside contours (`+5, +10, +15, +20, +25, +30 m`), smooth curved sea wall, single central jetty + 2 school piers. |
| **3. Portolago Street-Width Plan (*dimensioni strade*)** | `1933–34`, ΓΑΚ stamp | **YES** — Raspollini (2020), PDF p. 15 (`Figura 4`) | Colour/line-coded street-width plan giving **`16.00 m`**, **`14.00 m`**, **`11.00 m`** classes. |
| **4. *Piano Regolatore* pink overview sheet** | **`1:4000`** (label partially blurred) | **YES (low-res)** — AIAL `mostra_razion.-10.jpg` (`849×600`) | Exhibition panel showing full town & `Caserma Regina`; too small for metre-level measurement. |
| **5. Commercial blocks plan (`1a ZONA` / `2a ZONA`)** | **`1:200`** | **YES (low-res)** — AIAL `mostra_razion.-18.jpg` (`771×600`) | Detailed lot subdivision of curved Via Querini commercial blocks with proprietor names. |
| **6. I.N.C.I.S. site & drainage plans (Tav. 28 & Tav. 29)** | **`1:200`**, c. 1935–36 | **YES** — Tav. 28 at full res (`officers-plan.jpg`, `1762×1068` & Raspollini Fig. 51); Tav. 29 at `815×600` (`mostra_razion.-25.jpg`) | **Best vertical-control source in existence**: ~60 spot elevations, `P. Pav.` floor levels, and sewer inverts. |
| **7. Italian Land Register (*Catasto fondiario del Dodecaneso*)** | Instituted by D.G. **1 Sep 1929, n. 132** (*Comune di Portolago* explicitly listed in *Enciclopedia Italiana — Appendice I*, 1938) | **NO (not open online)** | Kept by the Dodecanese Land Registry (*Κτηματολόγιο Ρόδου / Λέρου*, now integrating into *Ελληνικό Κτηματολόγιο* per *Dimokratia* 29 Apr 2026 & *Dimokratiki* 26 Feb 2024). Parcel sheets must be requested on-site or formally. |
| **8. Regia Marina base plans (*Gonià*, *Lepida*, *Merikia*) & Chart 372** | `base-plan.jpg` (unscaled crop); `lepida-plan.jpg` (`1:5000`); `merikia-plan.jpg` (`1:1000`); I.I.M. nautical chart *Isola di Lero* (`1:30,000`, `70×90.5 cm`) / Chart **372** (*Porto Lago*) | **PARTIAL** — `base-plan.jpg`, `lepida-plan.jpg`, `merikia-plan.jpg` open locally; **Navy Chart 372** is **not open free online** (commercial print only on `ilmare.com`, 1:30,000) | `base-plan.jpg` shows exact naval base quays, circular bastion corner joining Lungomare, Hospital, Sailors' Barracks, and western hill contours. |
| **9. Greek Hydrographic Service bay chart (*Ανατολ. Τμήμα Όρμου Λακκί*)** | **1955** magnetic variation (`1° 07' E`), depths in metres, harbour light `37°07'32"N, 26°51'05"E` | **YES** — `film/site/archive/bay-chart.jpg` (`1500×2026`) | Shows pre-marina bay shoreline, town arc soundings (`0.1–0.8 m`), deep base quay (`4.8–5.8 m`), and single town jetty. |
| **10. Post-1948 Greek Town Plan of Lakki (*Ρυμοτομικό σχέδιο Λακκίου*)** | **P.D. 19-10 / 13-11-1975 (FEK 594 Δ')** & later Municipality of Leros **GPS–SCHOOAP** (Ioanna Kylafi, NTUA diploma thesis, Oct 2009, [`core.ac.uk/download/38429438.pdf`](https://core.ac.uk/download/38429438.pdf)) | **TEXT OPEN; 1:1000 CAD/map sheets NOT open online** | Confirms Lakki's approved statutory town-plan regime (`ΦΕΚ 594Δ'/1975`) and GIS digitisation at NTUA, but the map appendix sheets are not downloadable at survey scale. |
| **11. August 1943 Allied vertical mosaic (`M.E.I.U. G 6106/D1`)** | `APPROX. SCALE 0–1000 YARDS`, **Aug 1943** (`960×786` px) | **YES** — [`gianophaps.it/.../lero_fotaerea.jpg`](https://gianophaps.it/wp-content/uploads/2025/05/lero_fotaerea.jpg) | Full-bay reconnaissance mosaic (`SECRET`, north arrow straight up); too coarse (`~2.5 m/px`) to read individual building setbacks or sea-wall thickness. |

### 2.2 Key distances compared blindly across `plan-1934.jpg`, 1934 building sheets, `ruler.py` (today), and raw GIS

| Measurement | `plan-1934.jpg` (`1:1000`, `0.482 m/px ± 4%`, Grade C) | 1934 architectural sheets (`Raspollini Fig. 4` & `market-plan.jpg`, Grade C) | Proven `ruler.py` Esri imagery (today, ±0.5–1.0 m, Grade B) | Raw GIS (`MS footprints` / `OSM`, Grade D) & Finding |
|---|---|---|---|---|
| **Market S wall → Hotel N wall** (across *Via dei Veneziani*) | **`23.1 m`** (`48 px`) — *pre-July 1934 smaller footprints* | **`11.00 m`** (`Fig. 4`) / **`~11.45 m`** (`market-plan.jpg` `42.45 − 31.00`) | **`~10.5–11.5 m`** (`N = -3861` to `-3871`) | **1934 town plan vs as-built:** Jan 1934 *Piano Regolatore* drew generous schematic setbacks; July 1934 Market + 1935–37 Hotel expanded to the true **`~11 m`** street line! |
| **Market SE wall → Cinema N wall** | **`23.1 m`** (`48 px`, aligned with Hotel) | Not figured directly | **`~20.5–21.5 m`** (`N = -3857` to `-3878` at `E = 2748–2750`) | Cinema sits behind the Hotel's courtyard wing, opening a `~21 m` gap to the Market SE corner. |
| **Cinema rounded drum tip → Sea wall outer top edge** | **`18.8 m`** (`39 px`) | Planned *Lungomare* width **`16.00 m`** (`Fig. 4`) | **`~13.5 m`** (`N = -3921` to `-3934.5` at `E = 2759`) | As built, the Cinema drum projects closer to the sea wall (`~13.5 m` clear) than the schematic Jan 1934 plan (`18.8 m`). |
| **Town Hall (*Municipio / Poste*) S wall → Sea wall outer top edge** | **`19.8 m`** (`41 px`, from south face of `POSTE` block) | Planned *Lungomare* width **`16.00 m`** (`Fig. 4`) | **`~29.0 m`** from surviving 1943+ block (`N = -3907` to `-3936`); **`~12–16 m`** from lost Casa Littoria seaward wing edge (`N ≈ -3922..-3925` to `-3937`) | Survives bombed back; original seaward wing stood ~12–16 m from the sea wall (and ~2.0 m longer than sheet D per `aerial.jpg`). |
| **Width of road along the water (*Lungomare*) in 5 places** (building/block front to outer sea wall edge) | 1. W of Poste: `18.8 m`<br>2. S of Poste: `19.8 m`<br>3. S of Cinema: `18.8 m`<br>4. S of Via Querini: `20.7 m`<br>5. S of Dogana: `24.1 m` | **`16.00 m`** street class (*Lungomare Duce*, `Raspollini Fig. 4`) | 1. W of Town Hall (`E=2655`): **`~16.0 m`**<br>2. S of Town Hall (`E=2675`): **`~29 m`** (open after bombing; ~16 m in 1938)<br>3. S of Cinema (`E=2759`): **`~13.5 m`**<br>4. S of Via Querini (`E=2815`): **`~19.0 m`**<br>5. S of Customs (`E=2865`): **`~19.0 m`** | Carriageway + both pavements + seafront promenade total `13.5–19.0 m` as built (`~16 m` nominal design class). |
| **Shape & radius of the sea wall (*Lungomare*)** | **Single circular arc** (14 pts fit `R = 698.6 px =` **`336.7 m ± 14 m`**, max residual **`1.07 m`**) | Drawn as smooth continuous circular arc | **Single circular arc** (15 pts, `E = 2550..2900`): centre **`(2729.5, -4227.8)`**, **`R = 295.9 m`**, mean residual **`0.60 m`**, max **`1.22 m`** | **CRITICAL OSM ERROR EXPOSED:** `data/island/osm/leros.geojson` sits **`2.0–5.1 m` seaward** west of the pier and **`9.4–12.5 m` seaward** south of Cinema / Via Querini / Customs! Do **not** use OSM coastline for Layer 2. |
| **Jetty position along the sea wall** | Projects straight out at **`x = 1320`** — **directly opposite the Cinema / Via Querini gap** (east of Piazza Littoria) | Confirmed by `aerial.jpg` (~1940) & `mostra_razion.-24.jpg` | Modern concrete pier sits at **`E = 2707, N = -3932..-3972`** — **directly off Viale del Re / west side of Piazza Littoria** | **THE JETTY MOVED ~45–50 m WEST AFTER THE WAR!** In 1934–1943 the wooden/masonry jetty met the sea wall south-east of the Cinema drum, NOT at today's Viale del Re pier. |

*Note on Microsoft footprints (`data/island/microsoft/footprints.geojson`) checked against `ruler.py`:* Microsoft polygons match `ruler.py` within `~1–2 m` on the Hotel+Cinema (`MS#2895`), Town Hall, Via Querini, School (`MS#6352`), Sailors' Barracks (`MS#3721`), and Caserma Regina (`MS#3308`), **but** completely fail to trace the circular ring of the **Market** (detecting only the rectangular west clock-tower wing `MS#493`!).

---

## 3. The Sea Wall (*Lungomare*) as a Work

1. **Who designed and built it, and when?**
   - **Urban geometry & alignment:** Designed by **Rodolfo Petracco** (*Ufficio Opere Pubbliche*, Rhodes) as part of the *Piano Regolatore di Portolago* (first approved **16 September 1933**, revised **20 January 1934**; Martinoli & Perotti 1999, pp. 263–267; Raspollini 2020, PDF p. 12).
   - **Execution & years:** Built during the town's initial civil-engineering and embankment phase (**c. 1933–1936**; already complete and bordered by the completed Cinema, Hotel, Town Hall, Via Querini, and Customs House in `aerial.jpg`, ~1940, and along the School in Raspollini Fig. 20, **1936**). **No named contractor or individual hydraulic engineer** for the sea wall has been found in open published sources (**not known**; contracts/collaudi sit at GAK Rhodes / GAK Leros / USMM Rome).
2. **Height and materials:**
   - **Written height & structural section:** **Not known** on any open drawing. From `I.N.C.I.S. Tav. 28` (`+2.32 m` at Viale del Re / Via dei Genovesi) combined with the Market's `-0.52 m` southward slope (`market-plan.jpg`) and `drain.md`'s `+1.60 m` quay reference, the curved Lungomare road/wall crown lies in the **`+1.2 m` to `+1.8 m` above mean sea level** range (Layer 1 to be verified against ground survey / photos).
   - **Materials & superstructure:** Masonry/concrete retaining embankment lined along its outer edge by spaced **masonry piers (*cippi in muratura*)** supporting a continuous **horizontal tubular-metal railing (*ringhiera metallica*)** and serving as bases for the **cast-concrete double-globe street-lamp standards** (Raspollini 2020, PDF p. 14 citing *Fondazione Neri — Museo Italiano della ghisa*, p. 51; directly photographed in post-war jetty view `mostra_razion.-24.jpg`, 2002 School photo Raspollini Fig. 20, and AIAL booklet `gd15.it` p. 11).
3. **How far out from the old shore was it built?**
   - Comparing `plan-1933.jpg` (which still traces the pre-urban indented marsh shoreline and four small piers) against `plan-1934.jpg` shows that the curved *Lungomare* straightened and advanced the shallow bayhead by **a few metres to ~15–25 m** over the waterlogged flat (*επιχωματώσεις*, borrowed earth hauled from Agios Theologos for ~2 years per `lerosisland.gr`; see [`drain.md`](drain.md)), joining the pre-existing straight **Regia Marina** quay of Gonià at a distinct **rounded bastion/corner** visible on both `plan-1933.jpg` and `base-plan.jpg` (`E ≈ 2515, N ≈ -4035` on `ruler_town.png`).
   - The **1955 Greek Hydrographic Service chart** (`bay-chart.jpg`) proves how shallow that reclaimed shelf remained: soundings immediately outside the curved *Lungomare* read **`0.1`, `0.5`, `0.6`, `0.7`, `0.8 m`**, compared to **`4.8–5.8 m`** off the dredged Regia Marina quay (`Λιμήν Λακκί`).
4. **Was it designed as an arc?**
   - **YES — verified independently on two primary roads (`verified`, Grade B/C).** On `plan-1934.jpg` the drawn *Lungomare* edge fits a single circle (`R ≈ 337 m`, max residual `1.07 m`), and on today's proven `ruler.py` imagery the built outer top edge from `E = 2550` to `E = 2900` fits a single circular arc of **`R = 295.9 m`** centred at **`(2729.5, -4227.8)`** with a **mean residual of `0.60 m` (max `1.22 m`)** across >360 m!
5. **When was the rock armour (*scogliera / riprap*) laid at its foot?**
   - **ALREADY PRESENT BY ~1940 (`checked`, Grade A photograph)!** Zooming into `film/site/archive/aerial.jpg` (`~1940`, identical to `portolago_1940.jpg` on Rerum Romanarum and p. 11 of AIAL's booklet) clearly shows a **continuous pale sloping band of broken stone / riprap lining the seaward foot of the curved Lungomare embankment along the entire arc** (broken only where the narrow straight jetty crosses it). That toe armouring was original Italian wave protection against the *Libeccio* (SW swell entering Lakki Bay, described by Virgilio Spigai on `aial.gr`). Later Greek port works added and reinforced armouring at the modern ferry pier and harbour embankments (most recently 2024–2026 works reported by *Naftemporiki* 22 Aug 2024 & *Mononews* 5 Oct 2026: *"ενισχύθηκε η θωράκιση της αποβάθρας"*).

---

## 4. Heights and Benchmarks (Layer 1)

### 4.1 Where is the vertical zero of the Italian drawings?
**Mean sea level (`0.00 m s.l.m.`) — proved by gravity hydraulics (`verified`, Grade C).**
- On **I.N.C.I.S. Sheet 28** (`officers-plan.jpg`, `1:200`), the `Ø = 0.50 m` main street sewer running south-east down Viale del Re directly toward Lakki Bay (flow arrow pointing seaward) has written invert levels **`fondo fogna +1.28`** at the Via dei Cavalieri di Rodi manhole falling to **`fondo fogna +0.60`** at the Via dei Genovesi manhole (~100 m from the sea wall; drop `0.68 m`, gradient ~1.2%).
- On **I.N.C.I.S. Sheet 29** (`mostra_razion.-25.jpg`, `1:200`), the petty-officers street sewer similarly falls seaward **`fondo fognatura +3.35` → `+3.04` → `+1.88`**.
- Because a gravity outfall 100 m from the bay cannot drain from `+0.60 m` unless `0.00` is sea level, the I.N.C.I.S. vertical datum is unequivocally **mean sea level** (`±0.1–0.2 m` tidal range in the eastern Aegean).

### 4.2 Complete verbatim levels on I.N.C.I.S. Sheet 28 (*Gruppo Case Ufficiali*, `officers-plan.jpg`, `1:200`)
Read directly from 2× zoomed crops of `film/site/archive/officers-plan.jpg` (`1762×1068`) and cross-checked against Raspollini (2020) `Figura 51`:

- **Ground-floor levels (`P. Pav.` = *Piano Pavimento*, each +0.60 m above adjacent front terrace/street):**
  - **`Tipo A¹`** (NE corner Piazza Roma / Viale del Re): **`+5.38 = P. Pav.`**
  - **`Tipo B`** (E side Viale del Re, N of Via dei Cavalieri di Rodi): **`P. Pav. = +4.70`**
  - **`Tipo A`** (W side Viale del Re, opposite Tipo B): **`P. Pav. = +4.59`** *(reads `+4.59` on full-res `officers-plan.jpg`; appears as `+4.19` on lower-res Raspollini Fig. 51 — both reported)*
  - **`Tipo B¹`** (E side Viale del Re, between Via dei Cavalieri di Rodi & Via dei Genovesi): **`P. Pav. = +3.29`**
- **Viale del Re pavement/kerb levels going downhill toward the Market (NW → SE):**
  - West corner of Tipo A¹ (Piazza Roma junction): **`+4.78`** (diagonal street uphill beside A¹: **`+4.635`** / `+4.45`?)
  - Boundary Tipo A¹ / Tipo B (E kerb): **`+4.10`**; opposite NW corner Tipo A (W kerb): **`+4.14`**
  - Via dei Cavalieri di Rodi junction: SE corner Tipo B **`+3.28⁵`** (`3.285`), NE corner Tipo A **`+3.29⁵`** (`3.295`), NW corner Tipo B¹ **`+3.18⁵`** (`3.185`); uphill E along Via dei Cavalieri di Rodi: **`+3.29`** (Tipo B side) / **`+3.30`** (Tipo B¹ side)
  - Mid-front of Tipo B¹ (E kerb): **`+2.69`**
  - **Via dei Genovesi junction (SE corner Tipo B¹, directly across the street from the NW corner of the Market!):** **`+2.32`**; E along Via dei Genovesi beside Tipo B¹: **`+2.16`**
- **Plot yard / terrace spot levels:**
  - `Tipo A¹`: `+4.78` (front terrace), `+3.78⁵` (NW corner), `+3.62` (N rear), `+3.39` (NE corner), `+3.30` & `+3.18` (SE yard)
  - `Tipo B`: `+4.00` & `+3.60` (front terrace), `+2.76` (W side), `+2.60` (E side), `+2.64` & `+2.57` (rear yard), `+3.39` (NW corner), `+2.57` (NE corner)
  - `Tipo B¹`: `+2.69` (W front), `+2.22` (E front), `+1.96` & `+1.47` (rear yard), `+2.37` (NW rear), `+1.50⁵` (NE rear)
  - `Tipo A`: `+3.70` (NW front), `+3.50` (NE front), `+3.35` & `+2.28` (E side), `+2.66` (W rear), `+2.47` (centre rear), `+2.94` (SW corner), `+2.27` (SE corner)
- **Sewer inverts (`Fognatura`):** `Ø = 0.50` main in Viale del Re: **`fondo fogna +1.28`** (Via Cav. di Rodi) → **`fondo fogna +0.60`** (Via dei Genovesi); cross-street branches **`Ø = 0.30`**.

### 4.3 Complete verbatim levels on I.N.C.I.S. Sheet 29 (*Gruppo Case Sottufficiali*, AIAL `mostra_razion.-25.jpg`, `1:200`)
Transcribed from the `815×600` scan on `aial.gr` (bracketed digits partially aliased; full-res scan needed from GAK Leros to lock last decimals):
- **Upper row (3 plots):** boundary spots `+4.03`, `+3.81`, `+3.65`, `[+3.36/+3.38]`; **Plot 1 (`Tipo 1.a/1.b`)** `P. Pav. [+5.29/+5.39]`, front curb `[+5.29/+5.24]`; **Plot 2 (`Tipo 3.`)** `P. Pav. [+5.19/+5.14]`, front curb `[+4.89/+4.69]`; **Plot 3 (`Tipo 1.b/1.c`)** `P. Pav. [+5.19/+5.14]`, front curbs `[+4.49/+4.44]` & `[+4.07/+4.03]`.
- **Upper-right plot (`Tipo 3.a/3.b`):** `P. Pav. [+4.26/+4.36]`, yard `[+3.12]` to `[+3.30]`, curb `[+3.84/+3.86]`.
- **Lower row:** **Lower-left (`Tipo 1.`)** `P. Pav. [+5.81/+5.84]`, street `[+5.48/+5.46]`; **Lower-right (`Tipo 1.a`)** `P. Pav. [+4.84/+4.86]`, street `[+3.76/+3.75]`.
- **Central street sewer:** **`fondo fognatura +3.35`** → **`+3.04`** → **`+1.88`** (`Ø = 100` [cm? or 0.50?] main, `Ø = 0.30` branches).

### 4.4 Market July 1934 relative levels tied to I.N.C.I.S. Tav. 28
- On `market-plan.jpg` (`1:100`), the Market floor is **`±0.00`**.
  - **North entrance (*Via dei Genovesi*, uphill):** pavement **`+0.26`**, carriageway **`STRADA +0.11`** (kerb step `0.15 m`).
  - **South entrance (*Via dei Veneziani*, downhill):** pavement **`-0.26`**, carriageway **`STRADA -0.41`** (kerb step `0.15 m`).
  - **Total street drop across the Market (`~31–42 m`):** **`0.52 m`** (`~1.2–1.5%` southward gradient — identical to the Viale del Re gradient on Tav. 28!).
- **Datum tie-in (Grade C/D, inferred ±0.25 m):** Anchoring *Via dei Genovesi* at the Market's north side to Tav. 28's adjacent kerb levels (`+2.32 m` at Viale del Re / Via dei Genovesi and `+2.16 m` immediately east along Via dei Genovesi) places:
  - **Market `±0.00` ground floor:** **`~+2.05 to +2.21 m`** above sea level;
  - **Via dei Veneziani (`STRADA -0.41`, between Market & Hotel):** **`~+1.64 to +1.80 m`** above sea level.

### 4.5 Blind comparison: I.N.C.I.S. Tav. 28 (1935) vs. Copernicus DSM (`leros-dsm.tif`)

Geolocating every Tav. 28 point cleanly on `ruler_villas.png` (`grid.py`) and sampling `data/island/copernicus/leros-dsm.tif` (bilinear) exposes the exact positive roof/tree bias of the satellite DSM in Portolago:

| Point on I.N.C.I.S. Tav. 28 | Grid `(E, N)` (m) | Tav. 28 (m s.l.m.) | Copernicus DSM (m) | **DSM − Tav. 28** |
|---|---:|---:|---:|---:|
| Viale del Re / Piazza Roma corner (W of Tipo A¹) | `(2652.0, -3700.0)` | `+4.78` | `5.28` | **`+0.50 m`** |
| Viale del Re kerb between Tipo A¹ & Tipo B | `(2659.0, -3726.0)` | `+4.10` | `5.25` | **`+1.15 m`** |
| Viale del Re W kerb (NW of Tipo A) | `(2646.0, -3729.0)` | `+4.14` | `5.02` | **`+0.88 m`** |
| Viale del Re / Via Cav. di Rodi (SE corner B) | `(2667.0, -3766.0)` | `+3.285` | `5.24` | **`+1.95 m`** |
| Viale del Re / Via Cav. di Rodi (NE corner A) | `(2654.0, -3768.0)` | `+3.295` | `5.05` | **`+1.76 m`** |
| Viale del Re / Via Cav. di Rodi (NW corner B¹) | `(2670.0, -3777.0)` | `+3.185` | `4.46` | **`+1.28 m`** |
| Viale del Re mid-front of Tipo B¹ | `(2676.0, -3800.0)` | `+2.69` | `4.15` | **`+1.46 m`** |
| Viale del Re / Via dei Genovesi (SE corner B¹) | `(2683.0, -3823.0)` | `+2.32` | `4.76` | **`+2.44 m`** |
| Via dei Genovesi kerb E of Tipo B¹ | `(2705.0, -3817.0)` | `+2.16` | `4.63` | **`+2.47 m`** |
| **Mean across 9 street-kerb points** | — | — | — | **`+1.54 m` (range `+0.50` to `+2.47 m`)** |
| *Compare town centre (inferred tie-in):* Market court | `(2731.0, -3842.0)` | `~+2.10` (tied) | `4.66` | **`~+2.56 m`** |
| *Compare town centre:* Via dei Veneziani | `(2735.0, -3864.0)` | `~+1.70` (tied) | `4.71` | **`~+3.01 m`** |
| *Compare sea wall:* Jetty root / S of Cinema | `(2707,-3932)` / `(2760,-3934)` | `~+1.2–1.6` | `0.49` / `1.94` | Coastal pixel blends sea (`0.00 m`) with wall |

**Conclusion for Layer 1:** The Copernicus 1-arc-second DSM (`24.6 × 30.9 m` pixels) reads **`+0.50 m` to `+2.47 m` too high on Viale del Re streets** (mean **`+1.54 m`**), rising to **`~+2.5–3.0 m` too high** in the denser Market / Hotel / Via dei Veneziani blocks where two-storey roofs, the 20 m clock tower, and avenue trees fill the radar footprint, while dropping artificially low (`0.49 m`) right on the sea wall where pixels straddle open sea (`0.00 m`). **Copernicus DSM cannot be used uncorrected as street ground in Portolago.**

*(Other elevation notes: `plan-1934.jpg` draws hillside contours behind `Caserma Mitraglieri` / `S. Teologo` at `+5, +10, +15, +20, +25, +30 m`; Wikipedia's `6 m s.l.m.` for Lakki is an unreferenced town-centroid estimate, not a survey benchmark.)*

---

## 5. Ranked List of Dated Photographs Showing Sea Wall, Cinema, or Hotel from the Side

Ranked **best first** for reading horizontal distances and vertical proportions between the sea wall, Piazza Littoria, Cinema-Teatro Roma, Albergo Roma, and Town Hall:

1. **~1940 Oblique Aerial of Portolago Centre (`1940` date printed on two independent reproductions)** — **BEST OVERALL**
   - **Links / Paths:** `film/site/archive/aerial.jpg` (`1610×1064`); [`Rerum Romanarum` (`portolago_1940.jpg`, `s1600`, captioned *"Un'immagine di Portolago dall'alto risalente al 1940"*)](https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhI_jofKVkwbD0_Lybj7Ni1DovrmnIdm5hafQvA6UPobNoRTDOSBE1mBOQ0p7Jo1no_gsBnQfWP2hc3TKvyhJxUqjtzOmFsbhDJQoWjymACAo9FBTainbH_6Wm6oMfJMmi-IytUju8k9-tR/s1600/portolago_1940.jpg); AIAL 80th Battle booklet [`gd15.it/.../80.of_.leros_.battle_opuscolo-ITA.3-1.pdf`](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3-1.pdf) p. 11 (*"Portolago, 1940"*); AIAL gallery [`mostra_razion.-14.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-14.jpg).
   - **What can be read:** Simultaneous oblique view of the **curved sea wall with stone riprap toe**, the **1930s jetty** opposite the Cinema/Via Querini gap, the **full side & front of Cinema-Teatro Roma** (showing all 5 exits!), **Albergo Roma**, the **lost Casa Littoria seaward wing** of the Town Hall, **Via Querini**, **Market**, and **Customs House**. Ideal for camera solve (Codex item 6).
2. **Post-Nov 1943 Jetty-to-Town Seafront View (bomb-damaged Cinema, intact sea wall & Hotel)** — **BEST LOW SIDE VIEW OF SEA WALL + HOTEL + CINEMA TOGETHER**
   - **Link:** AIAL gallery [`mostra_razion.-24.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-24.jpg) (`894×600`, undated print, terminus post quem **Nov 1943** from bombed Cinema roof/side).
   - **What can be read:** Taken from the wooden jetty looking directly across the water at the **sea wall with masonry *cippi* posts**, the exact horizontal spacing from the sea wall across Piazza Littoria to **Albergo Roma** (with Market clock tower rising behind) and the **side/front of Cinema-Teatro Roma**.
3. **c. 1938–1940 Piazza Littoria View (Cinema drum, Hotel tower, Town Hall)** — **BEST GROUND-LEVEL HORIZONTAL ALIGNMENT OF CINEMA, HOTEL & TOWN HALL**
   - **Links / Paths:** `film/site/archive/square.jpg` (`832×412`); Raspollini (2020) PDF p. 27 (`Fig. 16`, captioned `1930` [anachronistic — building finished 1938]); AIAL booklet `gd15.it` p. 11 (*"Piazza Littoria"*).
   - **What can be read:** Ground-level perspective from the east/seafront side of Piazza Littoria across the Cinema drum steps (count of steps visible!), Hotel corner tower, and full intact Town Hall / Casa del Fascio with its lost seaward wing and corner palm.
4. **c. 1938–1940 Cinema Side-Street View (between Cinema-Teatro & Via Querini)**
   - **Link:** AIAL gallery [`mostra_razion.-19.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-19.jpg) (`490×600`, undated Italian period print with sailors).
   - **What can be read:** Direct street-level view along *Viale Duca degli Abruzzi* showing the **east side wall, canopy, exit doors, and round porthole window of Cinema-Teatro Roma** opposite the curved **Via Querini** block — proves exact street-canyon width and kerb geometry between Cinema and Via Querini.
5. **c. 1938–1940 Albergo Roma & Market Clock Tower from Piazza Littoria**
   - **Links / Paths:** `film/site/archive/albergo-roma.jpg` (`2054×1054`); AIAL gallery [`mostra_razion.-23.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-23.jpg) (`857×600`); Raspollini (2020) PDF p. 30 (`Fig. 19`, captioned `1930` [anachronistic — c. 1938]); AIAL booklet `gd15.it` p. 11 (*"albergo Roma"*).
   - **What can be read:** Clean oblique elevation of both wings and corner tower of Albergo Roma with the Cinema edge at left and the Market clock tower rising directly behind — constrains Hotel-to-Market alignment and tower heights.
6. **1936 Primary School Seafront View (*prospetto lungomare*)**
   - **Link:** Raspollini (2020) PDF p. 31 (`Fig. 20`, captioned **`1936`**, paired with 2002 photo showing the *Lungomare* masonry *cippi*).
   - **What can be read:** Early pre-war view of the eastern end of the *Lungomare* and School facade.
7. **August 1943 Vertical Reconnaissance Mosaic (`M.E.I.U. G 6106/D1`, `AUG. 1943`)**
   - **Link:** [`gianophaps.it/wp-content/uploads/2025/05/lero_fotaerea.jpg`](https://gianophaps.it/wp-content/uploads/2025/05/lero_fotaerea.jpg) (`960×786`, `0–1000 YARDS` scale bar, north straight up).
   - **What can be read:** Bay-wide wartime check proving the pre-war coastline arc (zero modern hooked marina breakwater, zero modern east ferry pier), booms, floating dock, and overall block layout — too small-scale (`~2.5 m/px`) for individual building setbacks.
8. **c. 1938–1940 Casa del Fascio / Municipio Parade View & Postcard Views**
   - **Links / Paths:** `film/site/archive/casa-littoria.jpg` (`1280×838`); AIAL gallery [`mostra_razion.-05.jpg`](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-05.jpg); `film/site/archive/market-1936.jpg` (`1217×913`, dated `1936`, GAK Leros via Hughes & Issaias Fig. 9); `film/site/archive/querini.jpg` (`1788×1068`).
   - **What can be read:** Street-level facades, road widths, and ground-to-step transitions at the Town Hall, Market, and Via Querini.

---

## 6. Open Gaps Requiring Physical Archives (Not Open Online)

1. **Sea wall (*Lungomare*) engineering section & contract** (wall height above mean sea level, footing depth, masonry/concrete spec, riprap spec, contractor) → GAK Rhodes (*Ufficio Opere Pubbliche*) / GAK Leros.
2. **High-resolution scan of I.N.C.I.S. Sheet 29** (*Gruppo Case Sottufficiali*, `1:200`) to lock the last decimal digits aliased on `aial.gr`'s `815×600` print → GAK Leros.
3. **Italian Dodecanese Land Register (*Catasto fondiario*, D.G. 132/1929)** parcel sheets of *Comune di Portolago* & **post-1948 Greek statutory town plan (`FEK 594Δ'/1975`, `1:1000`)** → Rhodes/Leros Land Registry (*Κτηματολόγιο*) & Leros Planning Office.
4. **Portolago Customs House (*Dogana*) floor plan** (since `film/site/archive/dogana-plan.jpg` is Agia Marina) & **Casa Rossa / House No. 26 / Warehouse** sheets → GAK Leros / GAK Rhodes / USMM Rome.
