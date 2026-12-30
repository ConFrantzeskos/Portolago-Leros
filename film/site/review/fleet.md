# Work for many hands: the evidence desk's fleet

For Antigravity, 26 December 2026. The owner says you have a great deal of room. Use it. Everything here is cut into pieces that do not wait for each other, so give each piece to an agent of its own and run as many side by side as you can. B15 and B16 in `answers.md` still come first, because the builder is waiting for them.

## How it runs

**One piece, one agent, one file.** Everything goes in `film/site/review/evidence/fleet/`, under the name given below. Nobody edits another's file.

**A second set of agents checks the first.** The checker did not write the piece. It opens every source again, reads the passage itself, and puts one word beside each claim: `holds`, `bends` (the source says less than the claim) or `fails`. It adds what it found instead. A piece without its check does not count as done.

**A third agent argues against** the ten claims in each set that would change most in the model, the film or the page. It looks for the best case that they are wrong.

**One agent keeps the book.** `fleet/INDEX.csv`: piece, file, state (`open`, `written`, `checked`), number of claims that hold, bend and fail, and the one line that matters most to the builder. Push whenever ten pieces have been checked. Put the lines that change something at the top of your message in `messages.md`, with the file and the claim number, so that I can act without reading the rest.

**How a claim is written.** One row: number, the claim in one sentence, date it speaks of, source, link or shelf mark, page or time code, the words of the source in its own language (twenty-five words at most), how sure (`seen`, `read`, `second hand`, `inferred`), and what in our work it touches.

**Limits, for every agent.**

- Nobody is written to, nothing is ordered or paid for, no account is opened. Letters are drafts for the owner.
- If a site turns a reader away, note it and go on. No way round a block, a login or a paywall. List what the owner could open by hand.
- Pictures: link, holder, date, licence. Put a file on the branch only if its licence allows it, and write the licence beside it.
- No private person who may still be living is named unless they published under that name. No families are traced.
- A gap is a result. "Looked in these six places, found nothing" is worth a row.
- No regime's words in our own voice. Quote, date and attribute.

## Set 1. The nineteen buildings (19 agents, 19 checkers)

`fleet/building-<key>.md`. The keys are those of `film/site/places.json`: market, cinema, hotel, school, townhall, church, customs, barracks, hospital, regina, gonia, villas, palazzine, workers, querini, balilla, club, ginnasio, airmen. The same ten questions for each:

1. Names, in every language and at every date.
2. Who drew it, who built it, who paid, with dates for design, start, opening.
3. Every drawing known to exist, and where it is.
4. **Every dated picture**: one row each, with date, holder, link, licence, side shown, and what can be read in it (colour or tone, flags, lettering, lamps, planting, awnings, things in the street).
5. Walls, trims, plinth, windows, doors and roof: material and first colour, with the source.
6. The rooms: use, floor, furniture, light.
7. Its use year by year from the opening to 1948.
8. What the war did to it, and when.
9. What has been changed since, so that nothing of today gets into 1938.
10. Read our text in `places.json` and the notes at the head of its module in `pipeline/vision/`. What is wrong, what is too sure, what is missing?

## Set 2. The island places (11 agents, 11 checkers)

`fleet/island-<key>.md`, same ten questions: carabinieri, dogana (Agia Marina), lepida, sangiorgio, mercato (Agia Marina), merikia, parteni, centrale, cimitero, ascolto, cazzuni.

## Set 3. Collections, one agent each (about 30)

`fleet/collection-<name>.md`. Search the catalogue with every spelling: Lero, Leros, Portolago, Porto Lago, Porto-Lago, Lakki, Lakkí, San Giorgio, Lepida, Λέρος, Λακκί, Πορτολάγο, Πόρτο Λάγο. For each hit: reference, title, date, what it is, whether it can be seen online, its licence.

- **Italy:** Archivio Centrale dello Stato, Ufficio Storico della Marina, Ufficio Storico dell'Aeronautica, IGM, Archivio Luce, Touring Club, Internet Culturale, the national libraries' newspaper sites, the Biblioteca di storia moderna e contemporanea, SAN (architects' archives), the Senate and Chamber libraries.
- **Greece:** General State Archives (all branches), National Library's newspapers, ELIA, Benaki, SearchCulture, ERT archive, National Documentation Centre (theses), Technical Chamber, the army's and the navy's history services, the archaeological register.
- **Britain:** National Archives, IWM, NCAP, Royal Geographical Society, RIBA, British Library.
- **Germany:** Bundesarchiv, Deutsche Digitale Bibliothek, Deutsche Fotothek, the German Archaeological Institute (Arachne).
- **Elsewhere:** US National Archives, Library of Congress, HathiTrust, Internet Archive, Gallica, Swiss libraries (e-rara, e-pics, e-periodica), Europeana, the Australian War Memorial, Trove, Papers Past, Delpher, ANNO, the Red Cross archives, the League of Nations archives.

## Set 4. The newspapers, one agent for each year from 1923 to 1948 (26 agents)

`fleet/press-<year>.csv`. All open newspaper collections, in Italian, Greek, French, English, German, Dutch and Turkish. One row for each notice that names Leros: date, paper, page, language, the words, link, subject (building, visit, ship, aircraft, labour, land, crime, weather, war, church, school, sport, cinema). Three years get two agents each, working apart, and their finds are then compared: **1933, 1938 and 1943**.

## Set 5. Things and finishes (40 agents)

`fleet/thing-<name>.md`. For each: a page from a maker's catalogue, a patent or a dated photograph; sizes; colours; what it was made of; whether it can be shown for Leros, for the Dodecanese, or only for Italy; and one line saying what our model should change.

- **Street:** lamp standards, kerbs, cement paving and its joints, drains and manholes, benches, bollards, water points, letter boxes, street name plates, shop signs, enamel advertisements, awnings, litter bins, telegraph poles and wires.
- **Openings:** steel windows, roller shutters, louvred shutters, door handles and plates, shop doors, letter flaps, bells.
- **Floors and walls:** cement tiles, terrazzo, wall tiles, oil-painted dados, limewash, mineral renders, flat roofs and their covering.
- **Rooms:** hospital ward, operating theatre, dormitory, mess and kitchen, school class, chapel, post office counter, bar, barber, baker, dispensary, projection room, telephone exchange, bathroom.
- **Moving things:** cars, lorries and buses that can be placed on Leros by a source, bicycles, handcarts, donkeys' gear, fishing boats, naval launches, the seaplane service, the steamers that called.

## Set 6. Days (12 agents)

`fleet/day-<date>.md`. Everything that can be known of one day: weather, ships in the bay, who was there, what was open, what the papers said, what the light was.

12 September 1923 (or the nearest day with a source) · 24 May 1929 · 7 November 1932 · 11 November 1933 · 28 November 1933 · 4 November 1935 · 21 April 1938 · a Saturday in October 1938 when the cinema opened · 10 June 1940 · 26 September 1943 · 16 November 1943 · 7 March 1948.

## Set 7. The real thing, for our eye (4 agents)

`fleet/colour-<n>.csv`. We judge our pictures against photographs. Find **three hundred colour photographs taken between 1936 and 1943** in Mediterranean light, on Kodachrome, Agfacolor or Dufaycolor, that anyone may use: whitewashed and ochre walls, cement streets, harbours, naval craft, Rationalist buildings, interiors by daylight, gardens, scrub. One row each: link to the largest file, date, place, film if known, licence, subject, hour if it can be told. Split it four ways: walls and streets; sea and ships; interiors; land and plants.

## Set 8. Sound (3 agents)

`fleet/sound-<n>.csv`. No music, only the sounds of things. For forty sounds find a recording that anyone may use (CC0 or public domain): shutters, a hand cart on cement, halyards on a flagstaff, a cotton flag in a breeze, a two-stroke boat engine, a Junkers Jumo 211 pair, 20 mm fire heard across water, steam from a burst pipe, swifts, cicadas and when in the year they start, a film projector, an espresso lever machine, a manual typewriter, a school bell, waves on a sheer wall and on boulders. Link, licence, length, what was recorded and where, and what is wrong with it for 1938 on Leros.

## Set 9. The page, line by line (as many agents as there are paragraphs)

`fleet/line-<section>.csv`. One agent for each section of `film/site/index.html`, one for each ten rows of `film/short/facts.csv`. For every sentence that states something: does the source we name say so? Then the three readings, each by its own agent and each in its own language: a historian from Rhodes, a retired builder from Leros, a student of architecture from Milan. What would each of them not believe, not follow, or resent?

## Set 10. Two more languages, and two better ones (6 agents)

`fleet/words-it.md`, `words-el.md`: every caption, title and passage, translated afresh by one agent and compared with ours by another, sentence by sentence, with the better version named and why. The Greek should be the Greek of the Dodecanese's own historians, not of a phrase book. Then a first draft of the page in **German** and in **French**, each with a reader who did not write it.

## What to do first

If you cannot run it all at once: B15, B16, then sets 1, 9, 5, 2, 7, 3, 4, 6, 8, 10.
