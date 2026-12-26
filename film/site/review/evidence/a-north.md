# Evidence Dossier — `villa-03` ("A North", Officers' Villa Type A, Viale del Re): Domestic Fittings, Services, Hardware, and Occupants (1935–1939)

**Task:** B21 (`film/site/review/answers.md`, 26 Dec 2026)  
**Target building:** `villa-03` ("A North"), single-storey semi-detached two-flat officers' villa (*Tipo A*), Viale del Re, Portolago (Lakki), Leros — designed by Ing. Rodolfo Petracco for I.N.C.I.S. (*Istituto Nazionale per le Case degli Impiegati dello Stato*), built 1936–1939.  
**Date compiled:** 26 December 2026  

---

## Evidence Tier Key & Builder Action Summary

To prevent conflation between site-specific archival proof and contemporary Italian architectural standards, every claim below is tagged by evidence tier:

- **Tier 1 (Portolago / Leros attested):** Documented directly in Portolago plans, contracts, infrastructure records, or Leros archival literature.
- **Tier 2 (I.N.C.I.S. / Italian state housing, 1934–1939):** Documented in I.N.C.I.S. statutory regulations (`R.D. 1165/1938`) and Italian state/civilian housing specifications of 1934–1939.
- **Tier 3 (Italian maker catalogues & architectural standards, 1930–1939):** Documented directly in opened 1930–1939 Italian manufacturers' catalogues, company archives, and museum collections (grounded locally by the attested fact that most Portolago I.N.C.I.S. building materials were shipped from Italy).

### Critical Corrections & Action Table for `pipeline/vision/villas.py`

| Area | Current `villas.py` State | Evidence-Based Specification (1935–1939) | Tier |
| :--- | :--- | :--- | :--- |
| **Kitchen / Bath Splashbacks** | `kitchen()` (l. 780) builds a white glazed `"tiled"` wall (`Kitchen tile`) behind stove & sink. | **CONFLICT WITH CONTRACT:** The Portolago I.N.C.I.S. contract explicitly bans **majolica** (*maiolica* = glazed ceramic wall tiles), wallpaper, stucco, and varnish (`villas.py` ll. 5–7). Replace glazed tiles with a smooth washable oil-enamel or hydraulic-cement dado (*zoccolatura a smalto / cemento liscio*) or a plain cast-terrazzo/marble splashback slab (*alzatina*). | **Tier 1** |
| **Kitchen Stove & Flue** | Enamelled solid-fuel range + vertical stovepipe (ll. 781–791). | **Correct fuel & type** (no town gas on Leros). Solid-fuel *cucina economica* (masonry hearth with cast-iron plate & plaster hood *cappa*, or freestanding porcelain-enamelled cast-iron range such as Zoppas) burning wood, charcoal, or coal; add a masonry/plaster hood (*cappa*) over the cooking area. | **Tier 1 / 3** |
| **Kitchen Sink (*Acquaio*)** | Marble sink on two masonry piers + single brass wall tap (ll. 792–798). | **Authentic.** Cast terrazzo (*graniglia lavorata*), monolithic marble, or glazed fireclay basin on masonry piers with single cold-water wall bib-tap. | **Tier 1 / 2** |
| **Water Heater (*Scaldabagno*)** | Not modelled. | **No gas mains on Leros.** Either a copper wood/coal-fired gravity bath-heater (*scaldabagno a legna in rame*) vented to a flue in the bathroom, or a small wall-mounted electric storage heater (*scaldabagno elettrico*) fed by the S.I.E.R. Temenia station. | **Tier 1 / 3** |
| **Ice Box (*Ghiacciaia*)** | Not modelled. | **Strongly supported locally:** Gonià had an industrial ice works (`iceworks-28`) and Via Querini Stampalia had an *Acqua e ghiaccio* shop. Tenant-owned movable wooden ice chest (zinc-lined pine, c. 60–76 × 46–53 × 82–84 cm) — *not* an electric fridge. | **Tier 1 / 3** |
| **Electrical Switches, Sockets & Wiring** | Ceiling pendant lamp only; no switches/sockets/board. | Surface-mounted round rotary switches (*interruttori rotativi da parete*) in white porcelain or black/brown bakelite (e.g. **AVE**, Vestone); ungrounded 2-pin 10 A sockets; marble fuse board (*quadro di marmo*) with porcelain fuses near entry; either recessed *tubi Bergmann* conduits in plaster or surface twisted cloth-braided flex (*treccia*) on porcelain bobbins. | **Tier 3** |
| **Door & Window Hardware** | Basic door/window geometry; no catalogued handles/cremonesi. | **Olivari** 1930s Rationalist lever handles (catalogue models **223, 313, 317**; or Ponti 1936–37 Montecatini/E42 profile) in nickel/chrome-plated brass or anodised aluminium on slender backplates or roses; brass/nickel casement **cremonesi** with twin sliding rods and **martelline**; bit-key mortise locks or **Bonaiti** (1936) surface rim locks. | **Tier 3** |
| **Bathroom Fixtures** | Skirted enamelled tub (1.60 × 0.70 m) + single tap (ll. 803–809); no basin, bidet, WC, or cistern. | Add: (1) white ceramic wall-hung bracket basin (*lavabo su mensole*) or pedestal basin; (2) **bidet** (standard in 1930s Italian officers' flats); (3) floor-standing WC pan with **high-level wall cistern (*cassetta alta*) and pull-chain (*catenella*)**; (4) chrome/nickel brass cross-head taps (**Rubinetterie Stella** *Italica*/*Roma*/*Eccelsa*). Full sewerage attested on **I.N.C.I.S. Sheet 28**. | **Tier 1 / 3** |

### Chronological Exclusions (Do-Not-Use Anachronisms Verified from Opened Sources)

- **No glazed ceramic wall tiles (*maiolica*)** in kitchen or bath — explicitly barred by the Portolago I.N.C.I.S. specification (`villas.py` ll. 5–7, from Martinoli & Perotti pp. 234–237).
- **No town-gas (*gas di città*) cookers or gas geysers** — Leros had no municipal coal-gas distribution network.
- **No BTicino or Vimar electrical switches:** **A.L. Bassani** (founded Oct 1936, Milan) made garment accessories and small metal hardware until **1948**, when it became *Ticino Interruttori Elettrici* (first recessed switch series *Domino* in **1955**); **Vimar** was founded **1 May 1945** in Marostica.
- **No post-war sanitary brands:** **Ideal Standard** took that combined company name only in **1948** (in 1935–1939 the maker was **Società Nazionale dei Radiatori**, selling sanitary ware under the **Standard** mark); **Lavenite** (S.C.I. Laveno) sanitary ware is post-war (merged with Richard-Ginori in **1965**); **Pozzi-Ginori** dates from the **1975** merger.
- **No Bonaiti *Patent* internal mortise locks before 1940** (Bonaiti began industrial surface rim locks in **1936** and its first *Patent* lock in **1940**).
- **No grounded 3-pin Italian sockets or earth-leakage breakers (*salvavita*, 1965).**

---

## (a) Kitchens in State Housing (I.N.C.I.S. & Portolago, 1935–1939)

### 1. Statutory & Local Baseline (Tier 1 & Tier 2)

Under the Consolidated Law on Popular and Economic Housing — **Regio Decreto 28 aprile 1938, n. 1165** (documented in `film/site/review/evidence/dress.md`, §1) — I.N.C.I.S. delivered officers' flats **unfurnished**, equipped solely with fixed building services: masonry range/flue, plumbed sink, bathroom sanitary appliances, water supply, sewerage, and basic electrical wiring. All movable kitchen furniture (table, dresser/*credenza*, chairs, ice box, paraffin stove, cookware) was brought or bought by the officer's family.

Two Portolago-specific facts narrow the kitchen specification sharply:
1. **Material provenance & austerity clause (Tier 1):** The Greek and English architectural histories of Portolago's I.N.C.I.S. estates record that *"most materials came from Italy"* (*«τα περισσότερα υλικά έρχονται από την Ιταλία»* — Frantsesko DiPierro, `https://atheatileros.com/palatsina`; English version `https://the-leros-way.com/about_leros/the-palazzina-of-porto-lago-1936-1939/`). Simultaneously, the Portolago I.N.C.I.S. building contract cited in `pipeline/vision/villas.py` (lines 5–7, from Martinoli & Perotti 1999, pp. 234–237) specifies reinforced-concrete framing with stone infill in cement mortar, **cast terrazzo (*graniglia lavorata*)** for steps, thresholds, and sills, plain limewash indoors, and **no wallpaper, stucco, majolica (*maiolica*), or varnish**. In `villas.py` (line 780), the builder currently places a white glazed `"tiled"` wall (`Kitchen tile`) behind the cooker and sink — this directly contradicts the majolica ban and should be replaced by a smooth washable cement or oil-enamel dado (*zoccolatura lavabile*) with a plain cast-terrazzo or marble upstand (*alzatina*).
2. **Fuel & utility constraints on Leros (Tier 1):** Portolago had piped water, full reticulated sewerage (`officers-plan.jpg`, I.N.C.I.S. Sheet 28), an electrical grid supplied by the **S.I.E.R.** diesel station at Temenia (`dress.md`), and an industrial ice works at Gonià (`iceworks-28`) plus a retail **`Acqua e ghiaccio`** shop on Via Querini Stampalia (`dress.md`, `querini.jpg`). It had **no town-gas mains**. Electric cooking, exhibited as a futuristic showcase at the **IV Monza Triennale "Casa Elettrica" (1930)** (with an AEG four-ring electric cooker and Protos oven), was explicitly characterised in historical medical-ergonomic research on that exhibition as *"a showcase of objects unknown to the majority of Italians in 1930"* (*«una vetrina di oggetti sconosciuti alla maggioranza degli italiani del 1930»* — A. Colombo, A. Porro, A.F. Franchini, *"Ergonomia, igiene e razionalità: la 'casa elettrica' di Monza (1930)"*, *G Ital Med Lav Erg* 2013, 34:3 Suppl., p. 782, `https://www.edison.it/sites/default/files/ergonomia-igiene-razionalita-la-casa-elettrica.pdf`, copyright OPI-ME Pavia). On a diesel-powered Aegean island with high fuel-oil electricity costs, daily cooking in an I.N.C.I.S. officer's villa relied on solid fuel (charcoal, wood, or coal) supplemented in summer by portable paraffin (*petrolio*) or spirit burners.

### 2. The Cooking Range (*Cucina Economica / Focolare in Muratura*) and Hood (*Cappa*) (Tier 2 & Tier 3)

In Italian interwar state and middle-class flats without town gas, two closely related solid-fuel arrangements prevailed:
- **Built-in masonry range (*cucina economica in muratura*) with plastered flue hood (*cappa*):** A brick-and-plaster bench (~80–85 cm high, ~90–130 cm wide, ~55–65 cm deep) topped with a removable heavy cast-iron hotplate (*piastra in ghisa*) pierced with concentric reduction rings (*cerchi*) over one or two charcoal/wood fireboxes, cast-iron ash/fire doors, and a sheet-iron side baking oven, vented beneath an overhead plastered masonry hood (*cappa*) into the chimney flue.
- **Freestanding cast-iron *cucina economica* (1923–1939 industrial type):** Increasingly fitted in 1930s Italian flats and supplied by Italian foundries. A verified major interwar Italian manufacturer is **Ferdinando Zoppas** (Conegliano, Treviso, founded **1923**):
  - **Source:** Stefano Vigolo, *"The Rise of Zoppas Stoves in Conegliano, 1923"*, *Cultural Heritage Online* (26 Aug 2026), citing F. Zoppas, *Le cucine di Conegliano* (Treviso, 2001) and G.L. Fontana, *Il miracolo economico nel Nord-Est* (Marsilio, 2005), `https://culturalheritageonline.com/magazine/zoppas-conegliano-1923-stove-heritage/` (copyright OASIS Tech LLC / CHO).
  - **Verbatim detail (≤25 words):** *"enclosed cast-iron fireboxes with internal refractory brick baffles, integrated baking ovens, and coiled copper boilers... Finished in resilient porcelain enamel"*.
  - Between **1930 and 1950**, Zoppas stoves (typically white, cream, or mottled grey porcelain enamel over cast iron, standing on short cast legs with black cast-iron top plate, brass/nickel towel rail across the front, and black sheet-iron stovepipe *tubo da stufa* entering the wall flue at ~2.1–2.4 m) became a standard Italian domestic fixture. `villas.py`'s existing enamelled stove with stovepipe (lines 781–791) matches this freestanding 1930s *cucina economica* type well; adding a simple whitewashed masonry hood (*cappa*) above it — or modelling a built-in masonry base under an iron top plate — aligns it even more closely with I.N.C.I.S. landlord construction.

### 3. The Sink (*Acquaio*) (Tier 1 & Tier 2)

In Italian 1930s state and middle-class housing, the kitchen sink (*acquaio*) was a landlord fixture built directly into the kitchen wall on two short brick piers (*spalle in muratura*, ~78–80 cm high) leaving an open niche beneath for a bucket or coal scuttle:
- **Material:** Either a single-piece **cast terrazzo (*graniglia di cemento e marmo*)** trough — directly attested as the Portolago I.N.C.I.S. stone-composite material (`villas.py` l. 6) — a **monolithic white/veined marble (*marmo*)** basin with integral ribbed draining ledge (*scolapiatti*), or a white glazed **fireclay (*grès / fire-clay*)** sink (offered alongside porcelain sanitary ware by mainland Italian ceramic makers such as Richard-Ginori).
- **Plumbing:** One cold-water wall-mounted brass or nickel-plated bib-tap (*rubinetto a muro*) projecting above the basin, discharging through a lead S-trap (*sifone in piombo*) into the wall waste pipe connected to the I.N.C.I.S. villa sewer (`officers-plan.jpg`). Where a water heater served the bathroom on the opposite side of a wet wall, a second hot-water tap could be run, though in standard 1935–39 Italian flats a single cold tap at the kitchen *acquaio* was the norm (with hot kitchen water heated on the range or drawn from its internal *bollitore*).

### 4. The Water Heater (*Scaldabagno*) (Tier 1 & Tier 3)

Because Portolago had no coal-gas supply, domestic hot water for bathing was provided by one of two period-accurate systems:
1. **Wood/coal-fired copper bath-heater (*scaldabagno a legna in rame a caduta*):** The standard Italian non-gas domestic bath heater of the 1930s–1940s. A vertical cylindrical riveted/soldered copper tank sitting over a cast-iron or sheet-iron solid-fuel firebox, vented by a metal flue pipe into the chimney stack, feeding hot water by gravity (*a caduta*) into the bath and basin. Directly attested in the company memoir of Treviso plumbing workshop **Secco / Sile** (note: Sile itself began manufacturing heaters in **1945**, while Primo Secco worked as a domestic bathroom plumber in Treviso throughout the 1930s): *"Vendevamo gli scaldabagni a legna del tipo di rame a caduta"* (Sergio Secco, *La storia dell'industria Sile Caldaie S.p.A.*, p. 18, `https://www.heizersile.com/eng/pages/download_file.php?ida=99`, copyright Sile Caldaie S.p.A.).
2. **Wall-mounted electric storage water heater (*scaldabagno elettrico ad accumulo*):** Enamelled cylindrical sheet-steel tank (typically 50–80 litres for a family bath) with an internal immersion resistance coil. Electric domestic appliances were marketed in Italy from 1930 onward (e.g. Marelli / AEG / C.G.E., `edison.it` p. 782), and Portolago had S.I.E.R. mains power; however, on a small diesel-powered island grid, solid-fuel wood/charcoal heaters remained the lower-cost, higher-reliability default for a full bathtub.

### 5. The Ice Box (*Ghiacciaia Domestica*) (Tier 1 & Tier 3)

- **Portolago evidence (Tier 1):** The presence of the Gonià ice plant (`iceworks-28`) and the retail **`Acqua e ghiaccio`** storefront on Via Querini Stampalia (`dress.md`, `querini.jpg`) proves daily block-ice distribution in Portolago. By contrast, mechanical electric refrigerators (such as the General Motors *Frigidaire* exhibited at Monza in 1930, `edison.it` p. 782) were expensive imported luxuries rare even in Rome or Milan in 1935–1939.
- **Surviving Italian period specimens with dimensions & photographs (Tier 3):**
  1. **Italian *"Stella Polare"* Ice Box (distributed by Magazzini Faccenda, Verona, early 20th century, in domestic use through the 1930s):** Solid pine (*pino massello*) cabinet, sheet-metal lined interior, **76 cm wide × 53 cm deep × 82 cm high**, weight 60 kg. Verbatim description: *"Realizzato in pino massello, interno in metallo... etichetta del produttore Stella Polare e del distributore 'Magazzini Faccenda' Verona"*.  
     - **Page & photographs:** `https://www.intondo.com/it/products/157197/mobili/cassettiere/mobile-ghiacciaia-stella-polare-magazzini-faccenda-primi-900` (copyright intOndo s.r.l., Milan; 22 detail photos).
  2. **Central-European / Italian-market *"Prima Qualität" / Rudolf Ondráček* Ice Box (pine carcass finished in faux-oak graining, zinc-lined interior):** **57 cm wide × 46 cm deep × 83.5 cm high**; top hinged lid for large ice block, lower front food door with thick insulated rebate, internal zinc lining, bottom metal meltwater drain spout (*condotto... per lo scolo controllato dell'acqua di scioglimento*), and upper perforated ventilation grille.  
     - **Page & photographs:** `https://www.intondo.com/it/products/151734/mobili/banconi/ghiacciaia-di-rudolf-ondracek-primo-900` (copyright intOndo s.r.l., Milan).
- **Tenancy note:** Under `R.D. 1165/1938`, the *ghiacciaia* was movable tenant property placed in the kitchen or pantry niche (never a fixed I.N.C.I.S. appliance).

---

## (b) Light Switches, Sockets, and Wiring in New Houses of 1935

### 1. Recessed Conduits (*Tubi Bergmann*) vs Surface Braided Flex (*Treccia*) (Tier 3)

In Italian residential building practice of **1935–1939**, both wiring systems coexisted, and their boundary ran along building quality and wall construction:

- **Recessed *tubi Bergmann* (*impianto sottotraccia / incassato*):** Rigid insulating tubes of tarred/bituminised paper wrapped in thin lead-coated iron or brass sheet, laid in plastered masonry chases with round junction boxes (*scatole di derivazione*) and rubber-and-cotton-insulated copper conductors pulled inside. Documented directly in the Italian historical electrical collection **Museo Elettrico Virtuale "La Luce"** (Giardini Naxos, curated by master electrician Antonino Vadalà, citing material donated to/corresponded with the *Museo della Tecnica Elettrica, Università di Pavia* and *Archivio Storico Enel*): **Pannello n. 4** explicitly exhibits *"tubi per impianto incassato Bergman"*, and **Pannello n. 8** displays *"I primi impianti incassati"* (`https://www.museolaluce.com/museo-la-luce/`, copyright Nino Vadalà; photographs available on page). In newly built 1935–1938 middle-class and I.N.C.I.S. officers' dwellings — especially in reception rooms (*salotto*, *pranzo*) and bedrooms — recessed *tubi Bergmann* set into the plaster before limewashing were the cleaner modern specification.
- **Surface-mounted twisted cloth-braided flex (*cordoncino / treccia in cotone*) on porcelain insulators (*isolatori in porcellana*):** Two rubber-and-cotton-covered conductors twisted together and held ~1–2 cm off the plastered wall by small white glazed porcelain bobbins nailed or plugged into the masonry. Documented in **Museo La Luce** (historic external-wiring panel *"L'evoluzione dell'impianto esterno dal 900 al 1960"* and **Pannello n. 7** *"Serie porcellana; vari interruttori, prese, isolatori, valvole e morsettiere"*): *"i fili erano unipolari, poi c'è stato il cordoncino e infine la piattina degli anni '50"* (`https://www.museolaluce.com/museo-la-luce/`). Because Portolago's villas had thick **stone-infill masonry walls in cement mortar** (`villas.py` l. 6), chasing stone was labour-intensive; surface *treccia* on porcelain bobbins remained very common in service rooms (kitchen, bathroom, corridor) and in economy state builds, and was universal for ceiling pendant drops and bedside switch cords.
- **Crucial finding on switch mounting (1935–1939):** **Even where *tubi Bergmann* conduits ran inside the plaster, wall switches and sockets in 1935–1939 Italian housing were still overwhelmingly surface-mounted (*da parete*)**, seated on a round wooden or porcelain back-patress rather than recessed flush into rectangular wall boxes! This is confirmed directly by the official historical profile of **AVE S.p.A.** in the **Unioncamere Registro delle Imprese Storiche**: AVE did not complete the shift to flush recessed domestic switches (*da incasso e non più da parete*) until the **1950s–1960s** (`https://unioncamere.gov.it/imprese-storiche/ave-spa`).

### 2. Switches, Sockets, Bedside Cords, and Fuse Boards (1935–1939) (Tier 3)

1. **Rotary switches (*interruttori rotativi*) — porcelain-to-bakelite transition (1930–1939):**
   - **Verified 1935–1939 Italian manufacturer — AVE S.p.A. (*Anonima Vestonese Elettrotecnica*, Vestone, Brescia, founded 25 November 1904):**
     - **Source:** Unioncamere, *Registro Nazionale delle Imprese Storiche — AVE S.p.a.*, `https://unioncamere.gov.it/imprese-storiche/ave-spa` (public institutional register, Unioncamere Roma; includes historical gallery item *"La produzione di interruttori, 1920–1960"*).
     - **Verbatim evidence (≤25 words):** *"Fino al 1930 la produzione si concentrò sugli interruttori intagliati in legno... I decenni a cavallo delle guerre rappresentarono un periodo di crescita per... prodotti in bachelite."*
     - **Significance for 1935–1939:** Around 1930, Casimiro Bonomi introduced moulded phenolic resin (**bakelite / *bachelite***) to replace turned wood and fragile porcelain. By **1935–1939**, a brand-new Italian flat therefore featured **round surface-mounted rotary switches** (diameter ~50–60 mm, projection ~35–45 mm, with a central butterfly/wing knob turned clockwise 90° with a sharp snap) in **white glazed porcelain** (especially in damp/service spaces: kitchen, bath) or **glossy black/dark-brown moulded bakelite** (increasingly standard in living rooms and bedrooms), alongside early small lever/toggle (*a levetta*) switches.
2. **Bedside pear switches (*interruttori a peretta*):**
   - Turned hardwood or bakelite pear-shaped push-through/rotary switches suspended on braided cotton flex above the bed head — explicitly attested in both AVE's 1904–1930s line (*"perelle in legno"*, `unioncamere.gov.it/imprese-storiche/ave-spa`) and **Museo La Luce** (**Pannello n. 8**: *"i due interruttori in legno detti a peretta si usavano generalmente al centro sulla testata del letto"*, `https://www.museolaluce.com/museo-la-luce/`).
3. **Wall sockets (*prese di corrente*):**
   - Surface-mounted round white porcelain or black/brown bakelite **ungrounded 2-pin sockets** (2×4 mm round pins, 19 mm spacing, rated 6–10 A, no earth terminal), used sparingly (typically one in the living/dining room for the wireless/radio and one in the kitchen/hall for a flat-iron).
4. **Apartment distribution / fuse board (*quadro elettrico*):**
   - Mounted high on the entry hall wall near the supply entry: a **white/veined marble slab (*quadro di marmo*)** carrying surface-mounted **porcelain screw-in or bridge fuses (*fusibili di porcellana / valvole a tabacchiera*)** and a main bipolar knife or rotary isolator. Directly photographed and dated in **Museo La Luce** (*"QUADRO DI MARMO ANNI 30 — Fusibili di porcellana"*, Villa Dott. Romano, Taormina, `https://www.museolaluce.com/museo-la-luce/`).
5. **Other verified interwar Italian electrical makers (1935–1939):**
   - **Zeus / Officine Elettromeccaniche Rapizzi** (Parabiago — documented in `Museo La Luce`, **Pannello n. 2**, *"Antica casa di materiale elettrico civile"* and early Italian circuit-breaker maker).
   - **Società Ceramica Richard-Ginori** (Doccia/Milan — expanded industrial production of porcelain electrical insulators from 1896 onward, `https://it.wikipedia.org/wiki/Ginori_1735`).
6. **Chronological exclusions (verified directly):**
   - **BTicino:** Founded October **1936** in Milan by Arnaldo and Luigi Bassani as **A.L. Bassani** making *garment accessories and small mechanical hardware* (*"accessori di abbigliamento, poi minuterie meccaniche"*); moved to Varese and entered residential electrical switches only in **1948** (*Ticino Interruttori Elettrici*), launching its first recessed domestic switch series **Domino** in **1955** (`https://it.wikipedia.org/wiki/BTicino`, CC BY-SA 4.0).
   - **Vimar:** Founded **1 May 1945** in Marostica by Walter Viaro and Francesco Gusi — strictly post-war (`https://it.wikipedia.org/wiki/Vimar`, CC BY-SA 4.0).
7. **Portolago electrical supply context (Tier 1):**
   - Electricity in Portolago came from the **S.I.E.R.** diesel power station at Temenia (`dress.md`). In 1930s Italy, provincial domestic lighting grids commonly operated at **125–160 V AC** (e.g. 150–160 V attested in 1935–1940s Sicily in `Museo La Luce`) rather than unified 220 V; the exact domestic voltage of the S.I.E.R. Temenia low-tension feeders in Portolago has not been found in opened sources.

---

## (c) Door Handles, Window Catches, and Locks (1933–1938 Italian Makers' Catalogues)

Because Portolago's I.N.C.I.S. construction materials were imported from mainland Italy (`https://atheatileros.com/palatsina`), mainland Italian hardware catalogues of 1933–1938 provide direct, period-accurate specifications.

### 1. Door Lever Handles (*Maniglie*) — **Olivari** (Borgomanero, Novara, founded 1911) (Tier 3)

**Primary opened source:** Stefano Casciani, *L'architettura presa per mano. La maniglia moderna e la produzione Olivari* (Olivari historical monograph, pp. 1–20 opened verbatim), `https://www.olivari.it/wp-content/uploads/2017/08/architettura-presa-per-mano.pdf` (copyright Olivari B. S.p.A. / Stefano Casciani; richly illustrated with 1930s catalogue photographs and architectural drawings); corroborated by Olivari corporate history (`https://www.progettodesign-legnano.com/new/wp-content/uploads/2020/07/catalogo-olivari-2020.pdf`).

- **Standard 1930s Olivari catalogue models (everyday Rationalist / civil housing):**
  - **Models `223`, `313`, and `317`** (1930s Olivari production catalogues, Casciani pp. 14–19): plain, unadorned geometric lever handles (*maniglie a leva*) stamped/cast in **brass (*ottone*)**, finished in polished brass, **nickel-plate (*nichelato*)**, or **chrome-plate (*cromato*)**, mounted on an **8 mm square spindle (*perno quadro 8 mm*)** with either a narrow rectangular/oval **backplate (*placca*)** integrating handle and keyhole (*foro chiave normale*) or a separate circular rose (*rosetta*) and oval keyhole escutcheon (*bocchetta*).
- **Architect-designed Rationalist Olivari models (1932–1938):**
  - **Marcello Piacentini — Palazzo di Giustizia, Milan (1932–1938):** Monumental, squared Rationalist lever handles cast in **brass and bronze** (Casciani pp. 15–17).
  - **Gio Ponti — Palazzo Montecatini, Milan (1936) & E42 / EUR studies (1937):** Sleek, ergonomic levers curving subtly back toward the door stile to prevent catching sleeves, executed by Olivari in **brass, bronze, and anodised aluminium (*anticorodal*)** (Casciani pp. 17–19).
- **Autarchy material shift (1935–1939):** Following the League of Nations sanctions of November 1935 and Italy's *autarchia* directives restricting copper/brass alloys, Italian architectural hardware of 1936–1939 increasingly supplemented traditional nickel/chrome-plated brass with **anodised aluminium alloys (*anticorodal*)** and **black/brown bakelite (*bachelite*)** grips on brass/steel shanks. For an I.N.C.I.S. villa built 1936–1938, **nickel-plated or chrome-plated brass** (most resistant to Leros's salt air) or **anodised aluminium** levers of the plain **Olivari 223 / 313 / 317** geometric family are completely authentic.

### 2. Window Catches — *Cremonesi* and *Martelline* (Tier 3)

On Italian double-leaf wooden casement windows (*finestre a due battenti*) and balcony French doors (*porte-finestre*) of 1935–1939 — the exact joinery type shown in Petracco's 1935 elevation (`film/site/archive/villa.jpg`) — two linked Italian brass/nickel hardware fittings governed closure:
- ***Cremonese* (espagnolette box & twin sliding rods):** A surface-mounted rectangular gear-box mounted on the inner face of the meeting stile (~1.1–1.2 m above floor on French doors, mid-height on windows) whose 90° rotating handle drives two thin vertical flat or half-round rods (*aste*) up into the head keeper and down into the sill keeper. Standard Italian brass cremonese backplates measure roughly **150–165 mm high × 30–38 mm wide** (cf. traditional Olivari brass/chrome cremonese geometry, `https://www.manigliepertutti.com/prodotto/maniglia-per-finestra-cremonese-emilia-placca-mm-161x37x58h-cr-cromato-olivari/`), with a matching slender straight or slightly curved lever matching the room's door handles.
- ***Martellina* (window half-lever):** Used on single casements or transom lights (*vasistas*) where a full cremonese rod mechanism was unnecessary — a compact L-shaped brass/chromed lever mounted on a small oval or rectangular plate driving a 7 mm square spindle latch.

### 3. Door Locks (*Serrature*) (Tier 3)

Two verified Italian lockmakers were active during 1933–1938:
- **Giuseppe & F.lli Bonaiti (Calolziocorte, Lecco — workshop origins 1830):**
  - **Source:** Bonaiti Serrature official corporate history, `https://www.bonaiti.it/` (copyright Bonaiti Serrature S.p.A.).
  - **Verbatim evidence (≤25 words):** *"sino ad arrivare al 1936 a produrre industrialmente serrature da applicare esternamente sulle porte."* Timeline: **"1936: prima serratura; 1940: prima serratura patent."**
  - **Chronological precision:** In **1936–1939**, Bonaiti produced industrial **surface-mounted rim locks** (*serrature da applicare*); its standardised **Patent** internal-door mortise lock did not appear until **1940**. Internal wooden doors in 1936–1939 therefore used either traditional bit-key mortise locks (*serrature da infilare a chiave normale*) or surface-mounted rim locks (plus heavy cylinder/bit-key deadlocks on the main entrance door).
- **CISA (*Costruzioni Italiane Serrature e Affini*, Florence, founded 1926 by Luigi Bucci):**
  - **Source:** Ferramenta Paride technical brand profile, `https://www.ferramentaparide.it/treviso-ferramenta/treviso-ferramenta-per-porte-e-finestre/treviso-cerniere-a-molla-e-chiudiporta/treviso-chiudiporta-aereo-d5210-cisa-nero-a-pignone-e-cremagliera-con-arresto-cisa`.
  - **Verbatim evidence (≤25 words):** *"Il marchio CISA (Costruzioni Italiane Serrature e Affini) viene fondato a Firenze nel 1926 da Luigi Bucci... brevetto della prima serratura elettrocomandata"*.
  - Active throughout 1926–1939 for main-entry and gate locks.

*(Note: Digitised 1933–1938 trade catalogues of Pogliani, Ghizzoni, Viro, and Rondine with exact plate dimensions were not openly accessible online; see Section (f).)*

---

## (d) The Bathroom (1935–1939)

### 1. Portolago Site Evidence (Tier 1)

- **Full reticulated sewerage:** Direct inspection of **`film/site/archive/officers-plan.jpg`** (**I.N.C.I.S. Sheet 28**, *Gruppo Case Ufficiali — Recinzione e Fognatura*, Scala 1:200, GAK Leros, reproduced in Martinoli & Perotti 1999, p. 234) shows dedicated underground sewer mains (`Ø 0.30` m and `Ø 0.50` m) with masonry inspection pits (*Pozzetti d'ispezione*) serving all four villas on Viale del Re (`Tipo A1`, `Tipo B`, `Tipo B1`, and `Tipo A` = `villa-03`). This proves full flush-WC and piped bath/kitchen drainage from initial handover.
- **Bathroom layout:** Petracco's 1935 officer's villa drawing (`film/site/archive/villa.jpg`, Martinoli & Perotti p. 237) places a compact, windowed full bathroom off the bedroom corridor, separated from the kitchen and reception rooms.
- **Wall finish (Tier 1 contract rule):** Because the Portolago I.N.C.I.S. specification prohibits **majolica** (*maiolica* = glazed wall tiles), the bathroom walls were finished in plain limewash above a washable smooth cement or oil-enamel dado (*zoccolatura a smalto lavabile*, ~1.4–1.6 m high) over cement-tile (*marmette 20 × 20 cm*) flooring (`dress.md`).

### 2. Italian Sanitary Ware Makers & Catalogues (1930–1938) (Tier 3)

Four verified mainland Italian suppliers dominated 1935–1939 civil and state-housing bathrooms:

1. **Società Ceramica Richard-Ginori (Milan / Doccia, founded 1896):**
   - **Primary 1936 catalogue (opened listing):** *Apparecchi di porcellana opaca per impianti sanitari — Richard Ginori (Catalogo)* (Milan: Industrie Grafiche Pietro Vera, **1936**; 12 × 16 cm, 22 pp. + 8-page price list; Coenobium Libreria Antiquaria, Asti, Inventory `#44 n.6562`), `https://www.abebooks.com/Apparecchi-porcellana-opaca-impianti-sanitari-Richard/32144700137/bd` (includes cover photograph).
   - **Verbatim contents (≤25 words):** *"piccole illustrazioni di lavabi, piedistalli, vasi ad aspirazione, vasi comuni, cassette di scarico, orinatoi, bidet e accessori... sanitari in porcellana opaca."*
   - **Technical evolution (1930s):** Scholarly survey *"La modernizzazione degli apparecchi sanitari nell'Italia degli anni Trenta"* (`https://www.experiences.it/la-modernizzazione-degli-apparecchi-sanitari-nellitalia-degli-anni-trenta`, copyright Experiences.it) documents that Richard-Ginori moved from legged basins to **pedestal washbasins** in **1930** and introduced non-porous **vitreous china** into Italy in the early 1930s alongside traditional white glazed earthenware (*porcellana opaca* / *terraglia forte*).
2. **Società Nazionale dei Radiatori — Sanitary Brand *Standard* (Milan & Brescia):**
   - **Source 1 (corporate chronology):** Gianluigi Roncetti, *"Società Nazionale Radiatori (S.N./R.)"*, *Il Postalista*, `https://www.ilpostalista.it/perfin/perfin_396.htm` (copyright Il Postalista). Verbatim (≤25 words): *"Nel 1935 a Brescia viene inaugurato un secondo stabilimento per la fabbricazione dei sanitari in ceramica... Ideal per i radiatori... Standard per i sanitari."* Renamed *Ideal Standard* only in **1948**.
   - **Source 2 (primary 1930 catalogue):** *Apparecchi sanitari Standard. Società nazionale dei radiatori* (Milan: Officine G. Ricordi, **1930**; octavo portfolio, 16 b/w plates + *"uno schema di montaggio di una cassetta di scarico"* — mounting diagram for a flush cistern), Libreria Antiquaria Coenobium `#44 n.663`, `https://libreriaantiquariacoenobium.it/catalogo/apparecchi-sanitari-standard-societ-nazionale-dei-radiatori/`.
3. **Manifattura Ceramica Pozzi** (Gattinara; independent until the 1975 Pozzi-Ginori merger, `https://it.wikipedia.org/wiki/Ginori_1735`) & **Società Italiana Metallurgica e Smalteria Veneta** (Bassano del Grappa — **1932** chromed-steel bathroom brackets, showers, and sitz baths, `https://www.experiences.it/la-modernizzazione-degli-apparecchi-sanitari-nellitalia-degli-anni-trenta`).
4. **Late-1930s Rationalist sanitary redesigns (context):** By **1938**, **Gio Ponti** designed geometric sanitary ware for **OSVA / SVAO** and **Ettore Sottsass sr.** designed fireclay sanitary sets for **Società Anonima Materiali Refrattari** (`experiences.it`).

### 3. Fixture-by-Fixture Specification for `villa-03` (1935–1939)

| Fixture | Authentic 1935–1939 Specification | Supporting Source & Date |
| :--- | :--- | :--- |
| **Bathtub (*Vasca da bagno*)** | White **porcelain-enamelled cast iron (*ghisa smaltata*)**, ~1.50–1.70 × 0.70 m. Standard in 1930s Italy (`experiences.it`). Either **freestanding rolled-rim on four cast-iron feet** (standard economical installation, easier to plumb and ship to Leros) OR **built-in against the wall with a plain plastered/cement masonry apron (*vasca a incasso in muratura*)** (no majolica tiles!). `villas.py` currently builds a 1.60 × 0.70 m skirted enamelled tub. | `experiences.it` (1930s survey); `villas.py` ll. 803–809 |
| **Wash Basin (*Lavabo*)** | White *porcellana opaca* or *vitreous china* rectangular/D-front basin (~55–65 × 45 cm) with rear splash ledge and oval overflow, **wall-hung on two painted cast-iron or chromed-steel brackets (*mensole*)** (standard in I.N.C.I.S. flats; pedestal *piedistallo* available from Richard-Ginori 1930/1936 for higher-grade bourgeois flats). Exposed nickel/chrome brass bottle or S-trap beneath. | Richard-Ginori catalogue (**1936**, `abebooks.com`); Smalteria Veneta (**1932**, `experiences.it`) |
| **Bidet** | **Mandatory in an Italian officer's family bathroom of 1935–1939.** Floor-standing white *porcellana opaca* / *vitreous china* oval bidet (~55 × 35 cm), rim-flushed or central-jet, with twin hot/cold cross-head deck valves and pop-up/chain plug. Explicitly present in both the **1930 Casa Elettrica** bathroom and **Richard-Ginori's 1936 catalogue**. *(Currently missing from `villas.py`!)* | `edison.it` (**1930**, p. 781); Richard-Ginori (**1936**, `abebooks.com`) |
| **WC & Flush Cistern (*Vaso e cassetta alta*)** | Floor-standing white ceramic wash-down pan (*vaso comune*) or siphonic pan (*vaso ad aspirazione*) with hinged varnished/painted hardwood seat, connected to a **high-level wall-mounted cistern (*cassetta alta*)** (~2.0–2.2 m above floor) in painted cast iron or white ceramic via a vertical flush pipe (*tubo di cacciata*), operated by a **hanging pull-chain (*comando a catenella*)** with a white porcelain handle. High-level cisterns were the overwhelming standard in 1935–1939 Italian middle-class and I.N.C.I.S. flats (concealed in-wall cisterns were post-war; close-coupled suites were rare luxury items). *(Note: The exact pre-war vs post-war patent year of the pneumatic/siphonic CATIS push-button mechanism was not verifiable from an opened primary record; use a classic pull-chain high cistern for certainty.)* | Richard-Ginori (**1936**, `abebooks.com`); *Standard* Ricordi catalogue (**1930**, `libreriaantiquariacoenobium.it`) |
| **Taps & Shower (*Rubinetteria*)** | Heavy cast **brass**, **nickel-plated (*nichelato*)** or **chromium-plated (*cromato*)** (chrome plating adopted widely in Italy in the early 1930s, `experiences.it`), mechanical screw-down (*a vitone*) valves with **four-arm cross-head (*a croce*)** or star handles carrying white porcelain/enamel `C` (*Calda*) and `F` (*Fredda*) indices. Wall-mounted twin taps or exposed bath/shower diverter mixer with flexible metal hose and **porcelain hand-shower (*doccetta in porcellana*)**. **Verified 1922–1939 Italian maker:** **Rubinetterie Stella** (Cireggio, Lake Orta, founded 1882) — iconic screw-down series **`Italica` (1922)**, **`Roma` (1926)**, and **`Eccelsa` (1929)**, with bronze in-wall bodies and fine porcelain shower heads. | P.A. Franini, *Forbes Italia* (5 Nov 2025), `https://forbes.it/2025/11/05/dentro-distretto-rubinetteria-lago-orta/`; Rubinetterie Stella catalogue, `https://www.rubinetteriestella.it/sites/default/files/cataloghi/pdf/catalogoLD.pdf` (p. 19) |

---

## (e) Residents and Period Photographs of the Four Villas on Viale del Re

### 1. Named Residents (Name, Rank, Dates): **NOT FOUND**

No opened Italian or Greek archival, naval, or local-history source identifies by **name, rank, and occupancy dates** any individual officer or family who lived in `villa-03` ("A North", *Tipo A*) or in any of the other three I.N.C.I.S. villas (*Tipo A1*, *Tipo B*, *Tipo B1*) at the Viale del Re crossroads in Portolago between 1936 and 1943.

### 2. What *Is* Securely Attested About the Four Viale del Re Villas (Tier 1)

1. **Origin, architect, contractor, and handover dates (1932–1939):**
   - Governor **Mario Lago** first reported the shortage of housing for officers, NCOs, and public-works staff on Leros to the Italian Foreign Ministry in **1932**; after the **April 1933 Kos earthquake** (6.6 magnitude), the designs were revised in **1934** to comply with strict anti-seismic regulations (`https://atheatileros.com/palatsina`; English version `https://the-leros-way.com/about_leros/the-palazzina-of-porto-lago-1936-1939/`).
   - **Ing. Rodolfo Petracco** designed and built the four single-storey officers' villas on **Viale del Re** (*«Ο μηχανικός Rodolfo Petracco αναλαμβάνει να κατασκευάσει τις πρώτες τέσσερις μονώροφες βίλες στον κεντρικό δρόμο Viale del Re»*, `atheatileros.com/palatsina`), while **Armando Bernabiti** designed the six two-storey four-flat NCO blocks on Viale Impero.
   - General contractor: **`Vittorio Isolica di Rodi`** (as transcribed in `atheatileros.com/palatsina` and `the-leros-way.com`). Construction began in **1936**; the first buildings were handed over at the **end of 1936** during the visit of the new Governor (**Cesare Maria De Vecchi**), while completion of the wider I.N.C.I.S. estate stretched to **1939** because materials had to be imported from Italy and unloading building materials in Lakki's naval harbour was prohibited (`atheatileros.com/palatsina`).
2. **Who did *not* live on Viale del Re (important negative attribution):**
   - The **A.I.A.L.** (*Associazione Culturale Italo-Ellenica*, Leros) historical study *"L'edilizia militare a Leros"* (published in *Portolago e dintorni*, ETPbooks, 2022, `https://www.aial.gr/ledilizia-militare-a-leros/`) establishes that the **Commandant of the Fortress (*Comandante della piazzaforte*)** did **not** reside in the Viale del Re I.N.C.I.S. villas: his official residence (*Residenza del Comandante*) and the *Palazzina Comando* occupied two pre-existing neoclassical villas at the start of the Merikià road inside the **Gonià Naval Base**.
   - Likewise, the **Seaplane Base at Lepida** had its own separate officers' and families' pavilions around *Villa Tsigadà Pasha*, and the **San Giorgio Submarine Base** had its own waterfront *palazzina ufficiali* (recalled by submarine commander **Virgilio Spigai** in May 1940, quoted in `aial.gr/ledilizia-militare-a-leros/` from V. Spigai, *Lero. La battaglia per il Dodecaneso*, inEdibus, 2017).
   - Consequently, the four I.N.C.I.S. villas on Viale del Re housed **married mid-to-senior Regia Marina / garrison officers and civil state officials** allocated unfurnished family flats through I.N.C.I.S. tenancy rolls — not the island's senior naval commander.

### 3. Period Architectural Drawings & Photographs (Inventory of What Exists vs Missing)

- **Period interior photographs or family portraits taken in or before `villa-03` (1936–1943):** **NOT FOUND** in any opened online archive or local repository asset.
- **Period architectural drawings verified locally in `film/site/archive/`:**
  1. **`film/site/archive/officers-plan.jpg`** — Original **I.N.C.I.S. Sheet 28** (*I.N.C.I.S. — Portolago — Lero — Gruppo Case Ufficiali — Recinzione e Fognatura — Scala 1:200*), General State Archives (GAK), Leros; reproduced in Simona Martinoli & Eliana Perotti, *Architettura coloniale italiana nel Dodecaneso 1912–1943* (Turin: Fondazione Giovanni Agnelli, 1999), p. 234. Directly viewed: maps all four Viale del Re villas (*Tipo A1*, *Tipo B*, *Tipo B1*, *Tipo A* = `villa-03`), garden fences, and sewer runs.
  2. **`film/site/archive/villa.jpg`** — Petracco's **1935** plan and front elevation of a single-flat officer's villa with round corner room, GAK Leros; reproduced in Martinoli & Perotti (1999), p. 237. Directly viewed: labels `CUCINA`, `SALOTTO`, `PRANZO`, `LETTO`, and bath.
- **Note on other local archive images checked (and excluded as *not* Viale del Re):**
  - **`film/site/archive/aerial.jpg`** (c. 1940 aerial photograph from *L'Italia a Rodi*, Rome, 1946, p. 90; directly viewed): frames the Market, Cinema, Albergo Roma, Casa Littoria, Via Querini Stampalia, and Customs House, **stopping short of the four-villa Viale del Re crossroads** (off-frame to the lower right).
  - **`film/site/archive/lepida-officers.jpg`** (directly catalogued in `list.csv` l. 11): Florestano Di Fausto's **1923** officers' house design for **Lepida**, not Portolago's Viale del Re.
  - **`Martinoli & Perotti (1999), pp. 234–237`** (cited in `villas.py` ll. 5–7): reproduces archival drawings and photographs of the Viale del Re I.N.C.I.S. houses (Type A / A.1); its digitised PDF on `byterfly.eu` is network-blocked in this environment (logged below), so no additional plate captions beyond those in `film/site/archive/list.csv` and `villas.py` could be re-read.

### 4. Where We Looked (Negative-Result Audit)

- **Local repository:** `film/site/archive/list.csv`, `officers-plan.jpg`, `villa.jpg`, `aerial.jpg`, `film/site/review/evidence/dress.md`, `pipeline/vision/villas.py`.
- **Leros & Dodecanese historical sites:** `https://atheatileros.com/palatsina`, `https://the-leros-way.com/about_leros/the-palazzina-of-porto-lago-1936-1939/`, `https://www.aial.gr/ledilizia-militare-a-leros/`, `https://www.aial.gr/evoluzione-post-bellica-di-leros/`, `https://www.ocean4future.org/savetheocean/archives/61577`, `https://www.puntogrecia.gr/patrimonio-storico-e-architettonicoporto-lago-la-citta-di-stile-razionalista-del-mar-egeo/`.
- **Italian naval & colonial research queries:** USMM *Bollettino d'Archivio* (`marina.difesa.it`), *Annuario Ufficiale della Regia Marina* (1936–1939), Virgilio Spigai (*Lero*, 2017 via AIAL), Santoianni (*Il Razionalismo nelle colonie italiane 1928–1943*, `fedoa.unina.it`), targeted Italian/Greek web searches for `"Viale del Re"`, `"Case Ufficiali"`, `"alloggi ufficiali"`, `"Tipo A1"`, `"I.N.C.I.S."`, and `"Portolago"`.

### 5. Offline Archives Required to Recover Named Tenants

To establish named tenants of `villa-03` (1936–1943) without speculation, physical archival consultation is required in:
1. **GAK Dodecanese (Rhodes) & GAK Leros:** Italian *Governatorato delle Isole Italiane dell'Egeo* — *Ufficio Opere Pubbliche* and I.N.C.I.S. allotment/rent registers (*elenchi assegnatari alloggi I.N.C.I.S. Portolago*, 1936–1943) and Portolago municipal *anagrafe* (civil residence ledgers).
2. **Archivio Centrale dello Stato (ACS), Rome:** Fondo *I.N.C.I.S.* (Aegean Possessions building & tenancy files) and *Ministero della Marina*.
3. **Ufficio Storico della Marina Militare (USMM), Rome:** Printed *Annuario Ufficiale della Regia Marina* (1936, 1937, 1938, 1939) and *Comando Marina Lero* personnel rosters (*Fogli d'ordini*), which identify officers posted to Leros by rank and date (though street-level house assignments still require cross-checking against I.N.C.I.S. or municipal rolls).
4. **Archivio Storico Istituto Luce Cinecittà, Rome:** 1936–1939 photographic stills and newsreels of Portolago (Governor De Vecchi's late-1936 inspection tour and town-opening views).

---

## (f) Complete Opened-Source Index & Blocked / Unopened URL Log

### Opened Online & Local Sources Cited Above

1. **Casciani, Stefano**, *L'architettura presa per mano. La maniglia moderna e la produzione Olivari* (Borgomanero: Olivari B. S.p.A.), pp. 1–20 — `https://www.olivari.it/wp-content/uploads/2017/08/architettura-presa-per-mano.pdf` (copyright Olivari / Casciani).
2. **Experiences.it**, *"La modernizzazione degli apparecchi sanitari nell'Italia degli anni Trenta"* — `https://www.experiences.it/la-modernizzazione-degli-apparecchi-sanitari-nellitalia-degli-anni-trenta` (copyright Experiences.it).
3. **DiPierro, Frantsesko**, *"Τα Παλατσίνα του Porto Lago 1936-1939"*, *Αθέατη Λέρος* — `https://atheatileros.com/palatsina` (English translation: `https://the-leros-way.com/about_leros/the-palazzina-of-porto-lago-1936-1939/`).
4. **Roncetti, Gianluigi**, *"Società Nazionale Radiatori (S.N./R.)"*, *Il Postalista* — `https://www.ilpostalista.it/perfin/perfin_396.htm`.
5. **Società Nazionale dei Radiatori**, *Apparecchi sanitari Standard* (Milan: Officine G. Ricordi, 1930) — Coenobium Libreria Antiquaria catalogue entry `#44 n.663`, `https://libreriaantiquariacoenobium.it/catalogo/apparecchi-sanitari-standard-societ-nazionale-dei-radiatori/`.
6. **Società Ceramica Richard-Ginori**, *Apparecchi di porcellana opaca per impianti sanitari (Catalogo)* (Milan: Industrie Grafiche Pietro Vera, 1936) — Coenobium Libreria Antiquaria listing `#44 n.6562` on AbeBooks, `https://www.abebooks.com/Apparecchi-porcellana-opaca-impianti-sanitari-Richard/32144700137/bd`.
7. **Bonaiti Serrature S.p.A.**, Corporate history (1830 / 1936 / 1940) — `https://www.bonaiti.it/`.
8. **Vigolo, Stefano**, *"The Rise of Zoppas Stoves in Conegliano, 1923"*, *Cultural Heritage Online* (26 Aug 2026) — `https://culturalheritageonline.com/magazine/zoppas-conegliano-1923-stove-heritage/`.
9. **Unioncamere (Registro Imprese Storiche)**, *"AVE S.p.a."* (Vestone, founded 1904) — `https://unioncamere.gov.it/imprese-storiche/ave-spa`.
10. **Vadalà, Antonino**, *Museo Elettrico Virtuale "La Luce"* (Giardini Naxos) — `https://www.museolaluce.com/museo-la-luce/`.
11. **intOndo s.r.l.**, *"Mobile Ghiacciaia Stella Polare Magazzini Faccenda, primi '900"* — `https://www.intondo.com/it/products/157197/mobili/cassettiere/mobile-ghiacciaia-stella-polare-magazzini-faccenda-primi-900` (and *"Ghiacciaia di Rudolf Ondráček"*, `https://www.intondo.com/it/products/151734/mobili/banconi/ghiacciaia-di-rudolf-ondracek-primo-900`).
12. **Secco, Sergio**, *La storia dell'industria Sile Caldaie S.p.A.* (Treviso: Sile Caldaie) — `https://www.heizersile.com/eng/pages/download_file.php?ida=99`.
13. **Franini, Piera Anna**, *"Dentro il distretto della rubinetteria del Lago d'Orta"*, *Forbes Italia* (5 Nov 2025) — `https://forbes.it/2025/11/05/dentro-distretto-rubinetteria-lago-orta/`.
14. **A.I.A.L. (Associazione Culturale Italo-Ellenica, Leros)**, *"L'edilizia militare a Leros"* (from *Portolago e dintorni*, ETPbooks, 2022) — `https://www.aial.gr/ledilizia-militare-a-leros/`.
15. **Colombo, A., Porro, A., & Franchini, A.F.**, *"Ergonomia, igiene e razionalità: la 'casa elettrica' di Monza (1930)"*, *G Ital Med Lav Erg* 2013, 34:3 Suppl., pp. 780–783 — `https://www.edison.it/sites/default/files/ergonomia-igiene-razionalita-la-casa-elettrica.pdf`.
16. **Wikipedia (Italian, CC BY-SA 4.0):** `https://it.wikipedia.org/wiki/BTicino`, `https://it.wikipedia.org/wiki/Vimar`, `https://it.wikipedia.org/wiki/Ginori_1735`.
17. **Local repository archival sources directly inspected:** `film/site/archive/officers-plan.jpg` (I.N.C.I.S. Sheet 28), `film/site/archive/villa.jpg` (Petracco 1935), `film/site/archive/aerial.jpg` (c. 1940), `film/site/archive/list.csv`, `film/site/review/evidence/dress.md`, `pipeline/vision/villas.py`.

### Blocked / Unopened URLs & Archival Gaps

- `https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf` (Simona Martinoli & Eliana Perotti, *Architettura coloniale italiana nel Dodecaneso 1912–1943*, 1999) — **Blocked host** in this environment; plates referenced here were inspected directly from the local copies in `film/site/archive/`.
- `arxaiologikoktimatologio.gov.gr` and `academia.edu` — **Blocked hosts** in this environment.
- **Full 1933–1938 digitised trade catalogues of Pogliani, Ghizzoni, Viro, Rondine, and 1930s CEI / Colombo *Manuale dell'Ingegnere* wiring tables:** Not openly available as browsable full-text scans online; electrical and lock details above therefore rely exclusively on opened museum collections (`Museo La Luce`), corporate historical registers (`Unioncamere AVE`, `Bonaiti`, `Olivari`), and opened bibliographic catalogue descriptions.
- **CATIS exact interwar patent date:** Modern technical descriptions confirm the siphonic Venturi high-cistern principle, but no primary 1920s–1930s CATIS patent sheet was available online to confirm whether the pneumatic push-button variant predated 1939; pull-chain high cisterns are therefore recommended.
- **Portolago I.N.C.I.S. Viale del Re tenancy rolls (1936–1943):** Not digitised online; held offline in GAK Rhodes / GAK Leros, ACS Rome, and USMM Rome.
