# Audit of `[market]` Card in `pipeline/vision/canon/shells.toml` (`E73`)

**Order:** `film/site/review/briefs/antigravity.md` (27 December 2026, 19:04 UTC), Item 3  
**Branch:** `antigravity/evidence`  
**Target audited:** [`pipeline/vision/canon/shells.toml`](../../../../pipeline/vision/canon/shells.toml) (`[market]`, lines 9–15, from commit `aede8b6`).  
**Questions answered:**
1. Is every source named on the `[market]` card real, and is it said truly what it shows?
2. Is any measured drawing or photograph missing that the evidence desk knows of?

---

## 1. Verification of Every Named Source & Statement on `[market]`

| Field & Named Source in `shells.toml` | Real? | Accurate about what it shows? / Corrections needed |
|---|---|---|
| `searched`: `"The archive's index"` | **Yes** | Real (`film/site/archive/{market-plan.jpg,market-side.jpg,market-1936.jpg,aerial.jpg,albergo-roma.jpg,plan-1934.jpg}` + `data/market/`). |
| `searched`: `"the General State Archives' sheets"` | **Yes, but underspecified — EIGHT sheets are published in Raspollini (2020) `Figg. 2–9` (PDF pp. 21–23)** | Spell out the full GAK Leros set so no sheet sits unused: (1) `Fig. 2` ground plan `PIANOTERRA` (`RODI · VII · 1934 · XII`, 1:100 = `market-plan.jpg` / M&P p. 259); (2) `Fig. 3` first-floor plan `PIANTA I° PIANO` (`1:100`, with door-material legend `C`/`A`/`C-A`); (3) `Fig. 4` tower II–III–IV floor plans (`1:100`, caretaker's apartment & 4th-floor `SERBATOIO` + `TERRAZZA`); (4) **`Fig. 5` cross-section `SEZIONE` (`RODI - VII - 1934 - XII`, `1:100`, fully figured!)**; (5) `Fig. 6` south elevation `PROSPETTO LATERALE` (`RODI - VI - 1934 - XII`, 1:100 = `market-side.jpg` / M&P p. 258); (6) `Prospetto verso piazza` (west elevation, M&P p. 258); (7) **`Fig. 7` `PART. DEI BANCHI DELLE MACELLERIE E VENDITA ORTAGGI` (inner ring stalls & columns)**; (8) **`Fig. 8` `PARTICOLARE DEGLI INFISSI DEI NEGOZI SOTTO AI PORTICI DELLA TORRE` + office/apartment doors (`RODI - VI - 1935 - XIII`, `1:20` & `1:10`)**; (9) **`Fig. 9` full-size window/roller-shutter detail (`PART. IN GRAND. NATURALE`, `RODI - VI - 1935 - XIII`)**. |
| `solved`: `"the ground plan and the four elevations of 1934"` | **Needs verification** | Only **two** 1934 elevations appear in Martinoli & Perotti (1999, p. 258: south `market-side.jpg` and west `Prospetto verso piazza`) and only **one** (south, `Fig. 6`) in Raspollini (2020). If the builder holds archival scans of the north and east 1934 elevations from GAK Leros, name them explicitly; otherwise narrow `"four elevations"` to the sheets actually held. |
| `searched` / `solved`: `"KAAF's measured drawings of today"` | **Yes** | Real (`kaaf.gr/work/ciclos`: `STR 07`, `K.1`, `KM.1–4`, `T2`, `Detail 05` `MK.4–7`). Keep the caveat from `mercato-shell.md` §1 S6: `kaaf.gr` mixes existing survey (`B`) with 2019 museum proposals (`E`, e.g., ground-floor tower stair & 2nd-floor garden) and lacks a direction key on `MK.4–7` and `T2`. |
| `searched` / `off`: `"the exhibition panels"` / `"the view from the jetty"` | **Real, but missing from `pictures`!** | `off` explicitly relies on **AIAL exhibition panel 24 (`mostra_razion.-24.jpg`, 1944–1949 timber jetty view)** to place the south clock dial `0.40 m` east of centre, and **AIAL exhibition panel 23 (`mostra_razion.-23.jpg`)** proves both west and south clock dials hung pre-1943 (`archive-round2.md` §4f). **Add both `exhibition panel 23` and `exhibition panel 24` to `[market]` `pictures`!** |
| `searched` / `pictures`: `"the Battle 80 booklet"` (`"print with the flag"`) | **Yes** | Real: AIAL 80th Battle of Leros booklet (2023), p. 11 bottom (SE view with Italian tricolour on tower, hedge cleared, S & E dials, c. 1939–early 1943). |
| `searched` / `pictures`: `"Arredo & Citta 2017"` (`"1935 print"`) | **Yes** | Real: Fondazione Neri, *Arredo & Città* 1/2017, p. 46 (also Pellicciari 2014, p. 108; SE view before east clock dial was mounted, c. late 1935–early 1936). |
| `pictures`: `"market-1936.jpg"`, `"aerial.jpg"`, `"albergo-roma.jpg"` | **Yes** | All three real and held in `film/site/archive/`. |
| `pictures`: `"a private photograph of today from the north-east"` | **Allowed by `layers.md`** | Permitted under `layers.md` (kept out of the repository; cannot be independently opened by the evidence desk). |
| `inferred`: **`"How the shop front and the two big windows on the west are divided"`** | **OVERSTATED — 1935 DETAIL SHEET EXISTS!** | **GAK Leros sheet `RODI - VI - 1935 - XIII` (Raspollini `Figura 8`, PDF p. 23, top-left, `SCALA 1:20`)** is explicitly titled **`PARTICOLARE DEGLI INFISSI DEI NEGOZI SOTTO AI PORTICI DELLA TORRE`** and draws the shopfront joinery under the tower portico with written dimensions (`2.60`, `2.60`, mullions, transoms, and door/window divisions)! Check this sheet before keeping those divisions marked `inferred`. |
| `inferred`: **`"The inside of the roof edge over the office wing"`** | **CHECK 1934 SECTION!** | **GAK Leros cross-section `RODI - VII - 1934 - XII` (`SCALA 1:100`, Raspollini `Figura 5`, PDF p. 22)** cuts straight through the office wing and figures the exact parapet/roof structure (`9.50` overall, `4.80`, `0.20`, `3.90`, `0.20`, `0.40` parapet, `3.55`, `0.25`, `5.00`). |
| `inferred`: `"The bars and the hinge side of the west and north gates"`, `"The cross bar in the glass of the stair bay"`, `"The rail of the small quarter-round terrace beside the loggia"`, `"Clocks on the south and west of the tower by 21 April 1938"`, `"What lies behind the open door in the north bay"` | **Accurate** | All five remain genuinely open/inferred for 21 April 1938 (note `Fig. 8` draws interior office/apartment doors and the tower-portico shopfronts, not the outer axial wrought-iron gates; `Fig. 9` draws a `2.40 × 1.20` rolling-shutter window). |
| `judged`: `{ codex = "hold", antigravity = "hold" }` | **Update after `E72`** | Update `antigravity = "passes"` per `E72` ([`judge-mercato.md`](judge-mercato.md)) once Codex completes its Round 2 judgement. |

---

## 2. Missing Photographs and Drawings for `[market]` That We Know Of

1. **HIGH VALUE — Missing 1936–1938 SE ground photograph:** ***The Leros Way* "Then & Now" card `45.webp` (`https://the-leros-way.com/wp-content/uploads/2024/10/45.webp`)** — surfaced in `E67` (`archive-round2.md` §4f). Shows the **south-east exterior, colonnade, canopy, and clock tower** at an intermediate date between `Arredo & Città` (`1935 print`, no dials) and `Battle 80` (`print with the flag`, S & E dials, hedge gone): in `45.webp`, the **east dial is installed while the south brick tower face is still BLANK**, and the thick front hedge is intact! Not listed in `[market]` `searched` or `pictures`.
2. **Missing from `pictures` (already cited in `off` / `E67`):**
   - **AIAL exhibition panel 24 (`https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-24.jpg` / *The Leros Way* `cinema-5.jpg`, 1944–1949)** — used in `off` for the south clock dial (`0.40 m` east of centre).
   - **AIAL exhibition panel 23 (`https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-23.jpg`, winter 1938–39 to 1940–41)** — shows both west and south clock dials on the Mercato tower behind *Albergo Roma*.
3. **Missing GAK Leros archival sheets published in Raspollini (2020), PDF pp. 21–23 (`https://webthesis.biblio.polito.it/16504/1/tesi.pdf`):**
   - **`Fig. 3`** (1st-floor plan `1:100`), **`Fig. 4`** (tower II–III–IV plans `1:100`), **`Fig. 5`** (figured 1934 cross-section `1:100` — essential for the inner ring & office roof!), **`Fig. 7`** (inner butcher/produce stalls & column details), **`Fig. 8`** (`RODI - VI - 1935 - XIII`, `1:20` tower-portico shopfronts & `1:10` doors), and **`Fig. 9`** (`RODI - VI - 1935 - XIII`, full-size rolling-shutter window detail).
4. **Missing public-domain / published modern photographs (for non-private verification):**
   - **Raspollini (2020), `Figg. 10–15` (PDF pp. 24–25)** — modern exterior & inner circular court photographs (especially `Fig. 13`, showing the inner court columns and floor, and `Fig. 14`, showing original surviving varnished wooden joinery on the north elevation!).
   - **Wikimedia Commons `File:Lakki_2005_04.jpg` (13 Oct 2005, CC0, Andreas Wolf 01)** — crisp colour photograph of the clock tower & corner.
   - **SAH (Nov 2025) Figs. 26 & 27** (`https://sah.org/wp-content/uploads/2025/11/26_Elfallah_Amalie_SAHfellow_R4-2-Large.jpg` & `27_Elfallah...`) — high-res 2025 views of the clock tower and brick arch under the tower.
5. **Known offline lead (not opened):** 1936 commercial postcard *"EGEO cartolina LERO - PORTOLAGO DIETRO IL MERCATO del 1936"* (philatelic listing logged in `building-market.md` §4 — proves a 1936 rear view existed, image not found online).
