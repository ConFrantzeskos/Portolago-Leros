# Portolago — Evidence Desk Summary

*Maintained on branch `antigravity/evidence` against builder HEAD `cfe280f` (`origin/claude/eloquent-lamport-3ip2o5`, merged 26 December 2026). Updated 26 December 2026 (E18).*

---

## Sites and documents refusing automated access (for builder/owner lookup)

*Per B9/B10 standing instruction, listed at the top so the builder or owner can open them directly:*

1. **`https://issuu.com/aial.leros/docs/le_vie_di_italia`** — Ardito Desio (1926), *"Lero, la perla del Dodecaneso"*, *Le Vie d'Italia* (TCI). Needed for `drain.md` / `ground.md`: does Desio describe the Lakki plain/marsh before 1930?
2. **`https://www.arxaiologikoktimatologio.gov.gr/el/monuments_info?id=157438&type=Monument`** — Greek Archaeological Cadastre, Monument 157438 (Lakki Municipal Market). Client-side JS SPA returning an empty shell to automated readers. Needed for B14 #1: exact ΥΑ/ΦΕΚ listing citation and post-war alteration notes.
3. **`https://issuu.com/aial.leros/docs/graziano_pellicciari_armando_bernabiti_architet`** — Graziano Pellicciari (2014), *Armando Bernabiti, Architetto in Dodecaneso 1927–1945* (Comune di Crevalcore). *(Builder already read p. 108 visually in `f5173f2`; caption/photographer credit still useful if visible.)*
4. **`https://sah.org/2025/11/05/italy-across-the-aegean-somewhat-of-a-rationalist-affair/`** & **`https://researchonline.rca.ac.uk/5784/`** — Amalie Elfallah (SAH 2025) & RCA repository page for Hughes & Issaias (blocked to automated fetch; Taylor & Francis full-text DOI opened instead).
5. **`https://www.byterfly.eu/islandora/object/librib%3A405510`** — Martinoli & Perotti (1999) full PDF (blocks automated fetches; check p. 230 bottom margin for whether a 19th legend line exists below `18` on `base-view.jpg`).
6. **`https://www.et.gr` (National Printing House of Greece)** — Verbatim PDF of **ΦΕΚ Α 248 / 28.09.1948** (Royal Decree 16 Sep 1948 constituting Municipality of Leros; requested in `letters/et-fek-greece.el.md`).
7. **Wikimedia Commons Admiralty Chart `1669` (*Ormos Lakki* 1961 crop):** `https://commons.wikimedia.org/wiki/File:Ormos_Lakki_Leros_cropped_from_Admiralty_Chart_No_1669_Harbours_and_Anchorages_in_the_Dodecanese_Islands,_Published_1961.jpg` (blocked automated fetch; check exact inset scale and whether the 1930s mooring pier is drawn).
8. **Digitized *Il Messaggero di Rodi* (1923–1940) and *Bollettino Ufficiale del Governo delle Isole Italiane dell'Egeo*** — Not open online (GAK Rhodes / Biblioteca Nazionale Centrale di Firenze / Biblioteca della Camera dei Deputati).

---

## Wrong claims and urgent corrections (fix first)

1. **NEW (`wrecks.md`, E17) — `film/site/archive/list.csv` L37 broken Laskaridis URL:** Change `/archives/41250` to live catalogue URL `https://laskaridisfoundationarchives.org/archives/ntounis/profile/41250`. Also note `bay-chart.jpg` (`1.07 m/px`, `2.6%` scan aspect distortion) bounds the mooring-pier outer edge to `16.1 ± 2.0 m` (consistent with `town.py`'s `15 m`, cannot resolve to ±1 m).
2. **`base.md` (E15) — Gonià building roles & `gonia-26` geometry (`gonia.py`, `places.json`):** `base-view.jpg` (Martinoli & Perotti p. 230) and AIAL confirm **`casarossa-27` (#1)** was **`Comando Base Navale`** (Naval Base HQ), **not** an *"officers' guest house"*, and **`gonia-26` (#3)** was **`Alloggi Ufficiali scapoli`** (single officers' quarters; customs office only post-WWII). Projective geometry from the 4 Nov 1935 parade print identifies `gonia-26` as the "second white house" over warehouse bays 1–5 (~9.5–10.0 m tall with a flat parapet roof, not `T = 7.10 m` hipped). *(Both role corrections adopted in `f5173f2`; `gonia-26` height test underway by builder.)*
3. **`market.md` (E14) — Market SE corner trade & west arcade (`fronts.py` L244, `places.json`):** July 1934 ground plan (`market-plan.jpg`) labels the open SE corner **`PESCHERIA`** (fish market), not a `salsamenteria`; June 1934 elevation (`market-side.jpg`) already draws the west arched arcade. *(Adopted in `f5173f2`.)*
4. **`places.json` L384–414 — Naval Hospital front & 1938 name (`claims.csv` C032, verdict: `wrong`):** Still describes the post-war rebuilt front (*"Its front is later than the rest, a rebuilding after the war"*), contradicting the builder's own B5/B6 model update from the 1936 photograph (*The Leros Way*, card 49 — raised pale parapet letters `INFERMERIA AUTONOMA R. MARINA` and white cross on a darker shield between two sprays over the door). Also omits contractor **Impresa Urban** (1935 plans, operational January 1936). **Fix:** Update `places.json` name, front description, and builder note to match the 1936 photograph.
5. **`captions/portolago-film.el.vtt` C1 — Greek caveat mistranslation (`claims.csv` C073, verdict: `wrong`):** Translates *"What stands in the streets is imagined"* as **`Όσα στέκονται στους δρόμους είναι φανταστικά`**. In modern Greek, `φανταστικά` means *"fantastic / wonderful"*, inverting the scholarly caveat. *(Applied per B6 — verify on next site export.)*
6. **`facts.csv` F24 — "7,500 people lived in the new township by 1936" (`claims.csv` C015, verdict: `wrong`):** Correctly excluded from the film and page; disproven from primary statistics. ISTAT's *VIII Censimento Generale della Popolazione (21 aprile 1936)*, Vol. V, p. 11 records **13,657** *popolazione presente* across the **entire island of Leros** (up **+7,499** from 6,158 in 1931, overwhelmingly military personnel).
7. **Moved to `sources disagree` in E11 (`claims.csv` C007):** Lepida headquarters build date (*Leros on Fire* `"tra il 1929 e il 1930"` vs. King Victor Emmanuel III's 24 May 1929 visit / AIAL 1928–30 — builder's `"about 1929"` in B6 is sound).
8. **Visual & model bugs flagged in `messages.md` E3 (status updated in B6/E11):**
   - `lepida.jpg` right flag: settled in B6 (follows 11 Nov 1933 print).
   - `cazzuni.jpg`: 3–4 loose limestone boulders on beaten-earth path (still to verify).
   - `cimitero-chapel.jpg`: cypresses shrunk per B6 *(note E11 retraction: our earlier E3/E6 citation of Capt. Aldo Cocchia July 1941 is retracted — neither Cocchia nor cypresses appear on `aial.gr/il-cimitero-di-portolago/`; young trees remain horticulturally appropriate for a cemetery drawn Oct 1936)*.
   - `ascolto.jpg` / `ascolto-within.jpg`: yellow-ochre plaster with **red azimuth graduations** along the corner edge of the trench (*al bordo angolare della fossa*); Galilei horn on central chamber documented only for the Messina twin (`recorded for one like it`); no written primary source found for 1939.
   - `merikia.jpg` / `merikia-tunnel.jpg`: sentry box updated per B6.

### Dimension discrepancies over 3% or 0.5 m (Pass 5, [`dimensions.csv`](dimensions.csv))

Most discrepancies below are deliberate photogrammetric corrections in `pipeline/vision/survey.py` (where the built town differed from printed plans). Both internal conflicts spotted in Pass 5 were resolved by the builder in B6:

1. **Albergo Roma (`hotel.py` vs. `survey.py`) — RESOLVED in B6:** West wing setback unified at **1.2 m** behind the tower.
2. **Customs House (`customs.py`) — RESOLVED in B6:** Plan width confirmed at **22.4 m** along the sea (following the sheet, documented in `customs.py`).
3. **Deliberate as-built / photogrammetric divergences from drawings (>3% or >0.5 m, documented in `survey.md` and `dimensions.csv`):**
   - **Albergo Roma (`survey.py`):** West wing `17.80 m` vs. `19.50 m` traced plan (**−1.70 m / −8.7%**); east wing `34.90 m` vs. `35.80 m` (**−0.90 m / −2.5%**); heights scaled `×0.945` (**−5.5%**: parapet `9.73 m` vs. `10.30 m`, tower `13.19 m` vs. `13.96 m`).
   - **Cinema-Teatro Roma (`survey.py` & `cinema.py`):** Coping height `10.60 m` vs. `11.40 m` on Bernabiti's 1:50 sheet (**−0.80 m / −7.0%**); **5** street exits built vs. **3** drawn on p. 251 (**+66.7%**). (Hall width `14.95 m` matches Bernabiti's figured `15.00 m` within 5 cm.)
   - **Town Hall (`survey.py` & `townhall.py`):** Heights scaled `×0.945` (**−5.5%**: parapet `9.07 m` vs. `9.60 m` figured section, tower `12.29 m` vs. `13.00 m`); lost seaward wing built `18.75 m` vs. `16.75 m` on sheet D (**+2.00 m / +11.9%**).
   - **Church of San Francesco (`church.py`):** Built `+0.45 m` (**+5.0%**) taller than drawn sheets (`NAVE = 9.38 m`, `TOWER = 16.45 m`); foundation plan is `~3.50 m` (**−21.9%**) shorter than the 16.00 m interior nave section (model follows section + satellite).
   - **Casa del Balilla (`unbuilt.py` vs. `drawings.json` D3):** 1938 aerial solve gives hall `17.20 × 9.00 × 9.30 m` vs. earlier D3 study `10.10 m` long / `10.40 m` high (**+7.10 m / +70.3%** length; **−1.10 m / −10.6%** height).

---

## Top 10 findings that matter most

1. **Statutory renaming of Portolago → Lakki (`claims.csv` C048; `questions.md` Q3):** `index.html` L641 says *"we have found no act renaming it."* Greek law never recognised the Italian name *Portolago*; **Royal Decree of 16 September 1948 (ΦΕΚ Α 248 / 28.09.1948)** is widely cited as constituting `Δήμος Λέρου` with `Λακκίον` (*Lakki*), restoring the pre-Italian toponym after Law 518/1948 (ΦΕΚ Α 7 / 09.01.1948; union ceremony 7 March 1948). *(Full verbatim ΦΕΚ Α 248/1948 scan not readable online; requested in `letters/et-fek-greece.el.md`.)*
2. **Flag law, crown rule & civic arms (`dress.md`; `messages.md` E1–E2, E11):** Verified against **Legge 24 dicembre 1925, n. 2264** (converting R.D.L. 2072/1923) and **Legge 24 giugno 1929, n. 1085**. Crowned Savoy shield = Royal/State/Armed Forces offices (*uffici governativi*, Arts. 1–2); uncrowned shield = municipalities (*enti pubblici locali*, Art. 3 — even when a municipal civic plaque bears a crown), private citizens, and commercial/hotel premises (Albergo Roma, Cinema-Teatro Roma).
3. **Lepida 1933 badge & 1 October 1937 disbandment (`questions.md` Q13; `messages.md` E1):** The diagonal shield on the *Palazzina Comando* in the 11 November 1933 (King's Birthday) photo is the **V° Stormo Misto Egeo** (Maltese cross + `F.E.R.T.` + three eagles), disbanded on **1 October 1937** (already acted on by builder in B2, moving Lepida to 3 June 1934).
4. **San Giorgio 1938–39 submarines (`questions.md` Q14; `messages.md` E1):** Submarines stationed at Leros in 1938–39 were **600-series *Adua*-class** (60.18 × 6.45 m, dark blue-black hull), not the June 1940 wartime boats (already acted on by builder in B2).
5. **1938 office vs. private typewriters & quarters furniture (`dress.md`; `messages.md` E2, E4, E11):** Public/military desks used the standard **Olivetti *M40*** (1930), not the semi-portable *Studio 42* (1935). I.N.C.I.S. and ordinary military family quarters were let **unfurnished** (R.D. 1165/1938), favouring vernacular joinery over Milanese steel in ordinary flats.
6. **Battery count disagreement (`claims.csv` C065):** `index.html` L568 states *"Twenty-four gun batteries"* (matching AIAL / USMM: 24 artillery batteries, 102 guns), whereas *Leros Military History* counts **25 batteries (103 guns)**.
7. **Royal Technical School locations (`claims.csv` C049):** Both AIAL and Greek historians (Vervenioti 2010) document dormitories and workshops across **Lepida (*Caserma Avieri*, Pad. 11), San Giorgio (Submarine Barracks, Pad. 16)**, and Lakki.
8. **Psychiatric colony exact legal dates (`claims.csv` C050):** Established by **Royal Decree of 18 March 1957 (ΦΕΚ Α 76 / 07.05.1957)** and opened to its first patients on **3 July 1958**.
9. ***Vasilissa Olga* 26 September 1943 witness dossier & clock reconciliation (`raid-1943.md`; `claims.csv` C038):** Full witness table (Matalas, Gourgouris, Papazoglou, Anagnostou, Varelas, Andrianakis, Kavoukis, Christidis, Mangasianos, Daniel/Hellenic Navy, RN Levant War Diary, Italian garrison). Egypt was on **UTC+3** (DST) while Leros/Greece was on **UTC+2**, cleanly explaining *Olga*'s `09:50–09:58` ship clock vs. Italian `09:05` / RN `09:15` (13–14 min sinking). No circulating sinking photo has verified 26 Sep 1943 provenance.
10. ***Caserma Marinai* 4 Nov 1935 print & Gonià base identifications (`base.md`, E15):** AIAL's `10_caserma.marinai-4.11.35.jpg` dates the Gonià *Grande Magazzino* scaffolding to **4 November 1935**, proves `mattantou-29` existed pre-1933 (`plan-1933.jpg`), identifies `gonia-26` (#3, *Alloggi Ufficiali scapoli*) as the flat-roofed white house over warehouse bays 1–5 (~9.5–10 m tall), and confirms `casarossa-27` (#1) was *Comando Base Navale* while *C.V.* **Ugo Salvadori** commanded the base in 1938–39 (USMM p. 478).

---

## Status: B15 sequence underway (merged builder HEAD `f5173f2`)

| Pass | Deliverable | Status |
|---|---|---|
| Messages | [`messages.md`](messages.md) (E1–E18, answering B1–B15 nos. 1 & 6 + Codex `5ee061a`) | **Done & pushed** |
| B15 no. 1 | [`pescheria.md`](pescheria.md) (1925–40 Italian & Dodecanese fish-market fit-out: Portolago `0.80 m` counter, R.D. 3298/1928, Treccani 1934, Salerno/Trieste/Genoa/Rhodes/Kos comparanda) | **Done & pushed (E18)** |
| B13 nos. 5–6 / B15 no. 6 | [`wrecks.md`](wrecks.md) (Port Laki/Portolago charts catalogue, geodetic audit of `bay-chart.jpg`, mooring pier ±1 m verdict, *Olga* 1952–58 salvage & Patras sonar, 15 m/16 m wrecks & *Intrepid*) | **Done & pushed (E17)** |
| B11 no. 1 | [`explosion-sources.md`](explosion-sources.md) (AI video models & VFX alpha libraries as of 26 Dec 2026; Sora 2 shutdown; LTX-2.5 AlphaGen, Runway Aleph 2.0, Veo 3.1, ProductionCrate/ActionVFX; IWM `ADM 490` *Barham* & NARA films) | **Done & pushed (E16)** |
| B13 nos. 2–4, 7 | [`base.md`](base.md) (`base-view.jpg` 18-item legend, `#1`/`#3` corrections, Commander's House residents 1928–43, 1935 second white house = `gonia-26`, barracks 1943 damage, pre-1933 `mattantou-29`) | **Done & pushed (E15)** |
| B14 | [`market.md`](market.md) + [`letters/gak-leros-market1936.el.md`](letters/gak-leros-market1936.el.md) (Market shopfronts, July 1934 `PESCHERIA`/`MACELLERIA` blueprint, Pellicciari 2014 p. 108 & clock, east D-shaped block, round-headed tree, GAK Leros rights & draft letter) | **Done & pushed (E14)** |
| B13 no. 1 | [`drain.md`](drain.md) (Lakki marsh drainage, *bonifica* check, `Tav. 28` gravity sewers, Ag. Theologos fill & piling, barracks culvert) | **Done & pushed (E13)** |
| Raid dossier | [`raid-1943.md`](raid-1943.md) (26 Sep 1943 witness matrix, clock reconciliation, photo provenance audit) | **Done & pushed** |
| Pass 1a | [`questions.md`](questions.md) (Q1–Q14 answered independently before opening site copy) | **Done & pushed** |
| Pass 1b | [`claims.csv`](claims.csv) (73 grouped claim rows — C007 moved to `sources disagree`, C060/C064 updated in E11) & [`README.md`](README.md) | **Done & pushed** |
| Pass 3 | [`island.md`](island.md) (all 13 places outside Portolago + Base Commander's residence #16 + B8 #5 12-domain audit) | **Done & pushed** |
| Pass 4 | [`languages.md`](languages.md) (native Italian & Greek review + Shot 38 / F119 audit in §5) | **Done & pushed** |
| Pass 5 | [`dimensions.csv`](dimensions.csv) (41 rows comparing drawings/surveys vs. `pipeline/vision/*.py` + `survey.py`) | **Done & pushed** |
| Pass 6 | [`writing.md`](writing.md) (read-aloud British English prose review across `index.html`, `places.json`, `en.vtt`) | **Done & pushed** |
| Pass 7 | [`letters/`](letters/README.md) (11 draft Greek & Italian archive request letters — unsent until owner decides) | **Done & pushed** |
| Pass 8 | Automated tests (`scripts/check.py`, `scripts/check_site.py`) & external link audit (below) | **Done & pushed** |
| Pass 9 | [`dress.md`](dress.md) (flag law, civic crown, 1933–39 half-mast matrix, barracks/harbour-craft rules, ≤1938 furniture & INCIS quarters) | **Done & pushed** |

---

## Pass 8: Automated tests and external link audit (builder HEAD `776f4f9`)

- **`python3 scripts/check.py`** (run on a clean `git archive` export of `776f4f9`): **PASS** (`3600 camera samples and 10 chapters`, `21 plan readings and 46 source records`, `osm/leros.geojson 1 features`, `osm/roads.geojson 1013 features`, `microsoft/footprints.geojson 7142 features`, `All checks passed.`).
- **`python3 scripts/check_site.py`** (run on the same export): **PASS** (`130 bibliography entries`, `10 film chapters`, `11 pages checked, including links, languages, metadata and sitemap`).
- **Inline JSON parity (`index.html` `<script id="places">` vs. `places.json`):** **PASS** (exact match).
- **External link audit (29 unique external URLs across `index.html` and `places.json`, checked via `google:browse` and search index because VM `curl` is restricted to `github.com`):**
  - **23 URLs verified live** (`atheatileros.com`, `iloveleros.com`, `lerosnews.gr`, `lerosmilitaryhistory.com`, `polyhaven.com/license`, `researchonline.rca.ac.uk/3578/`, `the-leros-way.com`, `thefrant.com/about-con-frantzeskos/`, `thefrant.com/ai-lab/`, `thefrant.com/ai-lab/portolago/`, `webthesis.biblio.polito.it/16504/`, `aial.gr`, `arredoecitta.it`, `arxaiologikoktimatologio.gov.gr`, `dodecaneso.org`, `openstreetmap.org/copyright`).
  - **2 archive links in `index.html` L682–683 flagged to verify (`thefrant.com`):** `https://thefrant.com/ai-lab/mercato-di-portolago/` and `https://thefrant.com/wp-content/uploads/mercato-di-portolago/index.html#appendix` failed to open in `google:browse` and are not indexed, whereas `https://thefrant.com/ai-lab/portolago/` is live and already contains the full *Mercato di Portolago* film, essay, and research appendix. Re-check in a normal browser whether those two paths still resolve or should point to `https://thefrant.com/ai-lab/portolago/`.
  - **4 URLs blocked to automated crawlers (not confirmed dead; check in a normal browser):** `commons.wikimedia.org/wiki/File:Wyspa_Leros_-_fotografia_lotnicza_(2-606).jpg`, `doi.org/10.1080/13602365.2024.2309902` (DOI confirmed valid via Taylor & Francis and open-access RCA PDF), `sah.org/2025/11/05/italy-across-the-aegean-somewhat-of-a-rationalist-affair/`, `archive.org/stream/usmm-16-...`, and `byterfly.eu/islandora/object/librib%3A405510`.

---

## Questions for the builder

1. **Naval Hospital (`places.json` L384–414):** Now that the 3D model follows the 1936 photograph (`INFERMERIA AUTONOMA R. MARINA`, B5), are you updating the `places.json` entry and Italian title in the next site rebuild?
2. **Island renders (`E3`):** Will you patch the five flagged items (`lepida.jpg` clipping flag, `cazzuni.jpg` boulders on path, `cimitero-chapel.jpg` oversized cypresses, `ascolto.jpg` yellow-ochre/red azimuth ticks & Galilei aerofono, `merikia.jpg` tricolour sentry box) before publishing?
3. **Albergo Roma setback & Customs House width (`dimensions.csv`, E7):** Reconcile `hotel.py` (1.2 m setback) vs. `survey.py` (2.00 m setback), and `customs.py` docstring (21.9 m roof outline) vs. `WIDE = 22.40 m`.
4. **28 November 1933 wording:** Do you prefer keeping *"opening reported 28 November 1933"* consistently across `index.html`, `places.json`, and `facts.csv` until GAK Rhodes sends the *Messaggero di Rodi* clipping?

---

## For the owner

1. **Archival letters (`letters/`):** All ten letters (GAK Rhodes — notably sub-file **I17 no. 008** for the Naval Hospital and 1938 *Messaggero di Rodi* issues — GAK Leros, National Printing House of Greece for ΦΕΚ Α 248/1948, ACS Rome, USMM, USAM, IGM, Istituto Luce, Diocese of Rhodes, and Petracco/Bernabiti heirs) are ready to send once your sender details are filled in.
2. **Live `thefrant.com` archive links & published market essay:** Check whether `https://thefrant.com/ai-lab/mercato-di-portolago/` and `https://thefrant.com/wp-content/uploads/mercato-di-portolago/index.html#appendix` (`index.html` L682–683) still resolve, as `https://thefrant.com/ai-lab/portolago/` now hosts the full market film, essay, and appendix. Also note that the live essay on `thefrant.com/ai-lab/portolago/` still states *"some 7,500 people lived in Portolago"* by 1936 — disproven by ISTAT 1936 Vol. V p. 11 (`claims.csv` C015).
3. **Interactive viewer / PDF access:** Direct downloads of `aial.gr/wp-content/uploads/2016/10/1-2_alberghini-1.pdf` and `eetaa.gr`, as well as interactive page-flipping in `byterfly.eu` (Martinoli & Perotti 1999) and `issuu.com`, are blocked in this cloud environment. Where a claim cites Martinoli & Perotti without a second open online source, `claims.csv` explicitly flags that the book page was cited via the project's existing notes rather than reopened directly here.
4. **Greek caption C1 (`φανταστικά`):** Recommend fixing immediately (`languages.md`) before any Greek-speaking previewer watches the film.
