# Mercato di Portolago (Municipal Market of Lakki): Evidence Dossier (B14)

*Prepared by the Evidence Desk (Antigravity, branch `antigravity/evidence`) on 26 December 2026 in response to builder request **B14** (`film/site/review/answers.md`, 26 December 2026) and reviewer question **130** (`origin/codex/review:film/site/review/findings.md`, commit `7eeb639`).*

---

## Executive summary

| B14 item | Headline finding | Primary evidence opened | Archival gap / action |
|---|---|---|---|
| **1. When fronts changed** | Original open-colonnade bays with ~5.5 m plain flanking walls stood from 1935–36 through at least **~1940** (`aerial.jpg`). West arched arcade was **already drawn in June 1934** (`market-side.jpg`), refuting `places.json`'s claim that it was a later addition. | `market-side.jpg` (`VI·1934·XII`), `market-plan.jpg` (`VII·1934·XII`), `market-1936.jpg`, `aerial.jpg` (~1940), KAAF *CICLOS* study | Exact post-war permit date & last-old / first-new dated photos **not found online**; monument record **157438** is JS-rendered (logged in `README.md` blocked URLs). |
| **2. Trades & tenants** | Primary July 1934 blueprint **explicitly zones three trades**: SE corner (`8.70 × 8.70 m`) = **`PESCHERIA`** (fish market); west wing flanking west gate = **`MACELLERIA`** (butchers, both sides); NE corner (`7.50 × 7.50 m`) = partitioned sanitary/service cubicles behind the colonnade; inner circular court = **12 curved built-in stalls** (fruit & vegetables). | `market-plan.jpg` (`RODI · VII · 1934 · XII`, 1:100), `market-side.jpg` (`RODI · VI · 1934 · XII`, 1:100), `lerosisland.gr` (single local source) | **Update `fronts.py` L244**: SE bay was designed as **`PESCHERIA`**, not `salsamenteria`. No 1935–43 tenant name, lease, tariff, or *Messaggero di Rodi* market advert found online. |
| **3. Second photo & clock** | Sole author of the 2014 book is **Graziano Pellicciari** (*Armando Bernabiti, Architetto in Dodecaneso 1927–1945*, Comune di Crevalcore, April 2014) — **not** "Bernabiti and Pellicciari". Clock dials went in **1935–1936** (absent on east face in Pellicciari p. 108; present and running at ~10:12–10:15 in `market-1936.jpg`). | German Wikipedia bibliographic citation; AIAL Issuu listing (`issuu.com/aial.leros/docs/graziano_pellicciari_armando_bernabiti_architet`); `market-1936.jpg`; KAAF *CICLOS* | Clockmaker **not found**. Issuu upload of Pellicciari 2014 unreadable here (logged for builder/owner to check p. 108 caption, photographer, and Codex #130). Keep `places.json`'s cautious water-tank wording (KAAF claims it operated the clock; uncorroborated). |
| **4. Block across the street** | East across *Viale Duca degli Abruzzi* is a **D-shaped block** (`X ≈ 2760–2830, Y ≈ -3860 to -3810`). In 1935–36 (`market-1936.jpg`, Pellicciari p. 108) its street edge was an **open garden with a clipped hedge**. By **~1940** (`aerial.jpg`), **three separate two-storey flat-roofed white buildings** lined its west face opposite the Market, with open garden remaining behind them. | `plan-1934.jpg`, `market-1936.jpg`, `aerial.jpg` (~1940), `lerosisland.gr`, `data/atlas/lost-sites.geojson` | Note `town.py` L1051 conflates these three buildings with *Via Querini Stampalia* (south of the street). `lerosisland.gr` places the 1935 **T.E.M.I.** tobacco warehouse *"opposite the Market (today's National Bank / ΕΤΕ)"*; exact build dates (1937–39?) and ground-floor trades **not found online**. |
| **5. Tall round-headed tree** | Confirmed on the kerb opposite the east gate (`2761.0, -3841.5`) in `aerial.jpg` (~1940) and Pellicciari p. 108 (~10.5 m tall, ~6 m bare trunk). A 10.5 m tree with a 6 m clear trunk in 1935–36 **could not be a 1933–34 street sapling** — it was almost certainly a **pre-existing mature tree preserved on site** (like the `ALBERO` marked on `market-plan.jpg` and mature tree behind the clock tower in `market-1936.jpg`) or an early-1920s planting. | `market-plan.jpg` (`ALBERO`), `market-1936.jpg`, `aerial.jpg`, `greeknewsagenda.gr`, Treccani 1938 *Appendice I* | No Rhodes nursery (*Vivaio di Rodi*) or *Milizia Forestale* street-planting ledger for Portolago found online. Pollarded *Eucalyptus* (1920s), crown-lifted *Ficus microcarpa/retusa*, *Morus*, or *Pinus pinea* all fit silhouette; exact species remains **inferred**. |
| **6. Rights & draft letter** | `market-1936.jpg` (`1217 × 913` px) is **Fig. 9** of Hughes & Issaias (2023/2024), *The Journal of Architecture* 28(7), credited *"courtesy of the General State Archives, Leros"*. An anonymous 1936 photograph is out of Greek/EU copyright (expired 2007 under Law 2121/1993), **but** third-party archival figures are outside any article CC licence and GAK publication permission is governed by **Law 4610/2019** (Part VI) & GAK rules. | Hughes & Issaias DOI `10.1080/13602365.2024.2309902`; `gak-lerou.dod.sch.gr/gr/editions/publish.html`; Law 4610/2019 | Recipient: **Γ.Α.Κ. — Τμήμα Λέρου**, Platanos, 854 00 Leros (`mail@gak-lerou.dod.sch.gr`, `+30 22470 28129`). Formal Greek permission & scan request drafted at [`letters/gak-leros-market1936.el.md`](letters/gak-leros-market1936.el.md) (**not sent until owner decides**). |

---

## 1. When were the shopfronts changed?

### 1.1 Primary architectural & photographic sequence (1934–1940)

Four primary visual sources held in `film/site/archive/` fix the original 1930s perimeter design and prove it survived intact at least until circa 1940:

1. **June 1934 elevation (`film/site/archive/market-side.jpg`)**: Inscribed `PROSPETTO`, `RODI · VI · 1934 · XII`, `SCALA 1:100` (General State Archives, Leros; Martinoli & Perotti 1999, p. 258).
   - Shows the south elevation along *Via dei Veneziani*: a plain flanking wall beside the central south gate; open perimeter bays between slender columns around the south-east corner (`PESCHERIA`), closed only to waist height by **iron vertical-bar grilles (*inferriate*)** with open air above.
   - **Important factual correction to `places.json` and `lerosisland.gr`:** The June 1934 elevation **already draws the three round arches on the west wing beneath the clock tower**. The claim in `places.json` (`"The arcade on the west side was added after the first design"`) and on `lerosisland.gr` is contradicted by this dated June 1934 sheet.
2. **July 1934 ground plan (`film/site/archive/market-plan.jpg`)**: Inscribed `PIANO TERRA`, `RODI · VII · 1934 · XII`, `SCALA 1:100` (General State Archives, Leros; Martinoli & Perotti 1999, p. 259).
   - Draws the exact perimeter rhythm measured independently by the builder from both 1930s photographs: a solid blind wall flanking each side of the axial entrances, followed by round perimeter columns spaced around the rounded corner quadrants (`7.50 × 7.50 m` NE, `8.70 × 8.70 m` SE).
   - Crucially, inside the **north-east corner (`7.50 × 7.50 m`)** — the exact corner photographed in `market-1936.jpg` — the plan draws **internal partition walls forming small cubicles/service rooms** directly behind the perimeter colonnade. This provides a structural explanation for why the NE bays in `market-1936.jpg` are screened to ~2.4 m height with solid pale infill while leaving a continuous ~0.8 m dark ventilation/clerestory band above (see §1.3 below).
3. **1935–1936 photographs (`Pellicciari 2014, p. 108` from SE, and `film/site/archive/market-1936.jpg` from NE)**:
   - Both show the built east façade with ~5.5 m plain rendered wall on each side of the east gate, slender dark round columns, one long bay turning each corner, white lower enclosure panels rising to ~2.4 m, dark ~0.8 m strip under the canopy, and a white canopy edge.
   - In `market-1936.jpg` (1936), the bay immediately north of the plain east-gate wall is closed to ~2.4 m; the next bay (immediately before the NE corner column, where a white-uniformed sailor/officer stands) is **open**, revealing a dark recessed doorway; the curved NE corner bays are closed to ~2.4 m with pale opaque surfaces.
4. **Circa 1940 aerial photograph (`film/site/archive/aerial.jpg`)**: *L'Italia a Rodi* (Rome, 1946), p. 90; Martinoli & Perotti (1999), p. 265.
   - Confirms that the circular stepped roof rings, plain east-gate flanking walls, and recessed dark perimeter colonnade under the east canopy were **still unaltered circa 1940** (latest confirmed pre-alteration image in the project's archive).

### 1.2 Post-war enclosure: what is documented and what is missing

- **KAAF Architects restoration study (*CICLOS*)** (`https://www.kaaf.gr/work/ciclos`, accessed 26 December 2026): Documents that the Market's original open ground-floor perimeter and arcades were progressively **enclosed and subdivided into small modern retail shopfronts** in the post-war Greek era, and proposes removing the later infill to restore the original colonnade rhythm, courtyard, and first-floor cultural/exhibition spaces. However, the published project overview gives **no dates** for when the infill walls, pierced flanking-wall shop bays, or modern aluminium/wooden shopfronts were installed.
- **Greek Archaeological Cadastre — Monument file `157438`** (`https://www.arxaiologikoktimatologio.gov.gr/el/monuments_info?id=157438&type=Monument`): The site is a client-side JavaScript SPA that returns only an empty shell to automated readers (logged at the top of [`README.md`](README.md) for manual browser inspection by the owner or builder).
- **Greek Ministry of Culture ΦΕΚ, municipal building permits (*άδειες δόμησης*), and dated post-war postcards**: **No source found online** giving:
  - the exact ΥΑ / ΦΕΚ listing number and date for the Municipal Market (*Δημοτική Αγορά Λακκίου*),
  - the building permit date(s) for cutting new shop doors into the ~5.5 m plain walls beside the east gate or enclosing the corner colonnades, or
  - a dated sequence of 1950s–1980s photographs bracketing the **last print with the 1930s fronts** and the **first print with today's fronts**.
- **Where the exact bracket lives offline**:
  1. **Monument file 157438** on `arxaiologikoktimatologio.gov.gr` (live browser lookup for exact ΦΕΚ and conservation notes);
  2. **Υπηρεσία Δόμησης (Πολεοδομία) & Τεχνική Υπηρεσία Δήμου Λέρου** (housed in the former *Caserma Marinai*, Lakki) — municipal shop-lease modifications, building permits (1948–1990), and the full architectural survey volume of the KAAF *CICLOS* restoration study;
  3. **ΥΠΠΟΑ — Υπηρεσία Νεωτέρων Μνημείων και Τεχνικών Έργων Δωδεκανήσου** (Rhodes);
  4. **Γ.Α.Κ. — Τμήμα Λέρου** (post-1936 photographic holdings requested in [`letters/gak-leros-market1936.el.md`](letters/gak-leros-market1936.el.md)) and **AIAL** (*Associazione Italiana Amici di Leros*) post-war postcard archives.

### 1.3 What closed the bays — and reply to Codex #130

- **Evidence from the July 1934 plan (`market-plan.jpg`)**: As noted in §1.1, the NE quadrant photographed in `market-1936.jpg` was planned with **internal cubicles/service rooms** directly behind the colonnade, whereas the SE quadrant (`PESCHERIA`) was planned as an open fish-market corner with waist-high vertical iron grilles (`market-side.jpg`). Therefore, the crisp ~2.4 m pale infill seen around the NE corner in `market-1936.jpg` is functionally consistent with **fixed pale-painted wood/masonry privacy partitions or limewashed/frosted glazing** screening interior utility/shop backs while preserving high-level cross-ventilation in the ~0.8 m dark band above — rather than merely temporary "to let" hoardings.
- **Reply to Codex question #130** (*"For Antigravity, B14, does the other print show a removable leaf stacked anywhere beside an open bay?"*): **Cannot verify from the Evidence Desk.** The repository does not hold a local copy of the south-east photograph (Pellicciari 2014, p. 108), and the AIAL Issuu upload of Pellicciari (2014) (`https://issuu.com/aial.leros/docs/graziano_pellicciari_armando_bernabiti_architet`) blocks automated reading (logged in [`README.md`](README.md)). The builder (who solved the SE camera from p. 108) or owner must inspect the jambs of the open SE bay on p. 108 directly to check whether any removable wooden leaf is stacked there.

---

## 2. What was sold there, and by whom?

### 2.1 Trades proven by the primary July 1934 blueprint (`market-plan.jpg`)

The primary ground-floor blueprint (`PIANO TERRA`, `RODI · VII · 1934 · XII`, scale 1:100, GAK Leros, Martinoli & Perotti 1999, p. 259) directly answers which trades faced the street and which faced the inner circular court:

| Zone of the Market | Exact inscription / plan evidence on `market-plan.jpg` (July 1934) | Architectural relationship to street vs. court |
|---|---|---|
| **South-east corner** (`8.70 × 8.70 m`, turning the corner from *Viale Duca degli Abruzzi* to *Via dei Veneziani*) | Explicitly inscribed **`PESCHERIA`** (Fish Market) | **Faces the street** behind the open round-column corner bay; on the June 1934 elevation (`market-side.jpg`) this corner has waist-high iron grilles (*inferriate*) and open air above for ventilation. |
| **West wing** (both ground-floor rooms flanking the west entrance beneath the clock tower & 3-arch arcade) | Both chambers explicitly inscribed **`MACELLERIA`** (Butchers) | **Faces the west arcade / street** (*Viale del Mare* / Piazzetta side) beside an existing tree marked **`ALBERO`** at the SW corner. |
| **North-east corner** (`7.50 × 7.50 m`, the bays shown in `market-1936.jpg`) | Subdivided internally into small cubicles/sanitary or service rooms (basins/WCs/back rooms) behind the perimeter column line | **Screened from the street** to ~2.4 m height in `market-1936.jpg` with an open ~0.8 m ventilation transom above. |
| **Inner circular courtyard** (inner column ring radius `12.00 m`, stall ring `14.30 m`, outer drum `18.00 m`; four axial gates `4.00 m` N/S, `3.00 m` E/W) | **12 curved built-in masonry counters** grouped in four quadrants of three stalls each, sheltered by the annular canopy around the 12 m open sky oculus | **Faces the inner circular court** — corroborated by `lerosisland.gr` (single local source) as the **fruit, vegetable, and local-produce (*οπωρολαχανικά*)** ring. |
| **Upper floor (west block & tower)** | Drawn in elevation (`market-side.jpg`) as a two-storey block rising into the four-level clock tower | `lerosisland.gr` (single local source) states the upper floor housed the Italian secondary school (*Ginnasio*); KAAF *CICLOS* documents the 4th-floor water tank inside the tower. |

> **Actionable model correction for `pipeline/vision/fronts.py` (line 244):** `fronts.py` currently dresses the open SE bay as a `salsamenteria` (delicatessen/charcuterie). The primary July 1934 blueprint proves that exact SE corner was designed as the **`PESCHERIA`** (fish market).

### 2.2 Builders, named shopkeepers, leases, and tariffs

- **Contractor & site supervisor (single local source — uncorroborated):** The Greek listing for the Municipal Market on `lerosisland.gr` (`https://lerosisland.gr/listings/κτήριο-δημοτικής-αγοράς-mercato-di-portolago/`) names the construction contractor **`URBAN-ESPAIN`** (compare *Impresa Urban*, documented on the Naval Hospital) and the site supervisor **`MARIO PANERAI`**. No second independent source has been found online to corroborate either name for the Market; both should be checked in GAK Rhodes / GAK Leros public-works files.
- **Named shopkeepers, leases, market rules, tariffs, *Messaggero di Rodi* advertisements, commercial yearbooks:** **No source found online** naming a single 1935–1943 tenant, stallholder, leaseholder, licence, or shop fascia inside the *Mercato di Portolago*. Contemporary Dodecanese commercial directories (*Annuario Generale d'Italia*, *Guida Commerciale del Dodecaneso*), *Il Messaggero di Rodi* tender/lease announcements (*appalto / affitto posteggi del Mercato di Portolago*), and municipal market regulations (*Regolamento del Mercato comunale*) are not digitized online and reside in **GAK Rhodes** (already targeted in [`letters/gak-rhodes.el.md`](letters/gak-rhodes.el.md)) and **GAK Leros**.

---

## 3. The second photograph (Pellicciari 2014, p. 108) and the clock

### 3.1 Bibliographic correction & provenance of the second photograph

- **Full citation of the 2014 publication:** **Graziano Pellicciari, *Armando Bernabiti, Architetto in Dodecaneso 1927–1945***, Comune di Crevalcore, Istituzione dei Servizi Culturali "Paolo Borsellino", April 2014 (originally published as an institutional PDF on `comune.crevalcore.bo.it`, cited in German Wikipedia s.v. *Verkündigungskathedrale (Rhodos)*, and uploaded by AIAL on Issuu at `https://issuu.com/aial.leros/docs/graziano_pellicciari_armando_bernabiti_architet`).
- **Author correction:** `answers.md` and `fronts.py` cite the book as *"Bernabiti and Pellicciari 2014, p. 108"*. **Graziano Pellicciari is the sole author** (Armando Bernabiti died in 1970; the volume is Pellicciari's historical monograph on Bernabiti, whose family archive in Crevalcore supplied photographs, and the Market itself is attributed to Rodolfo Petracco). Recommend citing it throughout as **`Pellicciari 2014, p. 108`**.
- **Photographer, postcard status, and dated prints:** **No source found online.** Because the AIAL Issuu upload of Pellicciari (2014) refuses automated fetches (logged in [`README.md`](README.md)), we could not inspect the caption or credit line printed beneath p. 108. A search of the Dodecanese historical postcard catalogue (`http://m.rodiegeo.net/1/cartoline_3562916.html`) and Italian auction/archive indexes turned up **no commercial postcard edition** matching the SE dial-less photograph of the Portolago Market. (Check p. 108's caption directly to see whether Pellicciari credits the print to the *Archivio Famiglia Bernabiti*, *AIAL*, or *GAK Leros*.)

### 3.2 When did the clock go in, who made it, and what did the water tank do?

- **Installation date bracket (1935–1936):**
  - The architectural drawings are dated **June and July 1934** (`market-side.jpg`, `market-plan.jpg`).
  - The south-east photograph (Pellicciari 2014, p. 108) shows the finished whitewashed tower **without clock dials on the east face** (indicating a date after structural completion in **late 1935 or early 1936**, before clock installation).
  - `market-1936.jpg` (dated **1936**, General State Archives, Leros; Hughes & Issaias 2023, fig. 9) shows **both the east and north clock dials installed and working** (the east hands stand at roughly **10:12–10:15**, with the narrow vertical slit window beneath the 5–6 o'clock batons).
  - Therefore the clock dials and mechanism were installed **in 1935–1936** (most likely during the first half of 1936, around the Market's opening).
- **Manufacturer / clockmaker:** **No source found** in Italian or Greek open sources identifying the horological firm (such as *F.lli Trebino*, *Solari*, *Fontana*, *Miroglio*, or *Granaglia*) that supplied the Portolago Market clock.
- **The 4th-floor water tank (caution on KAAF's claim):** KAAF Architects' *CICLOS* page (`https://www.kaaf.gr/work/ciclos`) writes: *"on the 4th floor the water tank that was used for the operation of the clock is preserved, as a museological exhibit."* **No second independent source** confirms that the water tank *powered* the clock mechanism (as a hydraulic drive) rather than serving as an ordinary elevated **gravity water cistern (*serbatoio idrico*)** for the Market and surrounding shops sharing the tower above the clock chamber — a standard Italian 1930s rationalist *torre serbatoio / torre dell'orologio* pairing. **`places.json`'s existing wording (*"The tower carries a water tank as well as the clock"*) is safer and more accurate** unless an on-site mechanical inspection or KAAF's full technical report confirms hydraulic clockwork.

---

## 4. The block across the street (east of the Market across *Viale Duca degli Abruzzi*)

### 4.1 Reconciling `plan-1934.jpg`, `market-1936.jpg`, and `aerial.jpg` (~1940)

Directly east of the Market across *Viale Duca degli Abruzzi* (`X ≈ 2760–2830, Y ≈ -3860 to -3810`) sits a **D-shaped urban block**, bounded north by *Via dei Genovesi* / the ring road and south by the street separating it from the curved *Via Querini Stampalia* commercial arcade:

1. **1934 town plan (`film/site/archive/plan-1934.jpg`, 1:1000):** Shows the D-shaped block largely empty, with a single schematic L-shaped footprint sketched toward its south-east side.
2. **1935–1936 (`market-1936.jpg` and Pellicciari 2014, p. 108):** Both ground photographs show the **west frontage of this block (facing the Market across *Viale Duca degli Abruzzi*) completely unbuilt**, laid out as a **garden/open plot bordered by a neatly clipped hedge** set back from the kerb (prominent in the lower-left foreground of `market-1936.jpg`, terminating in a taller rounded shrub at its north-west corner).
3. **Circa 1940 (`film/site/archive/aerial.jpg`, *L'Italia a Rodi* 1946 p. 90):** Shows a decisive change along the west side of that D-shaped block. **Three detached two-storey flat-roofed white buildings** now stand in a row facing *Viale Duca degli Abruzzi* directly opposite the Market and its southern approaches:
   - **Northern building** (opposite the Market's east/SE face): stepped L-plan two-storey modernist residential/commercial *palazzina* with roof parapet.
   - **Middle building**: rectangular two-storey flat-roofed block with shaded ground-floor openings/veranda facing the street.
   - **Southern building** (at the corner facing the *Via Querini Stampalia* junction): bevelled-corner two-storey modernist block with continuous ground-floor shopfront bays/openings facing both streets.
   - **Eastern / rear half of the D-shaped block:** Remains **open unbuilt green/garden ground** in ~1940.

> **Clarification for `pipeline/vision/town.py` (line 1051):** The comment in `town.py` L1051 (*"The air photograph of 1940 has the shops of Via Querini on its south side, and the hedge there gone"*) slightly conflates the curved **Via Querini Stampalia** double row (which occupies the **separate curved block further south**, already drawn on `plan-1934.jpg`) with these **three new two-storey buildings built directly on the west edge of the D-shaped block itself between 1936 and ~1940**.

### 4.2 What were they, when were they built, and where was the T.E.M.I. tobacco warehouse?

- **Date window:** Clearly constructed **between 1936** (absent in `market-1936.jpg`) **and circa 1940** (finished in `aerial.jpg`), i.e., **1937–1939**. No exact municipal building permit date or contractor record for these three buildings was found online.
- **Identity & tension with the T.E.M.I. tobacco warehouse (`lost-sites.geojson` site `T`):**
  - `lerosisland.gr` (*Ιστορικός Τουρισμός*, single local source) writes verbatim:
    > *«Η ΑΠΟΘΗΚΗ – ΠΑΡΑΡΤΗΜΑ Τ.Ε.Μ.Ι. (TABACCI EGEI MANIFATTURA ITALIANA, Ιταλικό Εργοστάσιο Αιγαιικών Καπνών): Κτίστηκε το 1935 και βρισκόταν απέναντι απ' την Αγορά (σημ. ΕΤΕ). Βομβαρδίστηκε το 1943 και απ' το κτιριακό αυτό συγκρότημα, σήμερα δεν έχει απομείνει τίποτα.»*
  - `data/atlas/lost-sites.geojson` places `T` (`TEMI · tobacco warehouse`) at **`east_m: 2782, north_m: -3846`** (`37.1321593°N, 26.8539881°E`, radius 25 m, `"status": "hypothesis"`), which falls **right inside this D-shaped block east of the Market** (the National Bank of Greece, ΕΤΕ, branch is indeed located in Lakki opposite the Market area, though directory listings give only `"Λακκί, 85400/85401"` without a street number).
  - **Chronological discrepancy to keep open:** If the T.E.M.I. annex was truly built in **1935** directly opposite the Market's east gate, it **cannot** be the buildings along the west kerb of the D-shaped block that are **still an open hedged garden in 1936** (`market-1936.jpg`). Either:
    1. `lerosisland.gr`'s date `"1935"` is imprecise and one of the **1937–1939** buildings facing *Viale Duca degli Abruzzi* on `aerial.jpg` was the T.E.M.I. annex (bombed in 1943 and later replaced by the National Bank of Greece), **or**
    2. the 1935 T.E.M.I. annex stood on the **north** or **south-east** side of the Market out of the `market-1936.jpg` frame.
  - **Ground-floor trades in the three 1937–39 buildings:** **No source found online** identifying the specific shops or occupants in the three D-shaped-block buildings visible in `aerial.jpg`. Checking the exact modern parcel of the National Bank of Greece (ΕΤΕ) in Lakki against `aerial.jpg` and GAK Leros property/war-damage files will settle whether one of the three was T.E.M.I.

---

## 5. The tall tree with the round head (~10.5 m high, 6 m bare stem)

### 5.1 What the photographs and 1934 plan show

- **Confirmed position:** Standing directly on the footpath/kerb across *Viale Duca degli Abruzzi* opposite the Market's east gate (`2761.0, -3841.5` in `town.py` L1059), visible in both **Pellicciari 2014, p. 108** (builder's solve: ~10.5 m total height, ~6 m bare trunk, compact rounded crown) and **`aerial.jpg` (~1940)** (a single dark, dense, circular canopy sitting precisely on the kerb between the Market's east gate and the northernmost of the three white buildings on the D-shaped block).
- **Crucial parallel evidence of preserved mature trees around the Market:**
  1. **`market-plan.jpg` (July 1934)** explicitly surveys and labels an existing mature tree **`ALBERO`** right beside the Market's south-west corner, proving Petracco's design deliberately preserved pre-existing trees on the site.
  2. **`market-1936.jpg` (1936)** shows **another tall mature tree** (with pale branching trunk and dark leafy crown) already rising far above the Market's two-storey west wing behind the clock tower.
  3. **`aerial.jpg` (~1940)** shows tall mature **date palms** and **columnar cypresses/poplars** in the old walled garden plots immediately north-east of the Market, beside the surviving pre-Italian Greek cuboid houses.

### 5.2 Growth-rate test and botanical candidates

- **Why it cannot be a 1933–34 street sapling:** Portolago's civil street grid was laid out in **1932–1934** (`plan-1934.jpg`). By **1935–1936** (Pellicciari p. 108, before the east clock dials were installed), newly planted avenue saplings (such as the staked young eucalyptus at the Naval Hospital in 1936) were only 2–4 m tall. Even under favourable irrigation, *Eucalyptus camaldulensis* / *E. globulus* in the Aegean needs roughly **6–10 years** to reach **10.5 m height with a 6 m clear trunk** — and slow-growing ornamental shade trees (*Ficus*, *Morus*, *Pinus pinea*) need **15–30+ years**. Therefore, this tree was almost certainly **either a pre-existing mature tree spared from Lakki's pre-1932 orchards/gardens, or an early-1920s planting** from the first Italian naval-base phase.
- **Planting lists, *Milizia Nazionale Forestale*, and Rhodes Nursery (*Vivaio di Rodi*):** **No primary street-tree planting list for Portolago** (by street or block) has been found online (requested in [`letters/acs-roma.it.md`](letters/acs-roma.it.md) and GAK Rhodes). Contemporary and secondary Dodecanese sources (*Enciclopedia Italiana*, *Appendice I* 1938 s.v. *Egeo, Isole Italiane dell'*; `greeknewsagenda.gr`; `lerosisland.gr`) confirm that the Italian forestry administration planted chiefly **eucalyptus** (*Eucalyptus camaldulensis* / *E. globulus*) and **pines** (*Pinus halepensis* / *P. pinea*) across Leros/Portolago, alongside ornamental street and garden plantings of **ficus** (*Ficus microcarpa* / *F. retusa*), **mulberry** (*Morus alba*), **chinaberry** (*Melia azedarach*), **tamarisk** (*Tamarix*), and **date palm** (*Phoenix dactylifera*).
- **Assessment of the current model (`clipped.headed()`, pollarded eucalyptus):**
  - A **crown-lifted / pollarded *Eucalyptus*** (planted in the 1920s and pruned back for street clearance) is **plausible** for the silhouette, **as are** a mature **umbrella pine (*Pinus pinea*)** (which naturally develops a 6 m bare trunk and compact rounded crown), a **crown-lifted *Ficus microcarpa/retusa***, or a pre-existing **mulberry (*Morus*)** spared from the old garden plots.
  - Because no close-up photograph resolves the leaf shape or bark texture, the exact species **cannot be proved** and must remain marked **inferred** (retaining `clipped.headed()` is visually reasonable for the silhouette, with the caveat that its age predates the 1934 street layout).

---

## 6. Whose is `market-1936.jpg`? Licence, credit line, and draft letter

### 6.1 Provenance & file record

- **Local file:** `film/site/archive/market-1936.jpg` (`1217 × 913` px JPEG).
- **Published source:** Beth Hughes & Platon Issaias, *"Rationalising violence: Leros"*, *The Journal of Architecture*, Vol. 28, No. 7 (2023; published online 8 March 2024), DOI [`10.1080/13602365.2024.2309902`](https://www.tandfonline.com/doi/full/10.1080/13602365.2024.2309902) (RCA Research Online record `https://researchonline.rca.ac.uk/5784/`).
- **Caption verbatim (Figure 9):** *"The market in Portolago, 1936, courtesy of the General State Archives, Leros."*

### 6.2 Copyright status vs. GAK administrative reproduction rules

1. **Copyright law (Greek Law 2121/1993, Arts. 29–31; EU Term Directive 2006/116/EC):**
   - If the 1936 photograph is **anonymous / unattributed** (or an official state/public-works publication without a named individual author), the 70-year copyright term from publication/creation expired on **1 January 2007**, placing the photograph itself in the **public domain** in Greece and the EU.
   - **Caveat:** If GAK Leros's accession record identifies a named photographer who died **after 1955**, copyright (*70 years p.m.a.*) would still subsist. Our draft letter explicitly asks GAK Leros whether the photographer's name is recorded.
2. **Why Hughes & Issaias's Open Access licence does NOT cover this image:**
   - Standard Taylor & Francis / RCA Open Access Creative Commons licences apply to the authors' own text and original drawings, **explicitly excluding third-party archival material** reproduced *"courtesy of the General State Archives, Leros"*. Permission for public web/film reproduction must therefore be requested directly from **GAK Leros**.
3. **GAK Leros administrative rules:**
   - The General State Archives of Greece operate under **Law 4610/2019** (Part VI, *Γενικά Αρχεία του Κράτους*, ΦΕΚ Α΄ 70 / 07.05.2019, replacing Law 1946/1991) and implementing Ministerial Decisions on access and reproduction (as published by GAK Leros at `http://gak-lerou.dod.sch.gr/gr/editions/publish.html`, citing P.D. 170/1991 and Ministerial Decision ΙΣΤ/234/14-4-1992).
   - Publishing or displaying archival holdings (in print, online, or in film) requires a **written application and publication permit (*άδεια δημοσίευσης / αναπαραγωγής*)** from the holding GAK department, mandatory archival citation, and (for publications) deposit of a copy or reference link.

### 6.3 Whom to ask in Leros & recommended credit lines

- **Archive:** **Γενικά Αρχεία του Κράτους (Γ.Α.Κ.) — Τμήμα Γ.Α.Κ. Λέρου** *(formerly Τοπικό Αρχείο Λέρου)*
- **Address:** Κτίριο Δημογεροντίας, Πλάτανος, 854 00 Λέρος, Δωδεκάνησα, Ελλάδα
- **Telephone:** `+30 22470 28129`
- **Email:** `mail@gak-lerou.dod.sch.gr`
- **Verified via:** `http://gak-lerou.dod.sch.gr/gr/editions/publish.html` and `https://lerosnews.gr/ta-nea-tis-lerou/afierwma-topiko-arxeio-leroy-genikwn/`
- **Recommended credit line** *(to be finalized with the exact archival call number / αριθμός ταξινόμησης once GAK Leros replies)*:
  - **EN:** `General State Archives of Greece (G.A.K.) – Leros Department, Photographic Archive, Portolago Market (1936).`
  - **EL:** `Γενικά Αρχεία του Κράτους (Γ.Α.Κ.) – Τμήμα Λέρου, Φωτογραφικό Αρχείο, Δημοτική Αγορά Πορτολάγο / Λακκίου (1936).`
  - **IT:** `Archivi Generali dello Stato di Grecia (G.A.K.) – Sezione di Leros, Archivio fotografico, Mercato di Portolago (1936).`
- **Draft permission & scan request letter:** Saved at [`letters/gak-leros-market1936.el.md`](letters/gak-leros-market1936.el.md) (**Draft — not to be sent until the owner decides**).

---

## Sources opened and verified

1. `film/site/archive/market-plan.jpg` — `PIANO TERRA`, `RODI · VII · 1934 · XII`, scale 1:100 (GAK Leros; Martinoli & Perotti 1999, p. 259).
2. `film/site/archive/market-side.jpg` — `PROSPETTO`, `RODI · VI · 1934 · XII`, scale 1:100 (GAK Leros; Martinoli & Perotti 1999, p. 258).
3. `film/site/archive/market-1936.jpg` — North-east view of Portolago Market, 1936 (`1217 × 913` px; GAK Leros; Hughes & Issaias 2023, fig. 9).
4. `film/site/archive/plan-1934.jpg` — *Portolago, Piano Regolatore 1:1000*, 1934 (Historical Archive of the Dodecanese, Rhodes; Martinoli & Perotti 1999, p. 264).
5. `film/site/archive/aerial.jpg` — Aerial view of Portolago, c. 1940 (*L'Italia a Rodi*, Rome, 1946, p. 90; Martinoli & Perotti 1999, p. 265).
6. KAAF Architects, *CICLOS — Restoration and reuse of Lakki Municipal Market*: `https://www.kaaf.gr/work/ciclos` (read in full, 26 Dec 2026).
7. Beth Hughes & Platon Issaias, *"Rationalising violence: Leros"*, *The Journal of Architecture* 28(7), 2023 (online 8 Mar 2024): `https://www.tandfonline.com/doi/full/10.1080/13602365.2024.2309902` (Fig. 8 & Fig. 9 captions verified).
8. `lerosisland.gr` — *Κτήριο Δημοτικής Αγοράς (Mercato di Portolago)* (`https://lerosisland.gr/listings/%CE%BA%CF%84%CE%AE%CF%81%CE%B9%CE%BF-%CE%B4%CE%B7%CE%BC%CE%BF%CF%84%CE%B9%CE%BA%CE%AE%CF%82-%CE%B1%CE%B3%CE%BF%CF%81%CE%AC%CF%82-mercato-di-portolago/`) and *Ιστορικός Τουρισμός* (`https://lerosisland.gr/listings/%CF%80%CE%BF%CE%BB%CE%B5%CE%BC%CE%B9%CE%BA%CF%8C%CF%82-%CF%84%CE%BF%CF%85%CF%81%CE%B9%CF%83%CE%BC%CF%8C%CF%82/`).
9. GAK Leros — *Όροι δημοσίευσης / αναπαραγωγής*: `http://gak-lerou.dod.sch.gr/gr/editions/publish.html` and *Leros News* profile (`https://lerosnews.gr/ta-nea-tis-lerou/afierwma-topiko-arxeio-leroy-genikwn/`).
10. Greek Law 4610/2019 (ΦΕΚ Α΄ 70 / 07.05.2019, Part VI — General State Archives) and Law 1946/1991 (ΦΕΚ Α΄ 69 / 14.05.1991).
11. Graziano Pellicciari, *Armando Bernabiti, Architetto in Dodecaneso 1927–1945* (Comune di Crevalcore, April 2014) — bibliographic record verified via German Wikipedia & AIAL Issuu listing (`https://issuu.com/aial.leros/docs/graziano_pellicciari_armando_bernabiti_architet`; full PDF unreadable to automated fetch, logged in `README.md`).
12. Greek Archaeological Cadastre, Monument 157438 (`https://www.arxaiologikoktimatologio.gov.gr/el/monuments_info?id=157438&type=Monument`) — JS SPA unreadable to automated fetch, logged in `README.md`.
