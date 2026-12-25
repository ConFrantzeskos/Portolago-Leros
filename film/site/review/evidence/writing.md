# Portolago — English Prose and Voice Review (`writing.md`)

*Pass 6 against builder HEAD `776f4f9` (`origin/claude/eloquent-lamport-3ip2o5`). Read aloud from top to bottom across `film/site/index.html`, `film/site/places.json`, and `film/site/captions/portolago-film.en.vtt`. Target voice: plain, sure, specific, British English, short on adjectives, with no slogans — and every edit strictly bounded by verified evidence.*

---

## Overall assessment

The English voice on the page is already strong: concrete, dry, restrained on war and detention, and free of tourist-brochure adjectives or ideological slogans. British spelling is consistent (`metre`, `harbour`, `colour`, `storey`, `modelled`, `programme`, `centre`), with zero American spelling slips.

The edits below fix a small number of genuine slips: one American floor-numbering slip (*"put a second floor on it"*), a few incomplete sentence fragments in `places.json`, inconsistent contractions (*"You can’t"* / *"We don’t"* against otherwise uncontracted prose), mild repetition across adjacent sections, and a handful of lines that read slightly flat, vague, or awkward aloud.

---

## 1. `film/site/index.html` — Line-by-line prose edits

### Story & main narrative

- **L302 (School)**
  - **Original:** `Petracco’s school was meant for the children of the garrison. It goes round a small court open to the sky, on the spot where Our Lady of the Lake had stood.`
  - **Proposed:** `Petracco’s school was built for the children of the garrison. It wraps round a small court open to the sky, on the spot where Our Lady of the Lake had stood.`
  - **Why:** *"goes round"* is slightly slack; *"was built for"* and *"wraps round"* are firmer and more concrete.

- **L318 (San Francesco)**
  - **Original:** `In the photograph the congregation has spread out along the platform to be in the picture.`
  - **Proposed:** `In the photograph the congregation has spread out along the platform to face the camera.`
  - **Why:** Avoids the repetition of *"photograph"* … *"picture"*.

- **L328 (October 1940 raid)**
  - **Original:** `British bombs fell on the port in October 1940 and hit the church, which was seventeen months old.`
  - **Proposed:** `British bombs fell on the port in October 1940 and hit the church, barely seventeen months after it opened.`
  - **Why:** Buildings are not usually called *"seventeen months old"* in plain British prose; *"seventeen months after it opened"* is natural and exact.

- **L336 (*Vasilissa Olga*)**
  - **Original:** `The bombers came just before ten. The Olga sank within a quarter of an hour, and some seventy of her crew died.`
  - **Proposed:** `The bombers came shortly before ten by local time. The Olga sank within a quarter of an hour, with the loss of about seventy of her crew.`
  - **Why:** *"shortly before ten by local time"* respects the British Admiralty log's 09:15 (timezone difference, `claims.csv` C038); *"with the loss of about seventy"* reads cleanly aloud.

- **L352 (17 November 1943)**
  - **Original:** `At dawn next morning the Italian flag was still flying over one of the naval barracks, and sailors climbed onto the roof to take it down before the Germans could.`
  - **Proposed:** `At dawn the next morning the Italian flag was still flying over one of the naval barracks; sailors climbed onto the roof to haul it down before the Germans could.`
  - **Why:** *"haul it down"* (matching Italian *ammainare* in `it.vtt` T30) is idiomatic nautical British English and cleaner than *"take it down"*.

- **L368 (San Francesco repair)**
  - **Original:** `San Francesco had been hit by British aircraft in 1940 and by German ones in 1943.`
  - **Proposed:** `San Francesco had been hit by British bombers in 1940 and by German ones in 1943.`
  - **Why:** More specific and avoids the flat *"aircraft … ones"* pairing.

- **L401 (Secondary school & lost town hall wing)**
  - **Original:** `A secondary school with a round refectory and a pergola was drawn in 1938 and stayed in the drawer. Its classes met over the market.`
  - **Proposed:** `A secondary school with a round refectory and a pergola was drawn in 1938 and never left the drawing board. Its classes met above the market.`
  - **Why:** *"stayed in the drawer"* is slightly colloquial next to *"never left the drawing board"* at L468; *"above the market"* matches `captions` T35 and `places.json` L20.

- **L413 (Present day)**
  - **Original:** `The brick arch under the market clock was being held up by clamps in 2025, and there is a plan to put a library and a history archive on the third floor of the tower.`
  - **Proposed:** `In 2025 the brick arch under the market clock was braced with temporary clamps, and the municipality plans to put a library and a local history archive on the upper floor of the tower.`
  - **Why:** *"braced with temporary clamps"* is sharper than *"being held up by clamps"*, and *"the municipality plans"* replaces vague *"there is a plan"*.

- **L468 (Lost & unbuilt heading)**
  - **Original:** `You can’t visit these. Two were built and have gone. The other two never left the drawing board.`
  - **Proposed:** `None of these can be visited. Two were built and have gone; the other two never left the drawing board.`
  - **Why:** Removes the only contraction (`can’t`) in `index.html`, keeping the voice consistent across the whole page.

### Island section (13 places outside Portolago)

- **L490 (Agia Marina Customs House — BRITISH ENGLISH FIX)**
  - **Original:** `There was already a building on the quay. In 1932–33 Petracco put a second floor on it, and a pergola along the front for the shade.`
  - **Proposed:** `A building already stood on the quay. In 1932–33 Petracco added an upper storey and a pergola along the front for shade.`
  - **Why:** **"second floor"** is American English for a two-storey building (in British English it is the *first floor* / *upper storey*, as `places.json` L165 uses elsewhere). Also *"for shade"* is cleaner than *"for the shade"*.

- **L506 (Lepida — FACT + PROSE FIX)**
  - **Original:** `The seaplane base came first, in 1923, ten years before the town. This was its headquarters, built in 1929–30.`
  - **Proposed:** `The seaplane base came first, in 1923, ten years before the town. This was its headquarters, built in 1928–29 as part of the base works of 1928–30.`
  - **Why:** Corrects the `wrong` build date (`claims.csv` C007: King Victor Emmanuel III visited on 24 May 1929).

- **L514 (Power station)**
  - **Original:** `Power station, 1936. The tower wears giant electric sockets, three of them. The cables to Portolago, Platanos and Lepida are said to have run from there.`
  - **Proposed:** `Power station, 1936 (S.I.E.R.). Three oversize ceramic insulator housings project from the tower; cables to Portolago, Platanos and Lepida are said to have run from here.`
  - **Why:** *"wears giant electric sockets, three of them"* reads slightly whimsical/over-dressed for this voice; naming the architectural motif plainly (or keeping *"three oversized sockets"* if preferred) stays specific and dry.

- **L525 (Cemetery chapel)**
  - **Original:** `At the end of the cypresses the arch comes back, twice as wide, as a chapel with no front wall. The whole cemetery is planned as one straight look from the gate to the altar.`
  - **Proposed:** `At the end of the cypress avenue the arch returns, twice as wide, as a chapel open at the front. The whole cemetery is laid out on one straight sightline from the gate to the altar.`
  - **Why:** *"returns"*, *"open at the front"*, and *"sightline"* are tighter and clearer than *"comes back"* and *"one straight look"*.

- **L542 (Merikia)**
  - **Original:** `Powder. Each magazine sat behind its own ring of earth, so that if one went up the next would not.`
  - **Proposed:** `Munitions. Each magazine sat behind its own earth bank, so that if one exploded the next would not.`
  - **Why:** Modern naval stores held high-explosive shells and charges, not black powder (*"Powder"* sounds 18th-century), and *"earth bank"* is more accurate than *"ring of earth"* (the banks open on the rail side).

- **L560 (Monte Patella listening wall)**
  - **Original:** `Listening wall, Monte Patella, before radar. A man stood in the trench under the curve, moved his head until the engines were loudest, read the angle off the scale and telephoned it down.`
  - **Proposed:** `Acoustic listening wall, Monte Patella, c. 1939, before radar reached Leros. An operator stood in the trench beneath the concrete curve, tracked the loudest point of engine noise, read the bearing off the red scale on the rim and telephoned it down to the bunker.`
  - **Why:** Incorporates Alberghini Maltoni's verified technical details (`claims.csv` C064, E2–E3) in crisp British English.

- **L568 (Batteries)**
  - **Original:** `Twenty-four gun batteries stood round the island by 1943.`
  - **Proposed:** `Twenty-four gun batteries (twenty-five in some Greek counts) stood round the island by 1943.`
  - **Why:** Reflects the `sources disagree` finding (`claims.csv` C065: AIAL/USMM 24 vs. *Leros Military History* 25).

### Timeline (`#history`) & Making (`#made`)

- **L641 (1948 timeline)**
  - **Original:** `The Dodecanese celebrates union with Greece on 7 March. The town is now called Lakki, though we have found no act renaming it.`
  - **Proposed:** `The Dodecanese celebrates union with Greece on 7 March. Greek law never adopted the name Portolago; a royal decree of 16 September 1948 (ΦΕΚ Α 248/1948) formally lists the settlement under its older name, Lakki.`
  - **Why:** Updates the now-solved statutory question (`claims.csv` C048, `questions.md` Q3).

- **L642 (1949 timeline)**
  - **Original:** `A Royal Technical School for boys opens in the sailors’ barracks, run by army officers. Many of the boys are young leftists or captured partisans. It closes in 1964.`
  - **Proposed:** `A Royal Technical School for boys opens in March in the former Italian barracks at Lakki, Lepida and San Giorgio, run by army officers. Many of the boys are young leftists or captured partisans. It closes in 1964.`
  - **Why:** Reflects the verified multi-site footprint (`claims.csv` C049).

- **L664 (How it was made)**
  - **Original:** `What lies about in the streets and rooms, the cars, the crates and the coffee cups, follows photographs of the time and not a record of this town.`
  - **Proposed:** `The smaller details in the streets and rooms — cars, crates, café tables and coffee cups — follow photographs of the period rather than a record of Portolago itself.`
  - **Why:** *"What lies about"* sounds slightly untidy/casual; em-dashes clean up the run-on commas.

---

## 2. `film/site/places.json` — Prose & sentence-fragment fixes

Several `inferred` fields in `places.json` contain verbless noun-phrase fragments alongside full sentences. Turning them into clean, consistent sentences (or consistent parallel phrases) makes the cards read much better aloud:

- **Cinema-Teatro (`inferred`)**
  - **Original:** `The stage house, the north front and the exact shades of cream and red.`
  - **Proposed:** `The stage house, the north front and the exact shades of cream and red are also inferred.`

- **Naval Hospital (`inferred` & `body`)**
  - **Original:** `The left half of the front, the north and east sides and all the wards.` *(and body still describes the post-war front)*
  - **Proposed:** Rewrite alongside the B5 1936-front update (`claims.csv` C032), closing the fragment: `The right half of the 1936 front, the north and east elevations and all the wards are inferred.`

- **Workers' Flats (`inferred`)**
  - **Original:** `The exact red, the pale trim, the fences, paths, furniture and washing.`
  - **Proposed:** `The exact shade of red, the pale trim, the fences, paths, furniture and washing are inferred.`

- **Officers' Club (`inferred`)**
  - **Original:** `We don’t know whether the wing was ever built.`
  - **Proposed:** `It is not known whether the low hall wing was ever built.` *(or `We do not know whether the wing was ever built.` — removes the only contraction in `places.json`.)*

- **Sailors' Barracks (`inferred`)**
  - **Original:** `The colours, which are taken from the building today. The rear openings, the floors, the ground-floor rooms and all furniture.`
  - **Proposed:** `The colours are taken from the building today; the rear openings, internal floors, ground-floor rooms and all furniture are inferred.`

---

## 3. `film/site/captions/portolago-film.en.vtt` — English caption review

The English captions are remarkably well-paced (~12–18 chars/sec) and spare. Only two minor improvements are worth proposing:

- **T30**
  - **Original:** `At dawn next day, sailors climbed onto a / barracks roof to take down the Italian flag.`
  - **Proposed:** `At dawn the next day, sailors climbed onto a / barracks roof to haul down the Italian flag.`
  - **Why:** *"the next day"* and *"haul down"* sound sharper and more nautical while preserving subtitle length.

- **C1**
  - **Original:** `A reconstruction from plans and photographs. / What stands in the streets is imagined.`
  - **Proposed:** `A reconstruction from plans and photographs. / Street life and furnishings are inferred.` *(or `What appears in the streets is inferred.`)*
  - **Why:** *"What stands in the streets is imagined"* caused awkward calques in both Italian (`Ciò che sta nelle strade è immaginato`) and Greek (`Όσα στέκονται στους δρόμους είναι φανταστικά`). Using *"inferred"* (matching `index.html` L663) or *"reconstructed from period photographs"* is clearer in all three languages.
