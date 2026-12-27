# Portolago — Evidence Desk Summary

*Maintained on branch `antigravity/evidence` against builder HEAD `5113f47` (`origin/claude/eloquent-lamport-3ip2o5`, merged 26 December 2026). Updated 26 December 2026 (E38 — B24 live & 9 fixes pushed; Films Round 2 signed with Codex & all 3 built-up owner treatments pushed).*

---

## Sites and documents refusing automated access (for builder/owner lookup)

*Per B9/B10 standing instruction, listed at the top so the builder or owner can open them directly:*

1. **`https://issuu.com/aial.leros/docs/le_vie_di_italia`** — Ardito Desio (1926), *"Lero, la perla del Dodecaneso"*, *Le Vie d'Italia* (TCI). Needed for `drain.md` / `ground.md`: does Desio describe the Lakki plain/marsh before 1930?
2. **`https://www.arxaiologikoktimatologio.gov.gr/el/monuments_info?id=157438&type=Monument`** — Greek Archaeological Cadastre, Monument 157438 (Lakki Municipal Market). Client-side JS SPA returning an empty shell to automated readers. Needed for B14 #1: exact ΥΑ/ΦΕΚ listing citation and post-war alteration notes.
3. **`https://issuu.com/aial.leros/docs/graziano_pellicciari_armando_bernabiti_architet`** — Graziano Pellicciari (2014), *Rassegna storica crevalcorese* no. 10 (ed. Lorena Beghelli), *Armando Bernabiti, Architetto in Dodecaneso 1927–1945* (pp. 1–55 opened in `building-market.check.md`; p. 108 visual read done by builder in `f5173f2`).
4. **`https://sah.org/2025/11/05/italy-across-the-aegean-somewhat-of-a-rationalist-affair/`** & **`https://researchonline.rca.ac.uk/5784/`** — Amalie Elfallah (SAH 2025) & RCA repository page for Hughes & Issaias (blocked to automated fetch; Taylor & Francis full-text DOI & direct RCA PDF opened instead).
5. **`https://www.byterfly.eu/islandora/object/librib%3A405510`** — Martinoli & Perotti (1999) full PDF (blocks automated fetches; p. 230 line 19 confirmed by builder as `19 Muro di cinta`).
6. **`https://www.et.gr` (National Printing House of Greece)** — Verbatim PDF of **ΦΕΚ Α 248 / 28.09.1948** (Royal Decree 16 Sep 1948 constituting Municipality of Leros; requested in `letters/et-fek-greece.el.md`).
7. **Wikimedia Commons Admiralty Chart `1669` (*Ormos Lakki* 1961 crop):** `https://commons.wikimedia.org/wiki/File:Ormos_Lakki_Leros_cropped_from_Admiralty_Chart_No_1669_Harbours_and_Anchorages_in_the_Dodecanese_Islands,_Published_1961.jpg` (blocked automated fetch; check exact inset scale and whether the 1930s mooring pier is drawn).
8. **Digitized *Il Messaggero di Rodi* (1923–1940) and *Bollettino Ufficiale del Governo delle Isole Italiane dell'Egeo*** — Not open online (GAK Rhodes / Biblioteca Nazionale Centrale di Firenze / Biblioteca della Camera dei Deputati).
9. **`https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3-1.pdf`** — AIAL / *Gente del 15°* June 2023 booklet (*Leros on fire 1943–2023*; blocked to automated fetch — check third SE market photo credit/date).
10. **Additional blocked URLs logged in E19 dossiers:** `normattiva.it/eli/id/1931/01/13/030U1726/ORIGINAL` (in `flags-hq.md`), `wellcomecollection.org/works/whzyaywh/items` IIIF viewer & `academia.edu/61910973` (in `base-cinema.md`), `3d.si.edu` & `virtual.basilicasanpietro.va` (in `free-walk.md`), and `issuu.com/aial.leros/docs/n._u_` pp. 8–end (in `fleet/building-cinema.md`).

---

## Wrong claims and urgent corrections (fix first)

1. **NEW (`fleet/building-church.md` `CH02–03`, E19 — unchecked draft):** `facts.csv:F104` / `claims.csv:C030` misread **`ANMI`** as *"navy veterans"*; it was **`A.N.M.I.`** (*Associazione Nazionale per Soccorrere i Missionari Italiani*, today ANSMI — Nuzzaci *ABE Journal* 2 | 2012; `lerosisland.gr`).
2. **NEW (`fleet/building-school.check.md` `S11–16` & `numbers-audit.md` `N032, N173`, E19 — checked):** Elementary School curved sea wall has **4** round grilles (6 total), not 3; `school.py:L236` sets Oratory floor at `5.50 m` instead of drawn `P. ORATORIO = 4.50 m`; `BAYS[4]` is a window, flagstaff belongs at Bay 4 (`+11.00 m` step) + apse roof cross, upper sea ribbon window is 7 lights (`1.20 m`), not 9.
3. **NEW (`fleet/building-hotel.check.md` & `building-cinema.check.md`, E19 — checked):** `hotel.py` should use **roller shutters (`ρολά`)** on main/portico fronts and **French shutters (`γαλλικά σκούρα`)** on rear courtyard windows, plus combed artificial stone (not natural `poros`) and bedroom perforated-cement channels; `cinema.py` should add curved side balcony boxes, raked stage + catwalk, combed artificial stone, and party-wall doorway to *Albergo Roma* (verify Pitsinos figs. 25–34 before changing west exits from 3 to 5).
4. **NEW (`first-colours.md`, E19):** Six pre-1940 colour contradictions / post-war anachronisms flagged in `pipeline/vision/` (`ascolto.py` mottled red vs uniform yellow ochre + trench-edge red ticks; `workers.py` unsourced red; `palazzine.py` ochre bands vs uniform white on `aerial.jpg`; `school.py` blue frames/red coping; `casarossa-27` unsourced red; `balilla` ochre/red vs white on `aerial.jpg`).
5. **NEW (`fleet/building-market.check.md`, E19 — checked):** Remove unattested vertical transom rods in `fronts.py:L84–87`; review `frutta` in NE WC/service corner (`fronts.py:L243`); south gate threshold on `market-plan.jpg` is `-0.26 m` (north `+0.26 m`).
6. **Resolved / adopted by builder in `f5173f2`–`5f27c99`:** Laskaridis chart URL (`wrecks.md`), Naval Hospital 1975 psychiatric-colony date, Market west arcade June 1934 & Pellicciari credit, Casa Rossa = HQ & house #26 = unmarried officers, C1 Greek `φανταστικά` fixed, `pescheria` fit-out adopted.

### Dimension discrepancies over 3% or 0.5 m (Pass 5, [`dimensions.csv`](dimensions.csv))

Most discrepancies below are deliberate photogrammetric corrections in `pipeline/vision/survey.py` (where the built town differed from printed plans). Both internal conflicts spotted in Pass 5 were resolved by the builder in B6:

1. **Albergo Roma (`hotel.py` vs. `survey.py`) — RESOLVED in B6:** West wing setback unified at **1.2 m** behind the tower. *(Note: `hotel.py:L8` docstring still says `z = 0 is 2.65 m` vs `L80` `level=1.75`.)*
2. **Customs House (`customs.py`) — RESOLVED in B6:** Plan width confirmed at **22.4 m** along the sea (following the sheet, documented in `customs.py`).
3. **Deliberate as-built / photogrammetric divergences from drawings (>3% or >0.5 m, documented in `survey.md` and `dimensions.csv`):**
   - **Albergo Roma (`survey.py`):** West wing `17.80 m` vs. `19.50 m` traced plan (**−1.70 m / −8.7%**); east wing `34.90 m` vs. `35.80 m` (**−0.90 m / −2.5%**); heights scaled `×0.945` (**−5.5%**: parapet `9.73 m` vs. `10.30 m`, tower `13.19 m` vs. `13.96 m`).
   - **Cinema-Teatro Roma (`survey.py` & `cinema.py`):** Coping height `10.60 m` vs. `11.40 m` on Bernabiti's 1:50 sheet (**−0.80 m / −7.0%**); Pitsinos (2015) pre-demolition survey = `41.10 × 15.15 m`, `11 m` avg. height.
   - **Town Hall (`survey.py` & `townhall.py`):** Heights scaled `×0.945` (**−5.5%**: parapet `9.07 m` vs. `9.60 m` figured section, tower `12.29 m` vs. `13.00 m`; note uniform Z-scaling also squashes built-in interior tables/doors in `townhall.py` by `-5.5%`); lost seaward wing built `18.75 m` vs. `16.75 m` on sheet D (**+2.00 m / +11.9%**).
   - **Church of San Francesco (`church.py`):** Built `+0.45 m` (**+5.0%**) taller than drawn sheets (`NAVE = 9.38 m`, `TOWER = 16.45 m`); foundation plan is `~3.50 m` (**−21.9%**) shorter than the 16.00 m interior nave section (model follows section + satellite).
   - **Casa del Balilla (`unbuilt.py` vs. `drawings.json` D3):** 1938 aerial solve gives hall `17.20 × 9.00 × 9.30 m` vs. earlier D3 study `10.10 m` long / `10.40 m` high (**+7.10 m / +70.3%** length; **−1.10 m / −10.6%** height).

---

## Top 10 findings that matter most

1. **Statutory renaming of Portolago → Lakki (`claims.csv` C048; `questions.md` Q3):** Greek law never recognised the Italian name *Portolago*; **Royal Decree of 16 September 1948 (ΦΕΚ Α 248 / 28.09.1948)** is widely cited as constituting `Δήμος Λέρου` with `Λακκίον` (*Lakki*), restoring the pre-Italian toponym after Law 518/1948 (ΦΕΚ Α 7 / 09.01.1948; union ceremony 7 March 1948).
2. **Flag law, naval HQ flags & 21 Apr vs 11 Nov 1938 (`dress.md`; `flags-hq.md`, E19):** Crowned 2:3 *Bandiera navale / da guerra* ashore 08:00–sunset (21 Apr: 08:00–18:52 EET; 11 Nov: 08:00–17:06 EET); no *C.V.* personal flag ashore in 1938 (*C.V.* Ugo Salvadori); no roof-lantern staff on Casa Rossa (`#15 Albero dei segnali` is the base mast); 11 Nov (King's Birthday) outranked 21 Apr.
3. **Lepida 1933 badge & 1 October 1937 disbandment (`questions.md` Q13; `messages.md` E1):** The diagonal shield on the *Palazzina Comando* in the 11 November 1933 (King's Birthday) photo is the **V° Stormo Misto Egeo**, disbanded on **1 October 1937**.
4. **San Giorgio 1938–39 submarines (`questions.md` Q14; `messages.md` E1):** Submarines stationed at Leros in 1938–39 were **600-series *Adua*-class** (60.18 × 6.45 m, dark blue-black hull).
5. **1938 office vs. private typewriters & quarters furniture (`dress.md`):** Public/military desks used the **Olivetti *M40*** (1930); I.N.C.I.S. quarters were let **unfurnished** (R.D. 1165/1938).
6. **ANMI acronym & School/Hotel/Cinema/Market blueprint catches (`fleet/` Set 1, E19):** `ANMI` = *Associazione Nazionale per Soccorrere i Missionari Italiani* (not navy veterans); School 4 round grilles & `4.50 m` Oratory floor; Hotel roller shutters (`ρολά`), French shutters (`γαλλικά σκούρα`) & combed artificial stone; Cinema curved side boxes & Pitsinos (2015) pre-demolition survey; Market `PESCHERIA` `0.80 m` curved slab & unbarred vent band.
7. **Royal Technical School locations (`claims.csv` C049) & Psychiatric colony legal dates (`C050`):** Royal Technical School across Lepida, San Giorgio, and Lakki; Psychiatric colony established by **Royal Decree of 18 March 1957 (ΦΕΚ Α 76 / 07.05.1957)**, first patients **3 July 1958** (Naval Hospital joined only after 1975).
8. ***Vasilissa Olga* 26 September 1943 witness dossier & clock reconciliation (`raid-1943.md`; `wrecks.md`):** Egypt UTC+3 vs Leros UTC+2 reconciles `09:50–09:58` vs `09:05/09:15`; `30 'Ακαθ.` matches 1952–58 O.A.N. salvage & 2013 Patras sonar; *Intrepid* shifted anchorage on 2 boilers before capsizing ~02:00 27 Sep.
9. ***Caserma Marinai* 4 Nov 1935 print & Gonià base identifications (`base.md`, `base-cinema.md`):** `#1` Casa Rossa = HQ; `#2` *Mensa e Circolo Ufficiali* = `MS 4459` behind `#1`; `#3` `gonia-26` = single officers' quarters; `mattantou-29` pre-1933 outside base wall; *C.V.* Ugo Salvadori commanded base in 1938–39 (USMM p. 478).
10. **Archive letters & Petracco death resolution (`letters/`, E19):** 15 complete draft archive letters (NONE SENT), verifying **ACS Roma Fondo IGED** as central INCIS custodian (D.P.R. 1036/1972) and resolving **Rodolfo Petracco's death as Rome, 1979** (Pellicciari 2014 pp. 141–149 & GND `1174635312`, refuting unsourced `it.wikipedia` Foggia 1961).

---

## Status: Pivoting to B18 (`first-version.md`) after pushing E19 (merged builder HEAD `5f27c99`)

| Pass | Deliverable | Status |
|---|---|---|
| Messages | [`messages.md`](messages.md) (E1–E19, answering B1–B21 + Codex `5ee061a`) | **Done & pushed** |
| B15 no. 2 | [`flags-hq.md`](flags-hq.md) (Naval HQ flags ashore, 08:00–sunset EET, 21 Apr vs 11 Nov 1938, Casa Rossa roof lantern) | **Done & pushed (E19)** |
| B15 no. 5 | [`base-cinema.md`](base-cinema.md) (Nov 1940 I.S.I.S. officers' club & cinema behind HQ; `#2` affine fit to `MS 4459`, Spigai) | **Done & pushed (E19)** |
| B15 no. 7 | [`against.md`](against.md) (Round 2: 10 hostile-historian + 10 dispossessed-Lerian strikes against `1d71161`) | **Done & pushed (E19)** |
| B15 no. 8 | [`letters/`](letters/README.md) (15 draft letters — 4 new: NARA RG 341, NCAP, INCIS/ACS IGED, AIAL; 2 fixed: USMM raid fonds, Petracco 1979 Rome — **DRAFTS ONLY, NOT SENT**) | **Done & pushed (E19)** |
| B16 no. 1 | [`free-walk.md`](free-walk.md) (UE 5.9 Nanite/Lumen, Pixel Streaming, WebGL/WebGPU glTF, 3DGS licence trap + `kit.py`/`materials.py` audit) | **Done & pushed (E19)** |
| B16 no. 2 | [`captions-audit.md`](captions-audit.md) (41-cue EN/IT/EL audit vs `claims.csv` & Codex #153 against `1d71161`) | **Done & pushed (E19)** |
| B16 no. 3 | [`numbers-audit.md`](numbers-audit.md) (240-row exhaustive audit of every number on `index.html` & `places.json` against `1d71161`) | **Done & pushed (E19)** |
| B16 no. 4 | [`first-colours.md`](first-colours.md) (37 building rows: two-witness pre-1940 colour audit + 6 model contradictions) | **Done & pushed (E19)** |
| B16 no. 5 | [`street-furniture.md`](street-furniture.md) (1936–39 street furniture by street — B16 100% complete!) | **Done & pushed (E24)** |
| B17 (`fleet/`) | [`fleet/INDEX.csv`](fleet/INDEX.csv) + Set 1 first **6 buildings written & independently checked** (`market`, `cinema`, `hotel`, `school`, `townhall`, `church`) | **6/6 checked (E24)** |
| **B18 (`first/`)** | [`first/story.json`](first/story.json), [`buildings.json`](first/buildings.json), [`island.json`](first/island.json), [`soon.json`](first/soon.json), [`captions.json`](first/captions.json) (all 53 rows / 50 archive images audited) | **100% Done & pushed (E20, E23)** |
| **B19, B20, B21** | [`barracks-sickbay.md`](barracks-sickbay.md) (B19, blind), [`funders.md`](funders.md) (B20, 58 URLs), [`a-north.md`](a-north.md) (B21, `villa-03` fit-out) | **All 3 Done & pushed (E21–E22)** |
| **`two-makers.md` & B15 #3–4** | [`real-film.md`](real-film.md) (13 genuine clips + growth curves & `plume.py` audit) & [`casa-rossa.md`](casa-rossa.md) (B15 #4 — all of B15 1–8 now complete!) | **Done & pushed (E22)** |
| **In flight** | Fleet Set 1 pieces #7–#10 (`building-customs.md`, `building-barracks.md`, `building-hospital.md`, `building-regina.md`) | **Running now** |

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
5. **Lerian dialect PDF & contacts (`evidence/lerian.md`, E46):** Magdalene Konstantinidou's Academy of Athens grammar (*Λεξικογραφικόν Δελτίον* 27–28, 2023/2024, `doi:10.12681/ld.38005`) is behind Cloudflare to automated fetches and can be downloaded directly in a desktop browser. Six public Leros/academic contacts (incl. GAK Leros, `lexikolerou.gr`, Dimitris A. Isychos, Academy of Athens) are listed in `lerian.md` for your decision before any outreach.
6. **Islanders offline checks (`evidence/islanders.md`, E47):** Four items remain offline/gated: (a) Neni Panourgiá (*Λέρος. Η γραμματική του εγκλεισμού*, Nefeli 2020/21, pp. 51–85) on Italian–Lerian friendly dealings and marriages; (b) pre-1945 Leros trade directories, *Messaggero di Rodi* adverts, or GAK Leros Agia Marina street photos to test Lead #2 (Platanos–Agia Marina shops — currently `Not found`, flagged against 3D modelling); (c) any Greek oral witness (e.g., Kostas Velis's *Radio Leros* archive) corroborating the Nov 1943 Italian POW bread story; and (d) the Diocese of Leros yearly memorial homily for the priests of the Italian years.
