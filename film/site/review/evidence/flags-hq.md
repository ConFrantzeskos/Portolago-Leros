# Flags Over the Naval Headquarters Ashore (*Comando Base Navale*, Casa Rossa — 1938)

**Evidence Desk Dossier — B15 no. 2** (`film/site/review/answers.md`, line 66)  
**Target question:** *"What flew over a naval headquarters ashore. The ensign, the commander's own flag, which staff, which hours, and what was added on 21 April and 11 November 1938. The Casa Rossa has a square lantern on its roof. Did it carry a staff?"*  
**Builds on:** `film/site/review/evidence/dress.md` (flag statutes and civic dressing) and `film/site/review/evidence/base.md` (Gonià Naval Base buildings and 1938 command roster).  
**Evidentiary tags used throughout:** `seen` (direct visual inspection of archival photograph/drawing/code), `read` (direct reading of primary statute, regulation, or official historical publication), `second hand` (reliable secondary synthesis or vexillological reference), `inferred` (reasoned deduction from primary rules/visuals), `no source found` (primary proof absent after search).

---

## Executive Summary & Actionable Guidance for the Model (`gonia.py` / `dress.py`)

| Element | Verified 1938 Finding for *Comando Base Navale* (Gonià / Casa Rossa) | Certainty |
|---|---|---|
| **National ensign ashore** | **2:3 vertical green–white–red *Bandiera navale / da guerra*** (green at hoist), bearing the Savoy shield bordered in azure and surmounted by the Royal Crown with red velvet lining (*tocco rosso*). **No** four-maritime-republics emblem (adopted 1947). **No** *Bandiera di combattimento* (warships afloat only). | `read` |
| **Commander's own flag in 1938** | **None.** The verified 1938–39 Base Commander was ***Capitano di Vascello* Ugo Salvadori** (`base.md`), **not** a Flag Officer (Admiral). A *Capitano di Vascello* had no personal rank flag; the blue swallow-tail (*gagliardetto*) belonged only to a *C.V. comandante di divisione* afloat, and the blue triangular *guidone* only to a *Comandante Superiore* afloat among warships. No primary source attests a *C.V.* command pennant ashore over a *Comando Base Navale*. | `read` / `no source found` |
| **Which staff** | The Gonià base's primary tall naval mast was **`#15 Albero dei segnali`** on the rocky promontory beside `#16 Alloggio Comandante`, rigged with yardarm/gaff and flying the only flag drawn anywhere in `base-view.jpg`. Shore naval commands elsewhere also used a free-standing ground *pennone* in front of the HQ entrance (as at San Giorgio, `sub-base.jpg`) or a central gable/roof staff (as on `#5 Caserma Marinai`, `barracks-1929.jpg` & `parade-1935.jpg`). | `seen` / `read` |
| **Casa Rossa square roof lantern** | **No staff proven — keep the roof lantern bare.** `base-view.jpg` shows `#1 Comando Base Navale` with its square arched lantern and **no flag flying** (only an ambiguous 1–2 px dark stroke merging into the tennis-court fence/foliage directly behind it, with no flag or rigging). In `work/parade-1935.jpg` a date palm obscures the lantern axis. **No dated 1925–1943 photograph or drawing has been found** showing a flagstaff mounted on Casa Rossa's square roof lantern. | `seen` / `no source found` |
| **Hours of display** | **08:00 to sunset (*tramonto*)** daily year-round (5-minute *preparatorio* at 07:55), lowered slowly at sunset and stowed overnight. **No primary source found** for a 09:00 winter hoist in the 1930s *Regia Marina*. For Leros (`37.131°N, 26.853°E`, UTC+2 EET, no Italian DST in 1938): **21 April 1938** = **08:00–18:52**; **11 November 1938** = **08:00–17:06**. | `read` / `inferred` (astronomical sunset) |
| **21 April 1938 (*Natale di Roma / Festa del Lavoro*)** | Statutory ***solennità civile*** and *giorno festivo* (`L. 1726/1930`). Ashore: festive/clean largest 2:3 crowned naval ensign hoisted 08:00–18:52; optional balcony/facade tricolour hangings on military/public fronts. **No** *Gran Pavese* on Casa Rossa, **no** Royal Standard, **no** PNF black flag on the naval mast. Warships in harbour dressed (*Piccola* or *Gran Gala* per ministerial order), but 21 April was **not** a *Bandiera di combattimento* day under `R.D. 583/1904` Art. 4. | `read` / `inferred` |
| **11 November 1938 (*Genetliaco di S.M. il Re Imperatore*)** | Statutory ***solennità civile*** (`L. 1726/1930`) **and** royal ***grande solennità***. Ashore: festive/largest 2:3 crowned naval ensign 08:00–17:06; generous crowned State/naval tricolour facade draping attested on Leros on 11 November 1933 (`lepida-command.jpg`); full **Garrison Military Review (*Rivista Militare*)** including detachments from warships in port (`Norme per il servizio di presidio`, 1936, n. 133–134); 21-gun salute from saluting warships/fortress batteries where appointed. Warships in Portolago Bay hoisted ***Gran Gala di Bandiere* (*Gran Pavese*)** **and** their silk/finest ***Bandiera di combattimento*** (`R.D. 583/1904` Art. 4). Still **no** *Gran Pavese* on Casa Rossa, **no** Royal Standard (King absent), **no** PNF flag on the naval mast. | `read` / `seen` / `inferred` |

**Current model audit (`seen`):**
- `pipeline/vision/gonia.py` (L347–463) builds `casarossa-27` (`#1 Comando Base Navale`) with its hipped roofs (`T = 7.25 m`) and central square roof lantern (`4.7 m × 4.0 m`, wall top `10.35 m`, hipped cap) and **no roof-lantern flagstaff**. `pipeline/vision/dress.py` places **no flag** on `casarossa-27`.
- **Recommendation for the builder:** Leave Casa Rossa's square roof lantern **without a flagstaff**. Fly the primary **2:3 crowned naval ensign** on **`#15 Albero dei segnali`** (rigged with yardarm/gaff per `base-view.jpg`) from 08:00 to sunset. If a ceremonial flag is desired directly at `#1 Comando Base Navale` on 21 April or 11 November 1938, place either a free-standing ground *pennone* in front of Casa Rossa's seafront forecourt or draped crowned tricolours on its first-floor front loggia balcony (following the 11 November 1933 Leros precedent in `lepida-command.jpg`), and reserve *Gran Pavese* strictly for warships anchored in Portolago Bay.

---

## 1. Statutory & Regulatory Framework (1923–1938)

Five overlapping legal and military instruments governed flags over a *Regia Marina* shore headquarters in 1938:

1. **Royal Patent / Decree of 11 April 1848 (Carlo Alberto) & Royal Decree of 25 March 1860** (`read` via USMM *Bollettino d'Archivio*, Apr–Jun 2020, pp. 10–11): Established the Italian tricolour with the Savoy shield surmounted by the Royal Crown as the ensign of the *Marina da guerra*, and fixed the **red cloth lining (*tocco rosso*)** inside the crown as the prerogative of the *Regia Marina* and State Government (distinguishing them from the *Regio Esercito*'s crowned flag without *tocco rosso* and the uncrowned civil/merchant flag).
2. **`R.D.L. 24 settembre 1923, n. 2072`, converted with amendments into `Legge 24 dicembre 1925, n. 2264`** (*G.U.* 29 dicembre 1925, n. 301; `read` via `edizionieuropee.it` and `dress.md`):
   - **Art. 1:** Fixes the rectangular proportion at **2:3** (*"alto due terzi della sua lunghezza"*), three equal vertical stripes (green at hoist, white, red), Savoy shield bordered in azure, and Royal Crown above the shield for the State flag.
   - **Art. 2:** Explicitly carves out military and naval regulations: *"Per le bandiere nazionali usate dal regio esercito, dalla regia marina, dalla regia aeronautica... nulla è innovato alle prescrizioni ora vigenti."*
   - **Art. 5–6:** Mandates half-mast (*mezz'asta*) for fixed building flags in mourning, and states that in public ceremonies the national/State flag takes precedence over all civil emblems.
3. **`Ministero della Marina (Gabinetto), Regolamento su le bandiere, le insegne, gli onori e le visite`, Roma, Istituto Poligrafico dello Stato – Libreria, 1938-XVI** (148 pp., signed by Undersecretary/Chief of Naval Staff Adm. Domenico Cavagnari; `read` bibliographic record & Table of Contents via `libreriadelmare.it`, and quoted in `marina.difesa.it` *Notiziario* 6 Apr 2021): The exact governing *Regia Marina* flag and ceremonial manual entering force in 1938, superseding the flag/ceremonial sections of *Regolamento di disciplina per i Corpi militari della R. Marina* (1924 ed.) and *Regolamento per il servizio a bordo delle Regie navi* (1927 ed.) cited in the 1931 *Enciclopedia Italiana* (`treccani.it`). *(Note: the complete 1938 printed volume is a rare copyrighted/out-of-print ministry edition not digitized in full online; where specific 1938 article numbers or shore appendices could not be inspected directly, this report explicitly flags the gap.)*
4. **`Ministero della Guerra, Norme per il servizio di presidio`, Edizione 1936** (`read` via `regioesercito.it`): Inter-service garrison rules whose opening *Avvertenza* defines *"forze armate"* as encompassing *"R. Esercito, R. Marina, R. Aeronautica, R. Guardia di Finanza, M.V.S.N."* Governs garrison flag honours (*Bandiera di presidio*), half-mast mourning, anthem pairings, and fixed annual *Riviste Militari*.
5. **`Legge 27 dicembre 1930, n. 1726`** (reorganising civil holidays, supplemented by **`Legge 28 marzo 1938, n. 276`** adding 25 April for Marconi; `read` via *Enciclopedia Italiana – I Appendice*, 1938, voce `Calendario`, `treccani.it`, and `dress.md`) and **`R.D. 7 ottobre 1904, n. 583`** (amended by `R.D. 15 dicembre 1912, n. 1344`; `read` verbatim via `marina.difesa.it`), which remained in force throughout 1938 (abrogated only on 24 May 1939 by `R.D. 12 maggio 1939, n. 708`).

---

## 2. The National Naval Ensign Ashore (*Bandiera Navale / Bandiera da Guerra*)

### 2.1 Classification: *Bandiera Navale* & *Bandiera di Presidio* (not *Bandiera di Combattimento*)

Italian military law divides armed-forces national flags (*Bandiere militari*) into four distinct legal categories (`read`, Reggiani, Rizza & Sciarretta, USMM *Bollettino d'Archivio*, Apr–Jun 2020, p. 14; `marina.difesa.it/cosa-facciamo/per-la-cultura/tradizioni/Pagine/bandiere_militari.aspx`; and *Norme per il servizio di presidio*, 1936, Capo I, n. 1):

1. ***Bandiere di guerra*** — sacred consecrated colours of fighting units. In the 1938 *Regia Marina*, these consisted solely of:
   - the ***Bandiera d'Arma*** (granted to the Fleet / *Corpo delle Forze da Sbarco* by `R.D. 26 novembre 1911`, kept with the Commander-in-Chief of Naval Forces; extended to the *Regia Accademia Navale* and *Battaglione San Marco* only by `R.D. 12 maggio 1939, n. 708`, effective 24 May 1939); and
   - the shipboard ***Bandiera di combattimento*** (`R.D. 7 ottobre 1904, n. 583` & `R.D. 15 dicembre 1912, n. 1344`), issued exclusively to commissioned warships afloat (extended to MAS squadrons only in May 1939), kept in a wooden casket in the captain's quarters, and hoisted **only afloat** in action, on royal visits, or on *grandi solennità*.
2. ***Bandiere degli istituti militari*** — military academies/schools.
3. ***Bandiere di presidio*** — issued to the Ministry and garrison military headquarters/barracks ashore (*Norme 1936*, Capo I, n. 1: 1st, 2nd, and 3rd categories).
4. ***Bandiere navali*** — *"assegnate a comandi, enti, unità navali e imbarcazioni della Marina"* (`read`, USMM *Bollettino d'Archivio* 2020, p. 14; `marina.difesa.it`).

**Consequence for Leros (`read`):** A shore naval headquarters such as `#1 Comando Base Navale` (*Marina Lero*) flew the regulation ***Bandiera navale*** (serving as its *Bandiera di presidio*), **not** a *Bandiera di combattimento* and **not** a regimental *Bandiera di guerra*.

### 2.2 Exact Visual Design in 1938

- **Field and proportion (`read`):** Vertical tricolour of **green** (at the hoist), **white**, and **red** in three equal pales, overall proportion **2:3** (height = 2/3 of fly, per `L. 2264/1925`, Art. 1).
- **Central device (`read`):** In the centre of the white pale, the **Savoy shield** (red shield with white cross) bordered in **Savoy azure**, surmounted by the **Royal Crown** with its **red cloth inner cap (*tocco rosso*)** — the historic *Regia Marina* and State Government specification (`R.D. 11 aprile 1848`; `R.D. 25 marzo 1860`; USMM *Bollettino d'Archivio* 2020, pp. 10–11).
- **Explicit anachronism warning (`read`):** The **four Maritime Republics coat of arms** (Venice, Genoa, Pisa, Amalfi under a rostral mural crown) **did NOT appear on any Italian flag in 1938**. Adm. Cavagnari first petitioned the *Consulta Araldica* for a naval coat of arms (intended for ship prows) only in late 1939; it was granted by `R.D. 28 aprile 1941, n. 3107` (unused during WWII) and placed on the naval ensign only by `D.L.C.P.S. 9 novembre 1947, n. 1305` (in force 30 November 1947; USMM *Bollettino d'Archivio* 2020, pp. 11–13).

### 2.3 Regulation Sizes (*Grandezze*) Ashore

While the exact 1938 *Regolamento* numerical dimension table for shore bases was not directly accessible online (`no source found` for the 1938 table itself), the 1936 *Norme per il servizio di presidio* (Capo I, n. 1, `read`) specify three *Bandiera di presidio* categories (`1ª, 2ª, 3ª categoria`), and the post-war inter-service codification descending from it (`Direttiva SMD-G-106`, May 1973, Allegato 14, `second hand` via `bandieredelmondo.it`) preserves strict **2:3** military sizes:
- **1ª grandezza:** `5.50 × 8.25 m` (Ministry of Defence / ~20 m mast)
- **2ª grandezza:** `4.00 × 6.00 m` (Headquarters/barracks commanded by General/Admiral or **Colonel / *Capitano di Vascello***, on a 10–12 m mast)
- **3ª grandezza:** `2.50 × 3.75 m` (Commands headed by officers below Colonel/Captain, or ~8 m mast)
- **4ª grandezza:** `1.50 × 2.25 m` (smaller detachments / ~4 m staff)
- **5ª grandezza:** `1.00 × 1.50 m` (bad-weather / gale-wind replacement flag — *bandiera di cattivo tempo*)

**For Leros in 1938 (`inferred`):** Under a *Capitano di Vascello* (equivalent to Colonel), the base's main ensign on `#15 Albero dei segnali` (or a primary shore *pennone*) would correspond to **2ª or 3ª grandezza** (`4.00 × 6.00 m` or `2.50 × 3.75 m`, strict 2:3 ratio), substituting a smaller storm ensign in Meltemi/Libeccio gales and hoisting a fresh full-size *"festiva"* ensign on national/royal holidays.

---

## 3. The Commander's Own Flag (*Insegna di Comando* / *Guidone*)

### 3.1 Who Commanded the Base in 1938?

As established in `film/site/review/evidence/base.md` from USMM's *Uomini della Marina 1861–1946* (Alberini & Prosperini, p. 478, `read`):
- In **1938–39**, the Commander of the Naval Base and Naval Garrison at Leros (*"comandante di Marina e della base"*) was ***Capitano di Vascello* Ugo Salvadori** (equivalent to Navy Captain / Army Colonel).
- His Chief of Staff in 1937–38 was ***Capitano di Fregata* Arturo Solari** (USMM, p. 497).
- **Leros was NOT commanded by an Admiral in 1938.** (Rear Admiral / *Contrammiraglio* Luigi Mascherpa assumed command only in April 1942 during WWII, after wartime elevation of the Aegean naval commands.)

### 3.2 Complete Typology of 1938 *Regia Marina* Command Flags

Under the 1930–1939 *Regia Marina* ceremonial system (`read` / `second hand`: Almagià 1931 *Cerimoniale marittimo*, `treccani.it`; Galuppini & Gay 1992 *Rivista Marittima* & 1939 *Flaggenbuch* via `crwflags.com`; `Template:Bandiere della Regia Marina`; Adm. Mucedola, `ocean4future.org`):

| Rank / Appointment | Flag / Pennant Form (1938) | Entitled Gun Salute (Almagià 1931) | Applicable to *C.V.* Salvadori at Casa Rossa in 1938? |
|---|---|---|---|
| **Grande Ammiraglio** | Blue rectangle, 4 gold 5-pointed stars | 19 guns | **No** |
| **Ammiraglio d'Armata** | Blue rectangle, 3 gold stars (horizontal) | 17 guns | **No** |
| **Ammiraglio di Squadra** | Blue rectangle, 3 gold stars (changed to 2 stars + crown in Apr 1939) | 15 guns | **No** |
| **Ammiraglio di Divisione** | Blue rectangle, 2 gold stars | 15 guns | **No** |
| **Contrammiraglio** | Blue rectangle, 1 gold star | 13 guns | **No** *(would apply only to Mascherpa 1942–43)* |
| ***Capitano di Vascello* comandante di divisione** | **Blue swallow-tailed broad pennant** (*gagliardetto azzurro a coda di rondine*, R.D. 20 Sept 1882), hoisted at mainmast | 11 guns | **No** — strictly for a *C.V.* formally commanding a **Naval Division afloat** |
| ***Comandante Superiore* (afloat, non-flag officer)** | **Plain blue triangular pennant** (*guidone azzurro*, *Foglio d'Ordini* 11 Sept 1913), hoisted at foremast (*trinchetto*) | None (*"A nessun altro ufficiale in comando è dovuto saluto di artiglierie"*) | **No** — designated the senior officer's **warship** when multiple squadrons/ships assembled without an Admiral |
| **Flotilla / Squadron commanders (afloat)** | Diagonal/parti-coloured triangular *guidoni* (blue/red, white/red, white/blue, plain red, etc.) | None | **No** — afloat formations (destroyers, torpedo boats, submarines, MAS) only |
| **Warship commanding officer (up to *C.V.*)** | ***Fiamma*** (long narrow tricolour commissioning pennant with Savoy shield, flown 24h at mainmast) | None | **No** — shipboard only, symbolising a warship in active commission (`betasom.it`, `ocean4future.org`) |

### 3.3 Did Any Commander's Flag Fly Ashore at *Comando Base Navale* in 1938?

- **Flag Officers ashore (`read`):** At metropolitan *Comandi in Capo di Dipartimento*, *Comandi Militari Marittimi*, and *Palazzo Marina* (Chief of Naval Staff), a Flag Officer's personal blue star *insegna di comando* was — and still is — hoisted ashore on the headquarters mast (*pennone*) during his tenure (`marina.difesa.it`, 22 June 2016 *Palazzo Marina* handover; `crwflags.com`).
- ***Capitano di Vascello* commanding a shore Naval Base (`read` / `inferred` / `no source found`):**
  - A *Capitano di Vascello* possessed **no personal rank flag** in the *Regia Marina*.
  - Both *C.V.* insignia in the 1938 regulations (the blue swallow-tail of a *C.V. comandante di divisione* and the blue triangular *guidone* of a *Comandante Superiore*) were defined by mast position (*albero di maestra* / *albero di trinchetto*) for **command afloat**.
  - **No primary source has been found** authorizing a *Capitano di Vascello* commanding a shore *Comando Base Navale* (*Marina Lero*) to fly any personal command flag or *guidone* ashore alongside or below the national ensign.
  - **Conclusion (`inferred` from primary rank-flag rules; `no source found` to the contrary):** On ordinary days and holidays alike in **1938**, **no commander's personal flag flew over Casa Rossa**. Only the national naval ensign flew for the base. *(Note: contemporary practice at La Maddalena's historic Ammiragliato under a Capitano di Vascello — `liberissimo.net` — likewise hoists only the `Bandiera di presidio` and Naval Jack, with no C.V. personal rank flag; and in 1938 the Royal Navy-style square Savoy-cross Jack / `bandiera di bompresso` was a shipboard bow flag in port, `paterazzonews.com`, with no 1938 primary source attesting its use ashore at a naval base.)*

---

## 4. Which Staff — And Did Casa Rossa's Square Roof Lantern Carry a Staff?

### 4.1 Direct Optical Examination of Local Archival Evidence (`seen`)

Four dated local images in the repository provide direct visual evidence for flagstaff placement across the Gonià Naval Base and Leros:

1. **`film/site/archive/base-view.jpg`** (1925–30s bird's-eye perspective of the Gonià Naval Base, published in Martinoli & Perotti 1999, p. 230; `2040 × 1058 px`, inspected at 1×, 3× with pixel grid, and 6× crop):
   - **`#1 Comando Base Navale` (Casa Rossa):** Drawn with full architectural detail — four-arch ground-floor loggia with balcony above, paired arched windows on both end bays, low parapet cornice, and the **square central roof lantern (*torretta / lucernario*)** showing three arched openings on its front elevation and a flat/low-pitched cap.
   - **Flag & flagstaff check on Casa Rossa:** **No flag is flying anywhere on Casa Rossa** — neither on the square roof lantern nor in its seafront forecourt. On the left wing roof stands the printed key numeral `1` (`x ≈ 750` in the 3× crop). Directly behind Casa Rossa sits a fenced rectangular tennis court whose front fence posts repeat at regular ~63–67 px intervals (`x = 483, 550, 612, 678, 740, 805, 868, 935`). Directly over the centre of the roof lantern (`x ≈ 880`), a faint 1–2 px dark vertical stroke rises from the lantern roof plane into the dark hatched shrub/fence mass immediately behind it. Although slightly off-grid relative to the `x = 868` fence post, it carries **no flag, no cross-tree, no gaff, and no halyard**, and merges directly into background pen hatching. It **cannot** be read as a confirmed flagstaff (it may be background hatching, a lightning rod, or a roof finial).
   - **`#15 Albero dei segnali`:** Immediately south-west of `#1` on the rocky headland beside `#16 Alloggio Comandante la Base Navale`, the drawing depicts **the ONLY flag flying anywhere in the entire Naval Base** — a tall naval signal mast rigged with a yardarm/gaff flying a large national tricolour (plus a small dark pennant/signal near the truck). The same mast is explicitly plotted on **`film/site/archive/base-plan.jpg`** (Martinoli & Perotti 1999, p. 231) as **`15. Albero dei segnali`**.
   - **Important caveat on artist omissions:** `base-view.jpg` **also omits** the three roof flagstaffs designed and built on `#5 Caserma Marinai` (see below). Thus `base-view.jpg` proves that `#15` was the base's prominent naval mast and shows no flag flying on Casa Rossa, but by itself cannot prove negatively that no secondary pole ever existed elsewhere.

2. **`film/site/archive/barracks-1929.jpg`** (Rodolfo Petracco's front elevation of *Caserma Marinai*, signed `RODI - III - 1929 - VII`) and **`work/parade-1935.jpg`** (AIAL `10_caserma.marinai-4.11.35.jpg`, 4 November 1935 Victory Day *Messa al campo* in front of `#5 Caserma Marinai`):
   - `barracks-1929.jpg` explicitly shows **three roof flagstaffs** on *Caserma Marinai*: a tall central pole rising from the crowned-anchor finial above the central gable, flanked by two shorter poles on the side wing gables.
   - `work/parade-1935.jpg` confirms the central roof mast was built and flown: a large crowned tricolour hangs at half-mast from it on 4 November 1935 (mourning the fallen).
   - **Background check on Casa Rossa in `work/parade-1935.jpg`:** Roughly 257 m south-west of the camera, behind warehouse bays 5–7, Casa Rossa's pale cornice and corner finials are faintly visible with **no flag rising above the roofline**. However, a tall date palm crown sits directly across Casa Rossa's central axis, blocking any conclusive view of the roof lantern top.

3. **`film/site/archive/sub-base.jpg`** (WWII photograph of San Giorgio submarine base with `MS 26` moored at the quay):
   - Shows a **free-standing ground flagstaff** (*asta / pennone*) erected directly in front of the central entrance of the submarine station shore headquarters building (`Palazzina Ufficiali`), rather than mounted on the roof.

4. **`film/site/archive/lepida-command.jpg`** (11 November 1933 photograph of *Idroscalo G. Rossetti* Command HQ at Lepida):
   - Shows festive facade draping across the upper loggia and retaining walls for the King's birthday (see §6), with no roof-lantern flagstaff.

### 4.2 External Photographic & Architectural Search on Casa Rossa

- **AIAL** (`aial.gr/ledilizia-militare-a-leros/`, `read`) confirms that Casa Rossa and `#16` were pre-existing neoclassical villas at the start of the Merikià road, adapted by the Italian Navy as *Palazzina Comando* (`#1`) and *Residenza del Comandante* (`#16`), and taken over in 1953 by the Hellenic Navy's technical service **ΥΝΤΕΛ** (*YNTEL*).
- **Local Greek heritage article** (`atheatileros.com/ksenonas-axiomatikon-casa-rossa`, `second hand`) identifies Casa Rossa as the pre-Italian summer house of the Antonellos family, renovated by ΥΝΤΕΛ in 2016–17 (note that its oral-history attribution as officers' quarters/mess conflicts with the primary Italian key on `base-view.jpg` and AIAL identifying `#1` as *Comando Base Navale*, though the building's upper terrace/lantern architecture is the same structure). A modern exterior listing exists on `greece.com` (`Διοικητήριο ΥΝΤΕΛ`, Merikies), without a high-resolution interwar roofline detail.
- **Verdict on Casa Rossa's square roof lantern (`no source found`):** **No dated 1925–1943 photograph, engineering elevation, or official document has been found** showing a flagstaff mounted on Casa Rossa's square roof lantern.

### 4.3 Standard *Regia Marina* Shore Staff Practice (`read` / `inferred`)

In Italian naval bases ashore, the national ensign flew from one of two regulation arrangements:
1. **A dedicated naval mast (*pennone / albero della bandiera*, frequently stepped with a gaff *picco* and yardarm *pennone*)** on the seafront parade ground, quay, or command promontory — at Gonià, **`#15 Albero dei segnali`** fulfilled this exact maritime-headquarters role (`seen` in `base-view.jpg` & `base-plan.jpg`), visible simultaneously from the harbour anchorage, the command house (`#16`), and the headquarters (`#1`).
2. **A free-standing courtyard/entrance flagpole** in front of the command building (as photographed at San Giorgio in `sub-base.jpg` and standard at *Palazzo Marina* / Italian naval commands, `marina.difesa.it`) or a **central facade/roof pole** over the main entrance axis (as on `#5 Caserma Marinai` in `barracks-1929.jpg` and `parade-1935.jpg`).

Because no dated evidence places a pole on Casa Rossa's square lantern, **the lantern should remain un-staffed** in the 3D reconstruction (`gonia.py` is already correct to omit one).

---

## 5. Hours of Display (*Alzabandiera* and *Ammainabandiera*)

### 5.1 Daily *Regia Marina* Routine (1930s)

The authoritative contemporaneous statement is by **Guido Almagià** (Chief of the *Ufficio Storico della Regia Marina*) in the *Enciclopedia Italiana* (1931), voce *Cerimoniale — Cerimoniale marittimo* (`read`, `treccani.it`), summarising *Regolamento di disciplina per i Corpi militari della R. Marina* (1924) and *Regolamento per il servizio a bordo delle Regie navi* (1927):

> *"Quando la nave è in porto, la bandiera viene alzata ogni mattina alle otto... Gli stessi onori si ripetono la sera al tramonto"* (when lowered).

Confirmed by continuous Italian Navy shore-headquarters ceremonial practice (`guardiavecchia.net`, La Maddalena Ammiragliato; `liberissimo.net`, La Maddalena 4 Nov official notice; `paterazzonews.com`, `read` / `second hand`):
- **07:55 — *Preparatorio*:** Five minutes before 08:00, the preparatory signal (*preparatorio*) is given so ships in harbour and shore commands synchronise their hoists with the Senior Naval Officer's mast (the *Albero dei segnali* `#15` or senior warship in Portolago Bay).
- **08:00 sharp — *Alzabandiera*:** The ensign is hoisted briskly (*sveltamente*). Under *Norme per il servizio di presidio* (1936 ed., Capo II, n. 21, `read`) and Almagià (1931, `read`):
  - The armed guard (*picchetto / guardia*) presents arms;
  - The bugler sounds three *attenti* followed by the *saluto alla bandiera* (or *Marcia al campo* on warships);
  - Where a band (*musica / fanfara*) is present (e.g. holidays/solemnities), it plays the **first 8 bars of the *Marcia Reale* followed by the first 4 bars of *Giovinezza*** (`Norme 1936`, Capo II, n. 21);
  - All military personnel in sight halt, face the flag, and salute (in naval deck/shore tradition, uncovering the cap and standing at attention; under 1936 garrison rules, executing the military salute if covered or Roman salute if bareheaded).
- **Sunset (*tramonto*) — *Ammainabandiera*:** The ensign is lowered slowly (*con lentezza*) with the identical honours, carefully folded without touching the ground, and stowed by the guard overnight. **No national ensign flew ashore at night in peacetime.**
- **Seasonal 08:00 vs 09:00 check:** Unlike the Royal Navy (which historically hoisted colours at 08:00 in summer and 09:00 in winter), primary Italian 1931 naval sources specify **08:00 every morning** (*"ogni mattina alle otto"*) with no winter shift, matching November shore orders at La Maddalena Ammiragliato (`08:00`, `liberissimo.net`). **No primary source has been found** indicating a 09:00 winter *alzabandiera* in the 1930s *Regia Marina*.

### 5.2 Exact Calculated Leros Hours for 21 April & 11 November 1938

Computed astronomically (NOAA solar-zenith algorithm, `90.833°` apparent horizon) for Portolago / Gonià (`37.131°N, 26.853°E`), using **Eastern European Time (UTC+2)** — the standard zone of the Italian Aegean Islands (*Possedimento delle Isole Italiane dell'Egeo*); Italy did not observe Daylight Saving Time in 1938 (`inferred` / astronomically calculated):

| Date (1938) | Sunrise (EET) | ***Alzabandiera*** | ***Ammainabandiera* (Sunset, EET)** | Duration Flown |
|---|---|---|---|---|
| **Thursday, 21 April 1938** (*Natale di Roma*) | 05:31 | **08:00** | **18:52** | 10 h 52 min |
| **Friday, 11 November 1938** (*Genetliaco del Re*) | 06:47 | **08:00** | **17:06** | 9 h 06 min |
| *(Reference: 21 June 1938 summer solstice)* | 04:53 | 08:00 | 19:36 | 11 h 36 min |
| *(Reference: 21 December 1938 winter solstice)* | 07:22 | 08:00 | 16:59 | 8 h 59 min |

---

## 6. Special Ceremonial Additions on 21 April 1938 and 11 November 1938

### 6.1 Statutory Rank of Both Dates in 1938 (`read`)

Under **`Legge 27 dicembre 1930, n. 1726`** (as summarised contemporaneously in the 1938 *Enciclopedia Italiana – I Appendice*, voce `Calendario`, `read` via `treccani.it`, and cross-checked in `dress.md`), Italian state anniversaries fell into three distinct legal tiers:

1. ***Feste nazionali*** (3 dates in 1938): 1st Sunday of June (*Festa dello Statuto*), 28 October (*Marcia su Roma*), and 4 November (*Anniversario della Vittoria*).
2. ***Giorni festivi a tutti gli effetti civili***: Sundays, major Catholic feasts, **21 April** (*Natale di Roma / Festa del Lavoro*, originally made a public holiday by `R.D.L. 19 aprile 1923, n. 833`), and 9 May (*Proclamazione dell'Impero*).
3. ***Solennità civili*** (7 dates after `Legge 28 marzo 1938, n. 276` added 25 April for Marconi): 11 February (Conciliazione), 23 March (Fondazione dei Fasci), **21 April (*Natale di Roma*)**, 25 April (Marconi), 24 May (Dichiarazione di guerra), 12 October (Scoperta dell'America), and **11 November (*Genetliaco di S.M. il Re Imperatore Vittorio Emanuele III*)**.

**Key nuance (`read`):** Although *both* 21 April and 11 November sat in the statutory class of ***solennità civili*** (rather than *feste nazionali*), **11 November outranked 21 April inside Royal Military and Naval ceremonial**:
- Under **`R.D. 7 ottobre 1904, n. 583`, Art. 4** (still in force throughout 1938; `read` verbatim on `marina.difesa.it`), the ***Genetliaco di S.M. il Re* (11 November)** was one of only **two *grandi solennità*** (the other being *Festa dello Statuto*) on which every commissioned warship hoisted its silk/best ***Bandiera di combattimento***: *"anche nelle grandi solennità (festa dello Statuto e genetliaco di S.M. il Re)"*.
- Under **`Norme per il servizio di presidio` (1936 ed.), Capo X, n. 133–134** (`read` on `regioesercito.it`), **11 November (*Genetliaco di S.M. il Re*)** was likewise one of only **two fixed annual dates** (alongside *Festa dello Statuto*) for a full **Garrison Military Review (*Rivista Militare*)** parading *"tutte le forze armate del presidio, degli equipaggi di navi da guerra, anche se in porto per soggiorno temporaneo"*.

### 6.2 Side-by-Side Protocol Matrix: Shore HQ vs Warships in Portolago Bay vs Civic Town

| Ceremonial Element | **21 April 1938** (*Natale di Roma / Festa del Lavoro*) | **11 November 1938** (*Genetliaco di S.M. il Re Imperatore*) | Certainty & Source |
|---|---|---|---|
| **Shore *Comando Base Navale* (Casa Rossa & `#15 Albero dei segnali`) — Main Ensign** | Clean/largest regulation **2:3 crowned naval ensign** (*Bandiera di presidio festiva*) flown **08:00–18:52 EET**. | Clean/largest regulation **2:3 crowned naval ensign** (*Bandiera di presidio festiva*) flown **08:00–17:06 EET**. | `read` (`L. 2264/1925`, `Almagià 1931`, `liberissimo.net`) |
| **Casa Rossa / HQ Facade & Balcony Draping** | Optional/standard festive exposure of crowned State/naval tricolours on public/military facades (`L. 2264/1925` Art. 4–6; `dress.md`). | **Directly attested on Leros:** On **11 November 1933**, Lepida's *Regia Aeronautica* HQ (`lepida-command.jpg`) draped **five huge crowned State tricolours** across its front loggia, retaining walls, and central staircase above the unit shield, plus angled flags flanking the steps. A matching crowned-tricolour balcony dressing on Casa Rossa's front 4-arch loggia is well supported. | `seen` (`lepida-command.jpg`), `read` (`L. 2264/1925`), `inferred` |
| ***Gran Pavese* (*Gran Gala di Bandiere*) on Casa Rossa** | **NONE.** *Gran Pavese* was strictly a **shipboard evolution** (*"ornare l'alberatura d'una nave"*, Lega Navale 1932; `dress.md`). Shore buildings did not string CIS signal flags across their roofs. | **NONE** on Casa Rossa. *(Whether `#15 Albero dei segnali` ever dressed with signal pennants on the King's birthday: `no source found`; operational signal masts ashore kept halyards clear for harbour traffic.)* | `read` (Lega Navale 1932 via `ocean4future.org`), `no source found` for `#15` |
| **Warships Moored in Portolago Bay** | Gala dressing (*Piccola Gala* = national ensigns at each masthead; or *Gran Gala* when ordered by ministerial *Foglio d'Ordini* for the Fascist *Natale di Roma* — exact 1938 *Regolamento* holiday-dressing table `no source found`). **NOT** a *Bandiera di combattimento* day under `R.D. 583/1904` Art. 4. | ***Gran Gala di Bandiere* (*Gran Pavese*)** 08:00–17:06 (national ensigns at every masthead + full bow-to-stern strings of signal flags), bow jack (*bandiera di bompresso*), **AND** hoisting of each warship's silk/best ***Bandiera di combattimento*** (`R.D. 583/1904` Art. 4), weather permitting. | `read` (`R.D. 583/1904` Art. 4; Lega Navale 1932), `no source found` for exact 21 Apr 1938 gala tier |
| **Garrison Parade (*Rivista Militare*) & Music** | Civic/Fascist labour-day rallies and youth/garrison parades (*Leva Fascista* / *Natale di Roma* ceremonies in town); 8 bars *Marcia Reale* + 4 bars *Giovinezza* at honours. | **Mandatory fixed annual *Rivista Militare*** (`Norme 1936`, Capo X, n. 133–134) uniting garrison troops and crews of warships in port; *Marcia Reale* + *Giovinezza* (`Norme 1936`, n. 21). | `read` (`Norme 1936`, n. 21, 133–134) |
| **21-Gun Salute (*Salva Reale / di 21 colpi*)** | Uncertain / no primary source for a 21-gun naval salute on 21 April (`no source found` for Leros). | Standard **21-gun salute** fired by saluting warships in port and designated coastal fortress saluting batteries (*piazze marittime*) on royal anniversaries (`Almagià 1931`: non-returned salutes *"in occasione di festività o di anniversarî nazionali"*; `no source found` for Leros 1938 battery firing log). | `read` (`Almagià 1931`), `no source found` for Leros log |
| **Evening Illumination (*Illuminazione* / *Pavese luminoso*)** | Public/civic buildings illuminated in Italian cities on major regime holidays (`inferred`; `no source found` for Casa Rossa 1938). | Warships in port could switch on electric outline lighting (*pavese luminoso*) and public/HQ facades could be illuminated after sunset on the King's birthday (`inferred`; `no source found` for Leros 1938 electrical order). | `inferred` / `no source found` |
| **Royal Standard (*Stendardo Reale*)** | **NONE.** Flown **only** when H.M. the King was physically present (`Almagià 1931`; `treccani.it` *Bandiera*). | **NONE.** King Victor Emmanuel III was not at Leros on 11 November 1938. | `read` (`Almagià 1931`, `treccani.it`) |
| **Fascist Party (PNF) Black Flag / *Gagliardetto*** | **NOT on the *Regia Marina* HQ mast.** Flown at the *Casa Littoria* / PNF headquarters in Portolago town alongside the State tricolour (tricolour to the right/higher, `L. 2264/1925` Art. 6; `dress.md`). | **NOT on the *Regia Marina* HQ mast.** Flown only by PNF organs ashore / party detachments on parade (`Norme 1936`, n. 19b). | `read` (`L. 2264/1925` Art. 2 & 6; `Norme 1936` n. 19) |

---

## 7. Evidence Provenance Matrix

| Claim | Tag | Primary / Direct Basis |
|---|---|---|
| National/State flag 2:3 ratio, vertical G–W–R (green at hoist), azure-bordered Savoy shield + Royal Crown | `read` | `Legge 24 dicembre 1925, n. 2264` (`edizionieuropee.it`) |
| *Regia Marina* ensign distinguished by *tocco rosso* inside crown; no 4-republics emblem until 1947 | `read` | Reggiani, Rizza & Sciarretta, USMM *Bollettino d'Archivio* Apr–Jun 2020, pp. 10–14 (`marina.difesa.it`) |
| Shore naval commands (*comandi, enti*) issued *Bandiera navale* / *di presidio*, not *Bandiera di combattimento* | `read` | USMM *Bollettino d'Archivio* 2020, p. 14; `R.D. 583/1904` & `R.D. 708/1939` (`marina.difesa.it`); `Norme 1936` Capo I, n. 1 |
| 1938 governing manual: *Regolamento su le bandiere, le insegne, gli onori e le visite* (Roma, 1938-XVI) | `read` | Bibliographic record & ToC (`libreriadelmare.it`); cited by title in `marina.difesa.it` (6 Apr 2021) |
| 1938–39 Base Commander = *Capitano di Vascello* Ugo Salvadori (not an Admiral) | `read` | `film/site/review/evidence/base.md` citing USMM *Uomini della Marina 1861–1946*, p. 478 |
| *C.V.* had no personal star flag; blue swallow-tail & blue *guidone* were afloat appointments only | `read` / `second hand` | Almagià 1931 (`treccani.it`); Galuppini & Gay 1992 / 1939 *Flaggenbuch* (`crwflags.com`); `Template:Bandiere della Regia Marina` |
| No *C.V.* command flag flown ashore over *Comando Base Navale* in 1938 | `inferred` / `no source found` | Absence of any shore *C.V.* rank flag in 1931–39 regulations; no primary source attesting shore hoisting |
| `base-view.jpg` shows `#1 Casa Rossa` with square arched lantern & no flag; only `#15 Albero dei segnali` flies a flag | `seen` | Direct 1×/3×/6× pixel inspection of `film/site/archive/base-view.jpg` & `base-plan.jpg` |
| `#5 Caserma Marinai` had 3 designed roof staffs & flew a crowned tricolour on its central roof staff on 4 Nov 1935; palm blocks Casa Rossa's lantern in `parade-1935.jpg` | `seen` | Direct inspection of `film/site/archive/barracks-1929.jpg` & `work/parade-1935.jpg` |
| San Giorgio submarine shore HQ used a free-standing ground flagstaff in front of its entrance | `seen` | Direct inspection of `film/site/archive/sub-base.jpg` |
| Dated 1925–1943 photographic/drawing proof of a staff on Casa Rossa's square roof lantern | `no source found` | Absent across all repository images, AIAL, `atheatileros.com`, and `greece.com` |
| Daily hours = 08:00 to sunset (*tramonto*) year-round; no 09:00 winter hoist attested | `read` / `no source found` (for winter shift) | Almagià 1931 (`treccani.it`); `guardiavecchia.net`; `liberissimo.net`; `paterazzonews.com` |
| Exact 1938 Leros sunsets: 21 Apr = 18:52 EET; 11 Nov = 17:06 EET | `inferred` | Astronomical calculation for `37.131°N, 26.853°E`, UTC+2 (no Italian DST in 1938) |
| Both 21 Apr & 11 Nov were statutory *solennità civili* under `L. 1726/1930`; 11 Nov additionally triggered *Bandiera di combattimento* afloat & Garrison *Rivista Militare* | `read` | *Enciclopedia Italiana – I Appendice* (1938, `treccani.it`); `R.D. 583/1904` Art. 4 (`marina.difesa.it`); `Norme 1936` n. 133–134 (`regioesercito.it`) |
| 11 November facade draping with oversized crowned tricolours on Leros | `seen` | Direct inspection of `film/site/archive/lepida-command.jpg` (11 November 1933) |
| *Gran Pavese* restricted to ships afloat, not shore headquarters buildings | `read` | *Vocabolario marinaresco* (Lega Navale Italiana, Roma 1932) quoted in `ocean4future.org` |
| Exact 1938 *Regolamento* table of shore flag sizes, 21 April warship *Piccola/Gran Gala* tier, and Leros 1938 gun-salute / illumination orders | `no source found` | Full 1938 printed manual and Leros base daily orders (*Ordini del Giorno Marina Lero 1938*) not digitized online |

---

## 8. Bibliography & Verified Sources

*(Includes copyrighted and public-domain works with full attribution; direct quotes kept ≤ 25 words.)*

### Primary Statutes, Regulations & Contemporaneous Reference Works
- **Regno d'Italia**, *R.D. 11 aprile 1848* (Carlo Alberto) & *R.D. 25 marzo 1860* (naval war ensign with crowned Savoy shield and *tocco rosso*), reproduced in USMM *Bollettino d'Archivio* (2020), pp. 10–11 (Public Domain).
- **Regno d'Italia**, *R.D. 7 ottobre 1904, n. 583* (istituzione della Bandiera di combattimento, Art. 4 on *grandi solennità: festa dello Statuto e genetliaco di S.M. il Re*) & *R.D. 12 maggio 1939, n. 708* (*G.U.* n. 120, 23 May 1939), verified via Marina Militare: https://www.marina.difesa.it/cosa-facciamo/per-la-cultura/tradizioni/Pagine/bandiere_comabattimento_stendardi.aspx (Public Domain statute text; website © Ministero della Difesa).
- **Regno d'Italia**, *Legge 24 dicembre 1925, n. 2264* (converting *R.D.L. 24 settembre 1923, n. 2072*, *G.U.* 29 Dec 1925, n. 301), verified via Edizioni Europee: https://www.edizionieuropee.it/law/html/1/zn13_01_00a.html (Public Domain statute text; presentation © Edizioni Europee).
- **Regno d'Italia**, *Legge 27 dicembre 1930, n. 1726* & *Legge 28 marzo 1938, n. 276*, summarised in *Enciclopedia Italiana – I Appendice* (Roma, Istituto della Enciclopedia Italiana, 1938), voce *Calendario*: https://www.treccani.it/enciclopedia/calendario_res-43d323a5-8b74-11dc-8e9d-0016357eee51_(Enciclopedia-Italiana)/ (© Istituto della Enciclopedia Italiana — all rights reserved).
- **Ministero della Marina (Gabinetto)**, *Regolamento su le bandiere, le insegne, gli onori e le visite*, Roma, Istituto Poligrafico dello Stato – Libreria, 1938-XVI (148 pp., signed Adm. Domenico Cavagnari). Bibliographic record & Table of Contents verified via Libreria del Mare: https://libreriadelmare.it/negozio/regolamento-su-le-bandiere-le-insegne-gli-onori-e-le-visite-aa-vv-ldm1753971599/ ; also cited by Marina Militare *Notiziario Online* (6 Apr 2021): https://www.marina.difesa.it/media-cultura/Notiziario-online/Pagine/20210406_imbroncamento_pennoni_nave_vespucci.aspx (Government publication, Italy; rare print edition).
- **Ministero della Guerra**, *Norme per il servizio di presidio* (Edizione 1936), Capo I–II & Capo X, verified via: https://www.regioesercito.it/pages/manumil5.html (Historical military manual; transcription © RegioEsercito.it).
- **Almagià, Guido** (with E. Pagliano & G. B. Borea d'Olmo), *"Cerimoniale — Cerimoniale marittimo"*, in *Enciclopedia Italiana* (Roma, 1931): https://www.treccani.it/enciclopedia/cerimoniale_(Enciclopedia-Italiana)/ (© Istituto della Enciclopedia Italiana — all rights reserved).
- **Istituto della Enciclopedia Italiana**, *"Bandiera"*, in *Enciclopedia Italiana* (Roma, 1930): https://www.treccani.it/enciclopedia/bandiera_(Enciclopedia-Italiana)/ (© Istituto della Enciclopedia Italiana — all rights reserved).
- **Lega Navale Italiana**, *Vocabolario marinaresco* (Roma, 1932), entry *Gala di Bandiere* (*Piccola gala* / *Grande gala*), quoted verbatim in Paolo Giannetti, *"Cosa è il Gran Pavese?"*, Ocean4Future (30 July 2023): https://www.ocean4future.org/savetheocean/archives/60975 (© Ocean4Future / original © Lega Navale Italiana 1932).

### Official Navy History, Vexillology & Secondary Monographs
- **Reggiani, Paolo, Claudio Rizza & Marco Sciarretta**, *"Vessilli navali italiani 1797–2020"*, *Bollettino d'Archivio dell'Ufficio Storico della Marina Militare*, Anno XXXIV (aprile–giugno 2020), pp. 9–58 (ISSN 1826-6428; ISBN 978-88-99642-34-1): https://www.marina.difesa.it/media-cultura/editoria/bollettino/Documents/2020/2020_bollettino_archivio_aprile_giugno.pdf (© Ufficio Storico della Marina Militare).
- **Marina Militare Italiana**, official tradition & news pages:
  - *Bandiere militari*: https://www.marina.difesa.it/cosa-facciamo/per-la-cultura/tradizioni/Pagine/bandiere_militari.aspx (© Ministero della Difesa).
  - *Bandiera Nazionale e Bandiere Navali*: https://www.marina.difesa.it/cosa-facciamo/per-la-cultura/tradizioni/Pagine/bandiera_nazionale_navali.aspx (© Ministero della Difesa).
  - *L'ammiraglio Valter Girardelli nuovo Capo di Stato Maggiore della Marina Militare* (22 June 2016 — shore Flag Officer *insegna di comando* at Palazzo Marina): https://www.marina.difesa.it/media-cultura/Notiziario-online/Pagine/20160622_CSM.aspx (© Ministero della Difesa).
- **Alberini, Paolo & Franco Prosperini**, *Uomini della Marina 1861–1946. Dizionario biografico*, Roma, Ufficio Storico della Marina Militare, 2015 (p. 478 *Ugo Salvadori*; p. 497 *Arturo Solari*; verified in `film/site/review/evidence/base.md`; © USMM).
- **Galuppini, Gino & Franco Gay**, *"Le insegne e le bandiere della Marina italiana"*, *Rivista Marittima* (1992), & *Flaggenbuch* (Oberkommando der Kriegsmarine, 1939), synthesised via Flags of the World (FOTW), *Kingdom of Italy — Naval Rank Flags*: https://www.crwflags.com/fotw/flags/it~krank.html (© FOTW contributors / © Rivista Marittima).
- **Wikipedia (it)**, *Template:Bandiere della Regia Marina*: https://it.wikipedia.org/wiki/Template:Bandiere_della_Regia_Marina (CC BY-SA 4.0).
- **Mucedola, Andrea (Amm.)**, *"Le bandiere e le insegne della Marina Militare italiana"*, Ocean4Future (4 Oct 2020): https://www.ocean4future.org/savetheocean/archives/44721 (© Ocean4Future).
- **Stato Maggiore della Difesa**, *Direttiva SMD-G-106* (*Regolamento sul Servizio territoriale e di Presidio*, May 1973, Allegato 14 & 17 — standard 2:3 military flag dimensions), reproduced via Bandiere del Mondo: https://bandieredelmondo.it/dimensioni-bandiere-grandezze/ (© Bandiere del Mondo).
- **Shore *alzabandiera* / *ammainabandiera* practice**:
  - La Maddalena Ammiragliato official notice (Scuola Sottufficiali M.M. Comunicato n. 4, 31 Oct 2013): https://www.liberissimo.net/sabato-02-novembre-2013-commemorazione-dei-defunti/ (© Liberissimo.net).
  - *Guardiavecchia.net* (La Maddalena Ammiragliato routine, 08:00 & 5-min *preparatorio* to sunset): https://www.guardiavecchia.net/qualcuno-ha-dimenticato-di-fare-lammainabandiera/ (© Guardiavecchia.net).
  - Rancan, Francesco, *"La Bandiera Nazionale"*, *La Voce del Paterazzo* (31 May 2019): https://www.paterazzonews.com/la-bandiera-nazionale/ (© A.S.D. Il Paterazzo).
  - Betasom Forum (*Fiamma di navigazione* / *SMD-G-106* signalman notes): https://www.betasom.it/forum/index.php?/topic/33899-fiamma-di-navigazione-bandiera-sulle-navi/ (© Betasom contributors).

### Local Leros Archival Images & Architectural Sources
- **Martinoli, Simona & Eliana Perotti**, *Architettura coloniale italiana nel Dodecaneso 1912–1943*, Torino, Fondazione Giovanni Agnelli, 1999, pp. 230–231 (© Fondazione Giovanni Agnelli) — reproduced in repository as `film/site/archive/base-view.jpg` and `film/site/archive/base-plan.jpg`.
- **Petracco, Rodolfo**, *Caserma Marinai* front elevation (`RODI - III - 1929 - VII`), repository `film/site/archive/barracks-1929.jpg`.
- **AIAL (Associazione Italiana Amici di Leros)**, *L'edilizia militare a Leros* (reprinted from *Portolago e dintorni*, ETPbooks, 2022): https://www.aial.gr/ledilizia-militare-a-leros/ (© AIAL / ETPbooks), and archival photograph `10_caserma.marinai-4.11.35.jpg` (4 November 1935) in repository as `work/parade-1935.jpg`.
- **Repository archival photos:** `film/site/archive/lepida-command.jpg` (11 November 1933, Lepida Command HQ), `film/site/archive/sub-base.jpg` (San Giorgio submarine base with `MS 26`).
- **Atheati Leros**, *"Ξενώνας Αξιωματικών (Casa Rossa)"*: https://atheatileros.com/ksenonas-axiomatikon-casa-rossa (© Atheati Leros).
- **Greece.com**, *"Διοικητήριο ΥΝΤΕΛ"* (Merikies, Leros photo listing by `Tasos_Mega`): https://www.greece.com/photos/destinations/Dodecanese/Leros/Beach/Merikies/%CE%94%CE%B9%CE%BF%CE%B9%CE%BA%CE%B7%CF%84%CE%AE%CF%81%CE%B9%CE%BF_%CE%A5%CE%9D%CE%A4%CE%95%CE%9B/21010885 (© Greece.com / photo © respective owner).

---

## Blocked URLs

The following URL refused automated access during `google:browse` verification and was verified via contemporaneous primary/secondary sources instead:
- `https://www.normattiva.it/eli/id/1931/01/13/030U1726/ORIGINAL` (*Legge 27 dicembre 1930, n. 1726* — blocked from automated browsing; statutory classification of 21 April and 11 November verified instead via the contemporaneous 1938 *Enciclopedia Italiana – I Appendice*, voce `Calendario`, on `treccani.it`, and `film/site/review/evidence/dress.md`).
