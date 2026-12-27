# Audit of the Four Project Standards (`buildings.md`, `land.md`, `streets.md`, `rooms.md`)

*Evidence Desk (`antigravity/evidence`) — 27 December 2026 (`Team 6 #6`, per `briefs/antigravity.md` 01:49 UTC). Every factual statement in `pipeline/vision/standards/buildings.md`, `land.md`, `streets.md`, and `rooms.md` was tested against primary laws, period photographs, manufacturer/museum specifications, and our independently verified `evidence/` dossiers.*

---

## Summary: Nine Concrete Fixes / Refinements Caught

| # | Sheet & line | Current text | Verdict | Verified correction & source |
|---|---|---|---|---|
| 1 | `streets.md:L25` | *"Plates read `EGEO` and no number, since none is known."* | **WRONG — FIX** | **`EGEO` was never an Italian vehicle plate code.** Under the Kingdom of Italy's colonial/military registration system (Bellini, Gallina & Taverna, *Un secolo di targhe*, Genova 2000, pp. 36–42, 92–94; *Sigle automobilistiche italiane*), civilian vehicles in the Dodecanese carried **`RD`** or **`Rodi`** from 1935 to 1943 (white on black with Maltese cross; **`R`** in 1925–35); Aegean Government vehicles carried **`GE`** (*Governo delle Isole Italiane dell'Egeo*, 1924–43); and military vehicles carried **`R.M.`** / **`RM`** (*Regia Marina*), **`R.E.`** (*Regio Esercito*), or **`R.A.`** (*Regia Aeronautica*). |
| 2 | `rooms.md:L33` | *"The film's day is 21 April 1938, when the hotel opened: flags out, awnings down, tables set."* | **STALE — FIX** | Act II of the Main Film is now **Thursday 6 April 1939** (`answers.md`, 27 Dec 01:16 UTC), three days before Easter Sunday 9 April 1939 (after the Cinema opened in Oct 1938). On 21 April 1938 the Cinema was not even open yet; on 6 April 1939 (an ordinary weekday before Easter, NOT *Natale di Roma*), only state/military staffs carry flags — no feast bunting or gala hangings. Keep `21 April 1938` only if reserved explicitly for the hotel-opening still, and name **6 April 1939** for Act II. |
| 3 | `buildings.md:L35` | *"No building here has a written record of its first colour, apart from the cinema."* | **INACCURATE — FIX** | Overstates the gap and contradicts `evidence/first-colours.md`. Written archival/scholarly records of pre-1940 exterior finish exist for at least **seven** buildings/sites: **Cinema** (white, cream, red — M&P pp. 250–251 via Raspollini p. 51), **Market** (white & red plaster + exposed facing brick — M&P pp. 258–259 via Raspollini pp. 41–44), **Primary School** (alternating white & cream plaster + yellow cathedral glass in chapel — M&P pp. 268–270 via Raspollini pp. 59–61), **Town Hall square wings** (white plaster — M&P p. 261 via Raspollini p. 70), **San Francesco** (bare dressed Rhodian *poros* ashlar, unplastered — M&P p. 246 via Raspollini p. 75), **Palazzine & Catholic Cemetery** (white plaster — Raspollini p. 89; `aial.gr`), and **Monte Patella Listening Wall** (uniform yellow ochre with red trench-edge graduations — physical paint find, Alberghini Maltoni 2015, 2024). Replace with: *"Exact pigment shades are unrecorded, though archival texts specify white/cream/red plaster or bare stone for seven buildings (`first-colours.md`)."* |
| 4 | `streets.md:L25` | *"the Balilla (3.60 × 1.40 × 1.57 m), the 1100 (4.03 × 1.48 × 1.55)."* | **MINOR SLIP (~2.5%)** | The 1934–37 **Fiat 508B Balilla** 4-speed berlina measured **`3.515 × 1.400 × 1.530 m`** (the 1932–34 3-speed 508A was shorter still, ~`3.145 m`; `it.wikipedia` Fiat 508 Balilla). `3.60 × 1.57 m` is +8.5 cm long and +4 cm tall. The 1937–39 **Fiat 508C / 1100** berlina (`4.020 × 1.482 m`) matches `4.03 × 1.48 m` within 1 cm. |
| 5 | `land.md:L20` | *"A few low white houses, walled orchards and vines on the drier land round it... It was largely marsh. Don't draw farmland."* | **INTERNAL TENSION — REFINE** | The final prohibition (*"Don't draw farmland"*) clashes with the preceding sentence (*"walled orchards and vines on the drier land round it"*) and with `against.md` §1.1/§2.3. Clarify spatially: **keep the lowest winter basin behind the shore as wet reeds and channels (no ploughed fields)**, while allowing the **drier perimeter and rising terraced hillsides** to carry walled gardens, orchards, vines, and stone terraces. |
| 6 | `buildings.md:L25` | School row omits the nursery porthole grilles & Oratory floor height. | **INCOMPLETE — ADD** | Add to the School row (`fleet/building-school.check.md` S11–S14): **four circular latticed grilles** on the curved nursery wing (six total, not three) and **Oratory floor at `+4.50 m`** (not `5.50 m`), so nobody repeats the two bugs already caught in `school.py`. |
| 7 | `rooms.md:L32` | *"With the crown on the state's own and the forces' buildings, without it on the town hall, shops and houses (law of 24 December 1925)."* | **HOLDS — ADD NUANCE** | **Statutorily sound** under **R.D.L. 24 settembre 1923, n. 2072 / Legge 24 dicembre 1925, n. 2264** Arts. 1–3 (`evidence/dress.md` & `flags-hq.md`). Add one clarifying phrase: because Portolago's ***Regia Scuola*** and ***Regie Poste*** were run directly by the Aegean Government (*enti governativi*), they took the **crowned** State flag, while the *Municipio* and *Mercato* flew **uncrowned** (even though the *Municipio*'s ceramic coat of arms bore a crown). Also note that under **R.D. 25 marzo 1860**, the *Regia Marina* and State crown carried a red inner cap (*tocco rosso*). |
| 8 | `streets.md:L31` | *"Submarines dark over green until early 1941."* | **HOLDS — REFINE** | Verified (`betasom.it`, `arsmilitaris.org`): Regia Marina 600-series *Adua*-class submarines at Leros (1938–40) wore **dark blue-grey / iron-grey** (*grigio-azzurro scuro / grigio ferro*) above the waterline over **antifouling green** (*verde antivegetativo*) below, shifting to wartime mottled camouflage from late 1941. Refine `"dark"` to `"dark blue-grey"` and note peacetime conning-tower pennant letters were carried until June 1940. |
| 9 | `rooms.md:L24` | *"Only `Al Sovrano dei Profumi` is known by its sign."* | **HOLDS (for private shops)** | Confirmed for **private commercial shopfronts** (`querini.jpg` / *Via Querini Stampalia*). Public buildings have verified period inscriptions (`MUNICIPIO DI PORTOLAGO`, `REGIA DOGANA`, `INFERMERIA AUTONOMA R. MARINA`, `CASA LITTORIA`, `CINEMA TEATRO ROMA`, `ALBERGO ROMA`), which `rooms.md:L28` already separates under Lettering. |

---

## Sheet-by-Sheet Verification Log (Claims That Hold)

### A. `pipeline/vision/standards/buildings.md`
- **Market (`L20`):** Ring `+5.8%` (~19 m across, turned 10.54°), tower `19.85 m`, SE *Pescheria*, west-gate butchers, two palms in court — **HOLDS** (`fleet/building-market.check.md`, `dimensions.csv`).
- **Cinema (`L21`):** Hall `15 m` wide (`15.15 m` Pitsinos 2015), off-white/cream/red, honeycomb grilles — **HOLDS** (`fleet/building-cinema.check.md`).
- **Hotel (`L22`):** Original tower without the 1954–55 flat white top — **HOLDS** (`fleet/building-hotel.check.md`). Note: `L22` says *"tower without the segmental arches"* — confirm against `albergo-roma.jpg` (arched openings on the wings, plain tall dark vertical bays on the tower).
- **Town hall (`L23`):** Round tower with staff, seaward wing standing in 1938, 12-tile ceramic municipal arms — **HOLDS** (`fleet/building-townhall.md`).
- **Church (`L24`):** Built ~`0.45 m` taller than drawn sheets (`9.38 m` nave, `16.45 m` tower) — **HOLDS** (`dimensions.csv`, `fleet/building-church.md`).
- **Sailors' barracks (`L26`):** `61.25 m` along quay, `15.07 m` wing depth (July 2021 survey, ΦΕΚ Δ 433 / 25 May 2023), full second storey in centre, 1944 pink unproven for 1938 — **HOLDS** (`fleet/building-barracks.md`).
- **Caserma Regina (`L27`):** `67.6 m` long, 10 windows, 1.45% street climb, built differs from 1934 design — **HOLDS** (`fleet/building-regina.md`).
- **Naval hospital (`L28`):** Four ranges around a `34 × 28 m` court — **HOLDS** (`fleet/building-hospital.md`).
- **Naval store (`L31`):** In scaffolding on 4 November 1935 (`10_caserma.marinai-4.11.35.jpg`), NOT begun in 1939 — **HOLDS** (`evidence/base.md`).
- **Colour rule (`L35`):** **FLAGGED above (#3)** — seven buildings have written pre-1940 finish/colour records in `first-colours.md`.

### B. `pipeline/vision/standards/land.md`
- **Grid (`L5`):** UTM 35N origin `(484248.950, 4113389.371)` — **INTERNAL STANDARD (holds)**.
- **Hills & terraces (`L16`):** Bare slopes with dry-stone terraces in 1913 & Aug 1943, no Merikia pine wood before 1943, trees concentrated in the plain — **HOLDS** (confirmed by builder's 1913/1943 overlay; detailed species/dates coming from Team 3 in `evidence/green.md`).
- **Before the town (`L20`):** **FLAGGED above (#5)** — resolve internal tension between `"walled orchards and vines"` and `"Don't draw farmland"`.
- **Shore & tide (`L24–38`):** Micro-tidal Aegean range (~10–20 cm, `"hardly a hand's breadth or two"`), sheltered bay with short wind ripples rather than ocean swell, no modern marina/breakwater, wartime net booms across bay mouth — **HOLDS** (`wrecks.md`, `nets.py`).

### C. `pipeline/vision/standards/streets.md`
- **Paving (`L5`):** Pale cambered surfaces in 1938; main roads called asphalted by Nov 1940 — **HOLDS** (`street-furniture.md`).
- **Seafront rail & lamps (`L14–15`):** `0.56 × 0.86 m` domed piers at `4.5 m`, single `0.52 m` pipe, scrolled iron standard halfway, `7.3 m` octagonal eagle-wing hanging-globe posts (distinct from plain Merikia post and later 3-globe posts) — **HOLDS** (`street-furniture.md` §1.2, 4-photo verification).
- **Vehicles & plates (`L25`):** **BROKEN on `EGEO` plates (#1 above)** and **minor +8.5 cm slip on Fiat 508 Balilla (#4 above)**.
- **Submarines (`L31`):** **HOLDS with refinement (#8 above)**.

### D. `pipeline/vision/standards/rooms.md`
- **Design dates & sizes (`L7–10`):**
  - Giuseppe Terragni, **Lariana** chair: designed **1936** (Casa del Fascio, Como), high-back height **`0.927 m`** (`93 cm`, Zanotta spec) — **HOLDS** for 1938 & April 1939.
  - Giuseppe Terragni, **Sant'Elia** armchair: designed **1936**, height **`0.79 m`** — **HOLDS**.
  - Pietro Chiesa, **Luminator** (FontanaArte): designed **1933**, height **`1.87 m`** — **HOLDS**.
  - Gio Ponti, **Bilia** (FontanaArte): designed **1932**, height **`0.43 m`** — **HOLDS**.
  - **Olivetti M40**: introduced **1930** (`dress.md`, `italian-texts.md`) — **HOLDS**.
  - Unfurnished INCIS quarters (`L8`, R.D. 1165/1938) — **HOLDS** (`a-north.md`).
- **Bathrooms (`L18`):** Loose cast-iron bath on feet, basin, high cistern with chain, cross-head taps, painted walls without tiles (INCIS ban on majolica/tiles) — **HOLDS** (`a-north.md`, `bath-check.md`).
- **Flags (`L32`):** **HOLDS with State-school/post-office nuance (#7 above)**.
- **Film date (`L33`):** **STALE (`21 April 1938` vs `6 April 1939`) — FLAGGED above (#2)**.
- **Hospital Red Cross flag (`L34`):** White flag with red cross (1936 photo) — **HOLDS** (`fleet/building-hospital.md`).
- **Post-1943 flags (`L37`):** British & Italian (Sept–Nov 1943), German without emblem (Nov 1943–May 1945), British BMA (May 1945–March 1947), Greek (1947–48) — **HOLDS**.
