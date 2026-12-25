# Portolago — Evidence Desk Summary

*Maintained on branch `antigravity/evidence` against builder HEAD `776f4f9` (`origin/claude/eloquent-lamport-3ip2o5`). Updated 25 December 2026.*

---

## Wrong claims and urgent corrections (fix first)

1. **`index.html` L506 — Lepida headquarters build date (`claims.csv` C007, verdict: `wrong`):** States *"This was its headquarters, built in 1929–30."* King Victor Emmanuel III visited the *Palazzina Comando* on **24 May 1929** ([Leros Military History](https://lerosmilitaryhistory.com/aeroporto-g-rosseti/)), and [AIAL](https://www.aial.gr/ledilizia-militare-a-leros/) documents construction of the Lepida base across **1928–1930**. **Fix:** *"built in 1928–29 as part of the base works of 1928–30; King Victor Emmanuel III visited it in May 1929."*
2. **`places.json` L384–414 — Naval Hospital front & 1938 name (`claims.csv` C032, verdict: `wrong`):** Still describes the post-war rebuilt front (*"Its front is later than the rest, a rebuilding after the war"*), contradicting the builder's own B5 model update from the 1936 photograph (*The Leros Way*, card 49). Also calls it *Ospedale della Marina* instead of its 1936/38 name **`Infermeria Autonoma Regia Marina`** and omits contractor **Impresa Urban** (1935 plans, operational January 1936). **Fix:** Update `places.json` name, front description, and builder note to match the 1936 photograph and B5 model.
3. **`captions/portolago-film.el.vtt` C1 — Greek caveat mistranslation (`claims.csv` C073, verdict: `wrong`):** Translates *"What stands in the streets is imagined"* as **`Όσα στέκονται στους δρόμους είναι φανταστικά`**. In modern Greek, `φανταστικά` means *"fantastic / wonderful"*, inverting the scholarly caveat. **Fix:** `Όσα εμφανίζονται στους δρόμους αποτελούν υποθετική αναπαράσταση.`
4. **`facts.csv` F24 — "7,500 people lived in the new township by 1936" (`claims.csv` C015, verdict: `wrong`):** Correctly excluded from the film and page; now disproven from primary statistics. ISTAT's *VIII Censimento Generale della Popolazione (21 aprile 1936)*, Vol. V, p. 11 records **13,657** *popolazione presente* across the **entire island of Leros** (up **+7,499** from 6,158 in 1931, overwhelmingly military personnel). Hughes & Issaias (p. 1248) misattributed the island-wide increment to Portolago township alone.
5. **Visual & model bugs flagged in `messages.md` E3 (not yet rebuilt):**
   - `lepida.jpg`: right lower crowned flag clips into the rock outcrop.
   - `cazzuni.jpg`: 3–4 loose limestone boulders lie on the beaten-earth path (violating the owner's loose-rock rule).
   - `cimitero-chapel.jpg`: rendered cypresses (~4.5–5 m) are far too mature compared with Capt. Aldo Cocchia's July 1941 eyewitness account of sparse, stunted cypresses.
   - `ascolto.jpg` / `ascolto-within.jpg`: paint should be yellow-ochre overall with **red azimuth graduations** on the trench rim (not black-on-white ticks or camouflage lobes), and the central platform carried an **Officine Galilei Aerofono** (Messina twin) rather than an open hollow drum.
   - `merikia.jpg` / `merikia-tunnel.jpg`: bright horizontal tricolour hoops on the wooden sentry box are unsourced for 1930s Regia Marina depots; repaint plain dark green / *grigio-verde*.

*(Dimension discrepancies exceeding 3% or 0.5 m will be hoisted to this section upon completion of Pass 5 `dimensions.csv`.)*

---

## Top 10 findings that matter most

1. **Statutory renaming of Portolago → Lakki (`claims.csv` C048; `questions.md` Q3):** `index.html` L641 says *"we have found no act renaming it."* Greek law never recognised the Italian name *Portolago*; **Royal Decree of 16 September 1948 (ΦΕΚ Α 248 / 28.09.1948)** formally constituted `Δήμος Λέρου` with `Λακκίον` (*Lakki*), restoring the pre-Italian toponym after Law 518/1948 (ΦΕΚ Α 7 / 09.01.1948; union ceremony 7 March 1948).
2. **Flag law & crown rule (`dress.md`; `messages.md` E1–E2):** Verified against **Legge 24 dicembre 1925, n. 2264** (converting R.D.L. 2072/1923) and **Legge 24 giugno 1929, n. 1085**. Crowned Savoy shield = Royal/State/Armed Forces offices (*uffici governativi*, Arts. 1–2); uncrowned shield = municipalities (*enti pubblici locali*, Art. 3), private citizens, and commercial/hotel premises (Albergo Roma, Cinema-Teatro Roma).
3. **Lepida 1933 badge & 1 October 1937 disbandment (`questions.md` Q13; `messages.md` E1):** The diagonal shield on the *Palazzina Comando* in the 11 November 1933 (King's Birthday) photo is the **V° Stormo Misto Egeo** (Maltese cross + `F.E.R.T.` + three eagles), disbanded on **1 October 1937** (already acted on by builder in B2, moving Lepida to 3 June 1934).
4. **San Giorgio 1938–39 submarines (`questions.md` Q14; `messages.md` E1):** Submarines stationed at Leros in 1938–39 were **600-series *Adua*-class** (60.18 × 6.45 m, dark blue-black hull), not the June 1940 wartime boats (already acted on by builder in B2).
5. **1938 office vs. private typewriters (`dress.md`; `messages.md` E2, E4):** The **Olivetti *Studio 42*** (1935) was a semi-portable machine for private studies and hotel writing rooms; public and military desks in 1934–38 used the standard **Olivetti *M40*** (1930). Terragni's *Sant'Elia* (1936) and *Lariana* (1936–37), Chiesa's *Luminator* (1933), and Ponti's *0024* (1931) and *Bilia* (1932) all pass the ≤1938 cut-off.
6. **Battery count disagreement (`claims.csv` C065):** `index.html` L568 states *"Twenty-four gun batteries"* (matching AIAL / USMM: 24 artillery batteries, 102 guns), whereas *Leros Military History* counts **25 batteries (103 guns)**. Note the minor inventory difference.
7. **Royal Technical School locations (`claims.csv` C049):** `index.html` L642 places the 1949–64 Royal Technical School only *"in the sailors' barracks"*. Both AIAL and Greek historians (Vervenioti 2010) document dormitories and workshops across **Lakki (*Caserma Marinai*), Lepida (*Caserma Avieri*, Pad. 11), and San Giorgio (Submarine Barracks, Pad. 16)**.
8. **Psychiatric colony exact legal dates (`claims.csv` C050):** Established by **Royal Decree of 18 March 1957 (ΦΕΚ Α 76 / 07.05.1957)** and opened to its first patients on **3 July 1958**.
9. ***Vasilissa Olga* 26 September 1943 timing & toll (`claims.csv` C038; `questions.md` Q8):** British Admiralty War Diary times the raid at **09:15** (70 dead: 6 officers, 64 ratings) and *HMS Intrepid*'s capsize around **02:00 on 27 September**; Hellenic Navy records time the raid at **09:57** (sank 10:11) with **72 naval dead + 8 civilians**.
10. **Casa del Balilla & Customs House opening date nuance (`claims.csv` C017):** `index.html` L159 and L629 state both *"opened on 28 November [1933]"*, whereas `facts.csv` F14 and `places.json` L298 accurately note **28 November 1933** was the publication date of the report in *Il Messaggero di Rodi*.

---

## Status: done and next

| Pass | Deliverable | Status |
|---|---|---|
| Messages | [`messages.md`](messages.md) (E1–E5, answering B1–B5 + visual audit of 14 island renders) | **Done & pushed** |
| Pass 1a | [`questions.md`](questions.md) (Q1–Q14 answered independently before opening site copy) | **Done & pushed** |
| Pass 3 | [`island.md`](island.md) (all 13 places outside Portolago, 60–90 words each, sources) | **Done & pushed** |
| Pass 9 | [`dress.md`](dress.md) (flag law, 1930–38 calendar, adornments, ≤1938 furniture catalogue) | **Done & pushed** |
| Pass 1b | [`claims.csv`](claims.csv) (73 grouped claim rows covering `index.html`, `places.json`, `captions/*.vtt`, `facts.csv`) & [`README.md`](README.md) | **Done & pushed** |
| Pass 4 | `languages.md` (line-by-line native Italian & Greek review + 10% Pass 1b re-verification) | **Next** |
| Pass 5 | `dimensions.csv` (model dimensions vs. drawings/tables, flagging >3% or >0.5 m) | Queued |
| Pass 6 | `writing.md` (British English prose review across whole page) | Queued |
| Pass 7 | `letters/` (Greek & Italian archive requests for GAK Rhodes, GAK Leros, ET, ACS, USMM, USAM, IGM, Istituto Luce, Diocese of Rhodes, Petracco/Bernabiti heirs) | Queued |
| Pass 8 | Automated tests (`scripts/check.py`, `scripts/check_site.py`) & external link audit | Queued |

---

## Questions for the builder

1. **Naval Hospital (`places.json` L384–414):** Now that the 3D model follows the 1936 photograph (`INFERMERIA AUTONOMA R. MARINA`, B5), are you updating the `places.json` entry and Italian title in the next site rebuild?
2. **Island renders (`E3`):** Will you patch the five flagged items (`lepida.jpg` clipping flag, `cazzuni.jpg` boulders on path, `cimitero-chapel.jpg` oversized cypresses, `ascolto.jpg` yellow-ochre/red azimuth ticks & Galilei aerofono, `merikia.jpg` tricolour sentry box) before publishing?
3. **28 November 1933 wording:** Do you prefer keeping *"opening reported 28 November 1933"* consistently across `index.html`, `places.json`, and `facts.csv` until GAK Rhodes sends the *Messaggero di Rodi* clipping?

---

## For the owner

1. **Archival letters (`letters/`, coming in Pass 7):** Once drafted, the ten letters (GAK Rhodes — notably sub-file **I17 no. 008** for the Naval Hospital and 1938 *Messaggero di Rodi* issues — GAK Leros, National Printing House of Greece for ΦΕΚ Α 248/1948, ACS Rome, USMM, USAM, IGM, Istituto Luce, Diocese of Rhodes, and Petracco/Bernabiti heirs) will need your name/contact details added as sender and dispatch by email or post.
2. **Interactive viewer / PDF access:** Direct downloads of `aial.gr/wp-content/uploads/2016/10/1-2_alberghini-1.pdf` and `eetaa.gr`, as well as interactive page-flipping in `byterfly.eu` (Martinoli & Perotti 1999) and `issuu.com`, are blocked in this cloud environment. Where a claim cites Martinoli & Perotti without a second open online source, `claims.csv` explicitly flags that the book page was cited via the project's existing notes rather than reopened directly here.
3. **Greek caption C1 (`φανταστικά`):** Recommend fixing immediately before any Greek-speaking previewer watches the film.
