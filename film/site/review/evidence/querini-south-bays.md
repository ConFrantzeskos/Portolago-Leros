# Via Querini Stampalia South Row (`1ª ZONA`): Settling 7 vs. 8 Bays (`E89`)

**Order:** [`film/site/review/briefs/antigravity.md`](../briefs/antigravity.md) (28 December 2026, 12:24 UTC), Item 2  
**Branch:** `antigravity/evidence`  
**Question:** In `E77`, the evidence desk counted **eight** bays on the south row of Via Querini Stampalia (`1ª ZONA`) from AIAL panel 18 and DICAR pp. 39–40; the builder modelled **seven** (`~5.07 m` pitch). Which is right?

---

## Verdict: **SEVEN (`7`) BAYS WERE BUILT** (`2` shallow western + `5` deep eastern)

The conflict between `E77` (`8`) and the builder (`7`) is completely resolved by comparing the **1934 setting-out plan** against **orthographic satellite imagery (`ESRI z18`, `0.4761 m/px`), `KAAF 2024` (`4564 × 3000`), and the `1940` aerial (`aerial.jpg`)**:

1. **What was planned (`panel 18`, redrawn in `DICAR pp. 39–40`):** **`8` equal bays** (`3` shallow western bays `0.00–0.38` + `5` deep eastern bays `0.38–1.00`). Measured against DICAR p. 40's `0–50 m` scale bar (`716 px = 50 m`, `14.32 px/m`), the 8-bay front was planned as **`40.28 m`** (`5.03 m/bay`), leaving a narrow `~5 m` courtyard passage at the west end beside *G. Lulludia*.
2. **What was actually built (1935–38, proven by `1940` aerial + `ESRI z18` + `KAAF 2024`):** **The westernmost shallow bay (`Bay 1` of panel 18) was never built.**
   - **Orthographic length (`ESRI z18`, `0.4761 m/px`):** Calibrated directly across the street against the 10-bay **north row (`2ª ZONA`)**, which carries the written Italian dimension **`50.00` m** on panel 18 and measures **`104 px = 49.5 m`** (`1%` accuracy) on ESRI z18, the built **south row** measures only **`76.0–76.5 px = 36.2–36.4 m`** (`~4 m` shorter than DICAR's `40.28 m`). Its west end starts `20.5 px` (`~9.8 m`) further east than the north row, leaving a wide **`~10.7 m` west courtyard** (filled by the large palm tree in `aerial.jpg` of 1940 and courtyard trees today) instead of panel 18's `~5 m` passage.
   - **Shallow-to-deep back-wall step shifts from `0.38` (`3/8`) to `0.30` (`≈ 2/7`):** On both **ESRI z18 (`0.303`)** and **`aerial.jpg` of 1940 (`0.305`)**, the back wall steps deeper into the courtyard at **`~0.30`** of the front's length — proving this 7-bay footprint is **original 1935–38 construction**, not a post-war alteration.
   - **Exact roof-section arithmetic on ESRI z18 (`36.2 m` total):**
     - **West shallow roof (`0.000–0.303`):** **`10.95 m`** = **`2` bays** (`~5.47 m` avg, split by its back-wall alcove at `~6.0 m + 5.0 m`; `3` bays in `10.95 m` would be `3.65 m` wide, 28% narrower than the deep bays and contradicting the equal-bay pitch).
     - **Deep tan roof (`0.303–0.441`):** **`5.00 m`** = **`1` bay**.
     - **Deep white roof (`0.441–0.724`):** **`10.24 m`** = **`2` bays** (`5.12 m/bay`).
     - **Deep east grey roof (`0.724–1.000`):** **`10.00 m`** = **`2` bays** (`5.00 m/bay`).
     - **Total built:** **`2 + 1 + 2 + 2 = 7` bays** (`5.05 m/bay` across the 5 deep bays — matching the builder's **`5.07 m`** from `querini.jpg` to `2 cm`).
3. **Result for `querini.py`:** Keep **7 bays** (`2` shallow western + `5` deep eastern, `~5.07 m` pitch). Update `querini-card-audit.md` / `[querini]` notes so panel 18 / DICAR pp. 39–40 are cited as the **8-bay unbuilt setting-out scheme** rather than a contradiction of the 7-bay built row.

---

## Source-by-Source Bay Table (West `0.000` → East `1.000`)

*Every share is measured along the curved streetfront from the west end of the single-storey row (`0.000`, beside the west courtyard) to the east end (`1.000`, beside the east courtyard gate).*

### 1. Summary Across All Required Sources

| Source | South-row bays shown | Shallow / Deep split (share) | Which bays are doors | Notes |
|---|---:|---|---|---|
| **DICAR p. 39** (`sabudia_28.10.23-2_giglio` p. 39, `3000×2250`) | **8** *(planned)* | `3` shallow (`0.000–0.382`) + `5` deep (`0.382–1.000`) | **All 8 bays (1–8)** carry centred shop-door opening marks; plus gates in west & east courtyard walls | CAD redrawing of panel 18 with red canopy and door ticks |
| **DICAR p. 40** (`sabudia_28.10.23-2_giglio` p. 40, `3000×2250`) | **8** *(planned)* | `3` shallow (`0.000–0.388`) + `5` deep (`0.388–1.000`) | **All 8 bays (1–8)** drawn identically as open shopfronts between slender T-piers | Scale bar `0–50 m` (`716 px` = `14.32 px/m`) gives `40.28 m` total (`5.03 m/bay`) |
| **AIAL Panel 18** (`mostra_razion.-18.jpg`, `771×600`, 1934–35 plan) | **8** *(planned)* | `3` shallow (`0.000–0.379`) + `5` deep (`0.379–1.000`) | **None marked** (lot/parcel setting-out plan only; no openings drawn) | Original Italian setting-out plan for `1ª ZONA` & `2ª ZONA` (`50.00 m` written on north row) |
| ***The Leros Way* `19.jpg`** (`528×687`, c. 1938 looking east) | **0** *(south row off-frame)* | n/a | **None visible** | Looks **east** toward *Casa del Balilla*; the canopy edge, iron gate & 2-storey corner block on the left are the **north row (`2ª ZONA`, *Castori*)**. South row is off-frame right (only its shadow crosses the right street). *(Accompanying article text lists 8 remembered trades — Mescita, Calzolaio, Frutta e verdura, Salsamenteria, Merceria, Emporio, Tabacchi e Sali, Panificio — without ground photo proof of 8 doorways.)* |
| **Delcampe `2660943938` (`688×1131`) & `2660943824` (`727×1131`, 1940)** | **0** *(wrong street)* | n/a | **None visible** | **Both cards print the exact same negative** (identical 3 sailors, cyclist, right-corner bystander, clouds, flag = one witness) looking east down **Via dei Veneziani** between the Cinema south flank (left) and the **north front of `2ª ZONA`** (right). Via Querini's south row lies one block south behind the right building. |
| **ESRI World Imagery z18** (orthographic today, `0.4761 m/px`) | **7** *(built; 4 roof sections)* | `2` shallow (`0.000–0.303`, `10.95 m`) + `5` deep (`0.303–1.000`, `25.24 m`) | **Hidden under canopy** from above | Total length **`36.2–36.4 m`** (`7` bays at `~5.1 m`; calibrated on north row `49.5 m` vs `50.00 m` written). Roof seams at `0.303`, `0.441`, `0.724` divide cleanly into `2 + 1 + 2 + 2` bays. |
| **KAAF 2024 drone 4** (`4564×3000`, oblique from SW) & **drone 2** (`4564×3000`) | **7** *(built; 4 roof sections)* | Raw oblique `0.000–0.258` shallow + `0.258–1.000` deep *(foreshortened toward W)* | **Hidden under canopy** (camera looks at back walls from SW) | Shows the exact same 4 roof blocks as ESRI (`west shallow dark-grey`, `deep tan`, `deep white`, `east deep grey w/ raised parapet & 2 vents`) plus the `~10.7 m` wide west courtyard. |
| **`aerial.jpg` (1940)** *(corroborating historical aerial)* | **7** *(built)* | Shallow west (`0.000–0.305`) + deep east (`0.305–1.000`) | **Hidden under canopy** from above | Proves the `~10.7 m` west courtyard (with palm tree) and `0.305` back-wall step existed in 1940. |
| **`querini.jpg` & AIAL panel 17** *(street views looking west)* | **2 full + start of 3rd** *(easternmost ~`0.71–1.00`)* | Deep eastern end only | **Bays 7 (`0.86–1.00`) & 6 (`0.72–0.86`) are full-height shop doors** with pale sign panels above; Bay 5 partly visible; east courtyard iron gate immediately east (`>1.00`) | Convex street curve hides Bays 1–5 from the east end. No pre-1950 street photograph looking across Bays 1–5 has been found online. |

---

### 2. Exact Bay Start & End Shares (`0.000–1.000`, West → East)

#### A. Planned 8-Bay Schemes (`Panel 18`, `DICAR p. 39`, `DICAR p. 40`)

| Bay (W → E) | Depth | AIAL Panel 18 (`226.7 px`) | DICAR p. 39 (`454.1 px`) | DICAR p. 40 (`576.8 px`, `40.28 m`) | DICAR p. 40 width (m) | Doors? |
|---|---|---:|---:|---:|---:|---|
| **Bay 1** *(unbuilt)* | Shallow | `0.000 – 0.126` | `0.000 – 0.127` | `0.000 – 0.128` | `5.16 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 2** | Shallow | `0.126 – 0.257` | `0.127 – 0.251` | `0.128 – 0.258` | `5.24 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 3** | Shallow | `0.257 – 0.379` | `0.251 – 0.382` | `0.258 – 0.388` | `5.24 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 4** | Deep | `0.379 – 0.509` | `0.382 – 0.503` | `0.388 – 0.510` | `4.91 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 5** | Deep | `0.509 – 0.632` | `0.503 – 0.631` | `0.510 – 0.637` | `5.12 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 6** | Deep | `0.632 – 0.754` | `0.631 – 0.755` | `0.637 – 0.757` | `4.83 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 7** | Deep | `0.754 – 0.880` | `0.755 – 0.874` | `0.757 – 0.880` | `4.95 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |
| **Bay 8** | Deep | `0.880 – 1.000` | `0.874 – 1.000` | `0.880 – 1.000` | `4.83 m` | Yes (p. 39 & p. 40); unmarked (p. 18) |

#### B. Built 7-Bay Row (`ESRI z18` Orthographic Today, `KAAF 2024` Drone 4, `1940` Aerial, `querini.jpg` / `Panel 17`)

| Roof Section (W → E) | Built Bays | ESRI z18 Orthographic Share (`36.2 m`) | ESRI Width (m) | KAAF 2024 Drone 4 Raw Oblique Share (`731.4 px`) | `1940` Aerial (`158.1 px`) | Individual Bay Shares (Orthographic) | Doors Observed |
|---|---|---:|---:|---:|---:|---|---|
| **Sec 1** (west shallow dark-grey, w/ back alcove) | **Bays 1–2** (`2` shallow) | `0.000 – 0.303` | `10.95 m` | `0.000 – 0.258` | `0.000 – 0.305` | Bay 1: `0.000–0.151` (`~5.5 m`)<br>Bay 2: `0.151–0.303` (`~5.5 m`) | Hidden under canopy (`not known` from street photo) |
| **Sec 2** (deep tan roof) | **Bay 3** (`1` deep) | `0.303 – 0.441` | `5.00 m` | `0.258 – 0.402` | *(within `0.305–1.000`)* | Bay 3: `0.303–0.441` (`5.00 m`) | Hidden under canopy (`not known` from street photo) |
| **Sec 3** (deep white waterproofed roof) | **Bays 4–5** (`2` deep) | `0.441 – 0.724` | `10.24 m` | `0.402 – 0.703` | *(within `0.305–1.000`)* | Bay 4: `0.441–0.582` (`5.12 m`)<br>Bay 5: `0.582–0.724` (`5.12 m`) | Hidden under canopy (Bay 5 edge peeks in `querini.jpg`) |
| **Sec 4** (east deep grey roof, raised parapet & 2 vents) | **Bays 6–7** (`2` deep) | `0.724 – 1.000` | `10.00 m` | `0.703 – 1.000` | *(within `0.305–1.000`)* | Bay 6: `0.724–0.862` (`5.00 m`)<br>Bay 7: `0.862–1.000` (`5.00 m`) | **Confirmed full-height shop doors** in `querini.jpg` & `panel 17` (`5.07 m` pitch), with east courtyard iron gate at `>1.00` |

---

## Links & Sources Opened

- **AIAL Panel 18 (`771×600`):** <https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-18.jpg>
- **AIAL Panel 17 (`750×480`):** <https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-17.jpg>
- **Politecnico di Bari (DICAR), `sabudia_28.10.23-2_giglio` p. 39 & p. 40 (`3000×2250`):** `https://image.isu.pub/240405150930-84b455bec28a6ddb1d770a534beff5cb/jpg/page_39.jpg` & `page_40.jpg`
- ***The Leros Way* `19.jpg` (`528×687`) & commercial housing article:** <https://the-leros-way.com/wp-content/uploads/2024/07/19.jpg> and <https://the-leros-way.com/about_leros/the-commercial-housing-area-of-portolago/>
- **Delcampe `2660943938` (`688×1131`) & `2660943824` (`727×1131`):** <https://www.delcampe.net/en_GB/collectables/postcards/greece/lib08-2381-cartolina-egeo-porto-lago-via-nazionale-2660943938.html> & <https://www.delcampe.net/en_GB/collectables/postcards/greece/lib08-2411-cartolina-egeo-porto-lago-via-nazionale-1940-2660943824.html>
- **KAAF 2024 drone photographs (`4564×3000`):** <https://www.kaaf.gr/work/ciclos> (`photo-kostis-aghghelopoylos-4-n-68610189d4303.jpg` & `photo-kostis-aghghelopoylos-2-n-6861019f5b899.jpg`)
- **ESRI World Imagery zoom 18 vertical satellite mosaic** (tile `z=18, x=150626..150628, y=101913..101915`, `0.4761 m/px` at `37.131°N`)
- **Repository archives:** [`film/site/archive/aerial.jpg`](../../archive/aerial.jpg) (1940), [`film/site/archive/querini.jpg`](../../archive/querini.jpg)
