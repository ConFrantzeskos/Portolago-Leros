# Portolago — Italian and Greek Language Audit (`languages.md`)

*Pass 4 against builder HEAD `776f4f9` (`origin/claude/eloquent-lamport-3ip2o5`). Every Italian and Greek string in `film/site/index.html`, `film/site/places.json`, `film/site/captions/portolago-film.it.vtt`, and `film/site/captions/portolago-film.el.vtt` has been read as an educated native speaker of each language, checking orthography, accents, register, 1938 building names, and three-language parity with English.*

---

## 1. Critical fixes (wrong meaning, grammar error, or wrong 1938 name)

| Where | Language | Current text | Fault | Proposed replacement |
|---|---|---|---|---|
| `captions/portolago-film.el.vtt` **C1** | Greek | `Όσα στέκονται στους δρόμους είναι φανταστικά.` | **Wrong meaning (dangerous false friend).** In modern Greek, `φανταστικά` means *"fantastic / wonderful"*, turning the scholarly caveat into self-praise. `στέκονται` ("stand") is also a literal English calque. | `Όσα εμφανίζονται στους δρόμους αποτελούν υποθετική αναπαράσταση.` *(or shorter for subtitle speed: `Όσα βλέπετε στους δρόμους είναι υποθετικά.`)* |
| `captions/portolago-film.it.vtt` **T11** | Italian | `Dei sette edifici della via dei negozi, i greci li possedevano tutti tranne uno.` | **Grammatical clash (anacoluthon).** Opening with partitive `Dei sette edifici...` and then resuming with `li possedevano tutti` breaks standard Italian syntax. | `Tutti i sette edifici della via dei negozi, tranne uno, appartenevano a greci.` *(or `Dei sette edifici della via commerciale, sei appartenevano a greci.`)* |
| `captions/portolago-film.it.vtt` **T35** | Italian | `Le sue classi si tenevano sopra il mercato.` | **Wrong noun (English calque).** In Italian, `classi` means groups of pupils or schoolrooms, not lessons (`si tenevano` takes `lezioni`). | `Le lezioni si tenevano sopra il mercato.` |
| `captions/portolago-film.el.vtt` **T23** | Greek | `Οι καμπάνες χτυπούσαν ώς αργά.` | **Accent error in monotonic Greek.** Preposition `ως` ("until") is unaccented in standard monotonic orthography. | `Οι καμπάνες χτυπούσαν ως αργά.` *(or more natural: `Οι καμπάνες χτυπούσαν μέχρι αργά.`)* |
| `index.html` **L150** | Greek | `στου φασισμού το ποταμό ούλους να μας βαφτίσει` | **Missing final `-ν` before stop `π`.** Standard Greek requires `τον ποταμό` (keep the dialectal Lerian `ούλους`, which is authentic). | `στου φασισμού τον ποταμό ούλους να μας βαφτίσει` |
| `places.json` (`Ospedale della Marina`) | Italian (1938 name) | `Ospedale della Marina` | **Out of its time.** The 1936 photograph (*The Leros Way*, card 49, B5) and AIAL show the parapet inscription and official 1936–38 title were **`Infermeria Autonoma R. Marina`**. | `Infermeria Autonoma Regia Marina` *(with note: later Naval Hospital / Ospedale della Marina)* |
| `places.json` (`Cinema-Teatro`) | Italian (1938 name) | `Cinema-Teatro` | **Incomplete 1938 name.** In 1938 the theatre-cinema opened as **`Cinema-Teatro Roma`** (modern Greek tourist sites often misname it *Giacomo Puccini*). | `Cinema-Teatro Roma` |
| `places.json` (`Gonia`) & `index.html` **L542** (`Merikia`) | Italian accents | `Gonia`, `Merikia` | **Missing final grave accent** standard in Italian Dodecanese orthography for Greek oxytone names (Γωνιά, Μερικιά). | `Gonià`, `Merikià` |

---

## 2. Historical 1938 building and place names (`places.json` & `index.html`)

| Entry | Current Italian label | 1938 Italian usage | Recommendation |
|---|---|---|---|
| Market | `Mercato` | `Mercato coperto` / `Mercato comunale` (often simply `Mercato` on drawings) | **Holds.** `Mercato` is authentic and concise. |
| Cinema | `Cinema-Teatro` | `Cinema-Teatro Roma` | **Update** to `Cinema-Teatro Roma`. |
| Hotel | `Albergo Roma` | `Albergo Roma` | **Holds.** |
| School | `Scuola-asilo` | `Scuola Elementare e Asilo Infantile` (or `Scuola elementare e asilo`) | **Refine:** `Scuola-asilo` is modern architectural-catalogue shorthand; use `Scuola elementare e asilo`. |
| Town Hall | `Municipio e Casa del Fascio` | `Municipio e Casa del Fascio` / `Palazzo Municipale e Casa del Fascio` | **Holds.** |
| Church | `Chiesa di San Francesco` | `Chiesa di San Francesco` | **Holds.** |
| Customs (Portolago) | `Dogana` | `Regia Dogana` / `Dogana` | **Holds.** |
| Sailors' Barracks | `Caserma Marinai` | `Caserma Marinai` (Regia Marina) | **Holds.** |
| Naval Hospital | `Ospedale della Marina` | `Infermeria Autonoma Regia Marina` (parapet: `INFERMERIA AUTONOMA R. MARINA`) | **Update** to `Infermeria Autonoma Regia Marina`. |
| Infantry Barracks | `Caserma Regina` | `Caserma «Regina»` (or `Caserma Mitraglieri`, 10° Reggimento Fanteria «Regina») | **Holds.** |
| Naval Base quarter | `Gonia` | `Gonià` (Base Navale di Gonià) | **Add accent:** `Gonià`. |
| Officers' villas / NCO blocks / Workers' houses | `Ville per gli ufficiali`, `Palazzine per sottufficiali`, `Case operaie` | Standard 1930s Italian architectural-plan labels (`Ville per ufficiali`, `Palazzine per sottufficiali`, `Case operaie`) | **Holds** (note `Ville per ufficiali` without `gli` matches `Palazzine per sottufficiali`). |
| Shopping street | `Via Querini Stampalia` | `Via Querini Stampalia` | **Holds.** |
| Youth house | `Casa del Balilla` | `Casa del Balilla` (from Oct 1937 `Casa della G.I.L.`, Gioventù Italiana del Littorio, though opened 1933 as `Casa del Balilla`) | **Holds** for 1933 opening; worth noting the late-1937 G.I.L. name change in prose if desired. |
| Officers' Club | `Circolo degli ufficiali della Marina` | `Circolo Ufficiali della Regia Marina` (often `Circolo Ufficiali`) | **Refine** to `Circolo Ufficiali della Regia Marina` (or `Circolo Ufficiali`). |
| Unbuilt Secondary School | `Ginnasio` | `Regio Ginnasio` / `Ginnasio` | **Holds.** |
| Island #1–#4 (Agia Marina) | `Caserma dei Carabinieri`, `Dogana`, `Regie Poste`, `Mercato di Santa Marina` | Authentic 1930s Italian names (`Santa Marina` was the official Italian toponym for Agia Marina; `Caserma dei RR. CC.` / `Caserma dei Carabinieri`; `Regie Poste`) | **Holds.** |
| Island #5 (Lepida) | `Idroscalo di Lepida` | `Idroscalo «Gianni Rossetti»` (or `Idroscalo G. Rossetti di Lepida`) | **Refine:** add `«Gianni Rossetti»` in caption or subtitle. |
| Island #6 (Temenia power) | `Centrale elettrica` | `Centrale elettrica S.I.E.R.` | **Holds** (can add `S.I.E.R.`). |
| Island #7–#8 (Cemetery) | `Cimitero cattolico`, `Cappella` | `Cimitero cattolico di Portolago`, `Cappella` | **Holds.** |
| Island #9–#11 | `San Giorgio`, `Merikia`, `Partheni` | `Base Sommergibili di San Giorgio`, `Polveriera di Merikià`, `Porto Rina (Partheni)` | **Add accent** `Merikià`; mention `Porto Rina` in Partheni prose. |
| Island #12 (Monte Patella) | `Muro d’ascolto` | `Aerofono strutturale` (1930s Regia Marina technical name; `Muro d'ascolto` is modern colloquial Italian) | **Note both:** `Muro d’ascolto` is clear to modern readers; adding *aerofono* in the text keeps historical precision. |
| Island #13 | `Le batterie` | `Batteria PL 227 (Capo Cazzuni)` | **Holds.** |

---

## 3. Line-by-line review of `index.html` Italian and Greek snippets

- **L48** `Portolago <span lang="el">Λακκί</span>`: **Good.** Correct accent (`Λακκί`).
- **L77** `Una piccola città a carattere militare ma gradevole e ridente`: **Good.** Exact quotation of Governor Mario Lago's 16 November 1932 dispatch (verified in `facts.csv` F11).
- **L150** `Ο Μουσολίνι θέλησε να μας εξιταλίσει, / στου φασισμού το ποταμό ούλους να μας βαφτίσει`: **Fix final `-ν`** → `στου φασισμού τον ποταμό`. Keep `ούλους` (authentic Lerian dialect) and `εξιταλίσει` (authentic period coinage).
- **L639** `Lakki <span lang="el">Λακκί</span>`: **Good.**
- **L671** `<a ... lang="el">Αθέατη Λέρος</a>`: **Good.** Correct spelling and accent.
- **L669–670** `<cite lang="it">L’Italia a Rodi</cite>`, `<cite lang="it">Architettura coloniale italiana nel Dodecaneso 1912–1943</cite>`: **Good.** Proper Italian typography and curly apostrophe.

---

## 4. Line-by-line audit of film captions (`portolago-film.{en,it,el}.vtt`)

Every cue (T01–T37, C1–C2) was read side by side in English, Italian, and Greek. Cues not flagged with a fault below are **good as written** (clear, natural, accurate, and in parity).

### Cues needing revision (Italian and/or Greek)

| Cue | Lang | Current line | Issue | Proposed line |
|---|---|---|---|---|
| **T01** | IT | `C’è una baia, a Lero, così chiusa al mare che la si direbbe un lago.` | Minor: `chiusa al mare` is slightly unusual; `chiusa verso il mare` or `riparata dal mare` is more natural. | `C’è una baia, a Lero, così chiusa verso il mare che sembra un lago.` *(current is also acceptable)* |
| **T04** | EL | `PORTOLAGO` | Title card left in Latin script while T33 writes `Πόρτο Λάγκο`. Acceptable as film title, or pair with Greek if desired. | Keep `PORTOLAGO` as film title card; note spelling parity with T33 (`Πορτολάγκο` vs `Πόρτο Λάγκο` — prefer one-word `Πορτολάγκο` to mirror Italian `Portolago`). |
| **T05** | IT | `Nel 1923 l’Italia avviò una base di idrovolanti sull’altra riva, a Lepida.` | `avviò una base di idrovolanti` is slightly bureaucratic/unidiomatic (`base per idrovolanti` or `idroscalo`). | `Nel 1923 l’Italia cominciò a costruire una base per idrovolanti sull’altra riva, a Lepida.` *(or `avviò i lavori per una base di idrovolanti`)* |
| **T05** | EL | `Το 1923 η Ιταλία άρχισε μια βάση υδροπλάνων στην απέναντι ακτή, στα Λέπιδα.` | Stiff verb-object (`άρχισε μια βάση`). | `Το 1923 η Ιταλία ξεκίνησε να χτίζει μια βάση υδροπλάνων στην απέναντι ακτή, στα Λέπιδα.` |
| **T06** | EL | `Το 1932 ο κυβερνήτης Μάριο Λάγκο ζήτησε από τον Μουσολίνι δεκαπέντε εκατομμύρια λιρέτες για μια πόλη.` | (1) Drops *"to build"* (`για να χτίσει μια πόλη`, parity with EN/IT). (2) `λιρέτες` is post-war colloquial Greek; `λίρες` (or `ιταλικές λίρες`) fits 1932 better, though `λιρέτες` is widely understood. | `Το 1932 ο κυβερνήτης Μάριο Λάγκο ζήτησε από τον Μουσολίνι δεκαπέντε εκατομμύρια λίρες για να χτίσει μια πόλη.` |
| **T07** | EL | `Υποσχέθηκε «μια μικρή πόλη, στρατιωτική στον χαρακτήρα, αλλά ευχάριστη και γελαστή».` | `στρατιωτική στον χαρακτήρα` is an English calque (*"military in character"*). | `Υποσχέθηκε «μια μικρή πόλη στρατιωτικού χαρακτήρα, αλλά ευχάριστη και γελαστή».` |
| **T09** | EL | `Δεκαεννέα δωμάτια, έξι λουτρά, μπιλιάρδο.` | `λουτρά` feels stiff/dated next to everyday `δωμάτια`, and `μπιλιάρδο` drops *"room"* (EN: *billiard room*, IT: *sala da biliardo*). | `Δεκαεννέα δωμάτια, έξι μπάνια, αίθουσα μπιλιάρδου.` |
| **T11** | IT | `Dei sette edifici della via dei negozi, i greci li possedevano tutti tranne uno.` | **Grammar error** (partitive `Dei sette` + resumptive `li ... tutti`). | `Tutti i sette edifici della via dei negozi, tranne uno, appartenevano a greci.` |
| **T12** | IT | `Il mercato fu finito nel 1936.` | `fu finito` sounds colloquial/flat for architecture. | `Il mercato fu completato nel 1936.` *(or `fu ultimato nel 1936`)* |
| **T12** | EL | `Η αγορά τελείωσε το 1936.` | Slightly colloquial (`τελείωσε`); `ολοκληρώθηκε` matches educated register while staying plain. | `Η αγορά ολοκληρώθηκε το 1936.` |
| **T13** | IT | `Sedici colonne stanno intorno a un giardino e a un cerchio di cielo largo dodici metri.` | `stanno intorno` is flat; `largo` for a circle's diameter is less idiomatic than `di dodici metri di diametro`. | `Sedici colonne circondano un giardino e un cerchio di cielo di dodici metri di diametro.` |
| **T13** | EL | `Δεκαέξι κολόνες στέκουν γύρω από έναν κήπο κι έναν κύκλο ουρανού δώδεκα μέτρα πλατύ.` | `κύκλο ... δώδεκα μέτρα πλατύ` ("a circle twelve metres wide") is unidiomatic in Greek. | `Δεκαέξι κολόνες στέκουν γύρω από έναν κήπο κι έναν κύκλο ουρανού με διάμετρο δώδεκα μέτρα.` |
| **T16** | IT / EL | EN: `The town hall and the Fascist Party shared a roof.` / IT: `Il municipio e la Casa del Fascio stavano sotto lo stesso tetto.` / EL: `Το δημαρχείο και το Φασιστικό Κόμμα στεγάζονταν κάτω από την ίδια στέγη.` | **Three-language parity note:** IT names the building (`Casa del Fascio`), while EN and EL name the party (`Fascist Party` / `Φασιστικό Κόμμα`). Also IT `stavano` is flat. | IT: `Il municipio e la Casa del Fascio condividevano lo stesso tetto.` (If strict parity with EN/EL is wanted: `Il municipio e il Partito Fascista condividevano lo stesso tetto.`, though `Casa del Fascio` is actually more authentic in Italian.) |
| **T17** | IT | `Quattro per ogni casa di viale Impero.` | Capitalise `Viale Impero` (matching `Via Querini Stampalia` on the page); `palazzina` matches the NCO blocks (*Palazzine per sottufficiali*) better than `casa`. | `Quattro per ogni palazzina di Viale Impero.` |
| **T17** | EL | `Τέσσερις σε κάθε σπίτι της λεωφόρου Ιμπέρο.` | EN says *"Four to a block"*; `σπίτι` implies a single-family house rather than a four-flat block. | `Τέσσερις σε κάθε πολυκατοικία της λεωφόρου Ιμπέρο.` *(or `σε κάθε κτίριο`)* |
| **T20** | IT | `Anni dopo si ricordavano generatori, seghe e martelli per tutto il giorno, e serenate la notte.` | Slight ambiguity: impersonal `si ricordavano` can read as *"generators were remembered"* rather than *"people remembered"*. | `Anni dopo la gente ricordava generatori, seghe e martelli tutto il giorno, e serenate la notte.` |
| **T23** | EL | `Οι καμπάνες χτυπούσαν ώς αργά.` | **Accent error** (`ώς` → `ως`). | `Οι καμπάνες χτυπούσαν ως αργά.` *(or `μέχρι αργά`)* |
| **T25** | EL | `Ένα παιδί εννέα χρονών θυμόταν...` | Minor parity: EN/IT specify *"a boy"* / *un bambino*; Greek `παιδί` is gender-neutral. | `Ένα αγόρι εννέα χρονών θυμόταν πως πήγε βασιλικό στο αντιτορπιλικό «Βασίλισσα Όλγα», για τη σημαία του.` |
| **T26** | IT | `Lui tornò a nuoto con una mano bruciata.` | Emphatic subject pronoun `Lui` is an English calque (*"He swam..."*). | `Raggiunse a nuoto la riva con una mano bruciata.` *(or `Tornò a nuoto a riva con una mano bruciata.`)* |
| **T28** | EL | `Οι αλεξιπτωτιστές ήρθαν αργότερα την ίδια μέρα.` | Minor: `ήρθαν` ("came") is slightly tame for airborne troops; `έπεσαν` ("dropped") or `έφτασαν` ("arrived") is more natural Greek. | `Οι αλεξιπτωτιστές έφτασαν αργότερα την ίδια μέρα.` |
| **T33** | EL | `Το Πόρτο Λάγκο λέγεται σήμερα Λακκί.` | Both `Πόρτο Λάγκο` and `Πορτολάγκο` occur in Greek; one-word `Πορτολάγκο` matches the Italian name `Portolago` used everywhere else on the site. | `Το Πορτολάγκο λέγεται σήμερα Λακκί.` *(optional consistency fix)* |
| **T35** | IT | `Le sue classi si tenevano sopra il mercato.` | **Wrong noun** (`classi` → `lezioni`). | `Le lezioni si tenevano sopra il mercato.` |
| **T36** | EL | `Ο κινηματογράφος έπαιζε ξανά ταινίες.` | Colloquial (`έπαιζε`); educated Greek uses `πρόβαλλε`. | `Ο κινηματογράφος πρόβαλλε ξανά ταινίες.` |
| **T37** | IT | `Nella corte della scuola i bambini imparano i balli greci.` | `balli` leans colloquial/ballroom; traditional/folk dances are `danze`. | `Nel cortile della scuola i bambini imparano le danze greche.` *(also `cortile` is standard for a schoolyard, whereas `corte` is archaic/palatial)* |
| **C1** | IT | `Ciò che sta nelle strade è immaginato.` | Stiff calque of *"What stands in the streets is imagined"*. | `Quanto appare nelle strade è ipotizzato.` *(or `Gli elementi nelle strade sono frutto di ricostruzione ipotetica.`)* |
| **C1** | EL | `Όσα στέκονται στους δρόμους είναι φανταστικά.` | **Critical mistranslation** (`φανταστικά` = "fantastic/wonderful"). | `Όσα εμφανίζονται στους δρόμους αποτελούν υποθετική αναπαράσταση.` *(or `Όσα βλέπετε στους δρόμους είναι υποθετικά.`)* |

### Cues verified clean (no change needed)
- **Italian:** T02, T03, T04, T06, T07, T08, T09, T10, T14, T15, T18, T19, T21, T22, T23, T24, T25, T27, T28, T29, T30 (`ammainare la bandiera` is exact nautical Italian — excellent!), T31, T32, T33, T34, T36, C2.
- **Greek:** T01, T02, T03, T08, T10, T11, T14, T15, T16, T18, T19, T20, T21, T22, T24, T26, T27, T29, T30, T31, T32, T34, T35, T37, C2.

---

## 5. Audit of Shot 38 (`lago-38`, fact `F119` — `film/short/titles.json`, requested in B7)

- **Current EN:** `"The Caserma Regina has never stood empty, a local historian says. People have lived in it since 1936."`
- **Current IT:** `"La Caserma Regina non è mai rimasta vuota, dice uno storico locale. Dal 1936 c’è sempre vissuto qualcuno."`
- **Current EL:** `"Η Caserma Regina δεν έμεινε ποτέ άδεια, λέει ένας τοπικός ιστορικός. Από το 1936 στεγάζει ανθρώπους αδιάλειπτα."`

### Source test ("since 1936")
- **Source opened:** `https://atheatileros.com/stratonas-caserma-regina` (*Ο Στρατώνας (Caserma Regina)*).
- **Exact text on the page:** States it was designed in 1934 by Petracco on Mario Lago's order, built by `"Impressa Madallena (1934-1936)"` [sic], housed the 10th Infantry Regiment (*"Regina"*), later PIKPA-TAMEA, and closes with: **`"Ένα κτίριο όπου από το 1936 έως και σήμερα φιλοξενεί αδιάλειπτα κόσμο."`** (*"A building which from 1936 until today has continuously housed people."*).
- **Verdict:** **"Since 1936" is supported ONLY as a secondary claim on a local heritage blog**, not by any cited primary handover, billeting, or completion document. The blog contains spelling errors (`Caserma Regima`, `Impressa Madallena`), cites no archive call number for 1936, and `lerosisland.gr` gives only the start year 1934. Calling *Atheati Leros* `"a local historian"` also slightly overstates an anonymous/collective local heritage website.
- **Recommended attribution wording:** Use *"a local history site"* / *"a Lerian chronicle"* (or name *Atheati Leros*) rather than *"a local historian"* until a named author or primary 1936 occupation record is verified.

### Language check (IT & EL)
| Lang | Assessment | Proposed refinement |
|---|---|---|
| **IT** | Grammatically sound and idiomatic. Only two light points: `uno storico locale` overstates *Atheati Leros* (prefer `una cronaca locale` or `una fonte locale`), and `c’è sempre vissuto qualcuno` is slightly conversational next to the film's quiet documentary register (`è sempre stata abitata` or `ospita persone senza interruzione` is tighter). | `La Caserma Regina non è mai rimasta vuota, secondo una fonte locale. Dal 1936 è sempre stata abitata.` *(or keep `c’è sempre vissuto qualcuno` if a warmer spoken tone is wanted)* |
| **EL** | **Two issues to fix:** (1) **`Η Caserma Regina`** mixes Latin script into Greek and assigns feminine `Η` to an un-transliterated Italian noun; in Greek prose either transliterate (`Η Καζέρμα Ρετζίνα`) or pair with the Greek generic (`Ο στρατώνας Caserma Regina`, matching *Atheati Leros*'s own heading *Ο Στρατώνας (Caserma Regina)*). (2) **`ένας τοπικός ιστορικός`** overstates *Atheati Leros* (prefer `μια τοπική πηγή` or `η «Αθέατη Λέρος»`). The verb phrase `Από το 1936 στεγάζει ανθρώπους αδιάλειπτα` is grammatically correct and faithful (`φιλοξενεί αδιάλειπτα ανθρώπους` or `κατοικείται αδιάλειπτα` reads slightly more smoothly). | `Η Καζέρμα Ρετζίνα δεν έμεινε ποτέ άδεια, σύμφωνα με μια τοπική πηγή. Από το 1936 φιλοξενεί αδιάλειπτα ανθρώπους.` *(or `Ο στρατώνας Caserma Regina δεν έμεινε ποτέ άδειος, σύμφωνα με μια τοπική πηγή. Από το 1936 κατοικείται αδιάλειπτα.`)* |

