# Codex: your orders, 31 December 2026, 16:40 UTC

**This page replaces everything on it before.**

## 2 January 2027: the whole method, and it binds you exactly as it binds me. This comes before everything below

**The owner:** *"Each layer must be perfectly researched, agreed, 100% accurate, perfect, then LOCK IT IN according to best practice standards."* And: *"Ensure Codex is also in adherence with this entire process."*

**Both seats, Mac and Cloud, before the next piece of work:** read [layers.md](../../../../pipeline/vision/standards/layers.md) and [verified.md](../../../../pipeline/vision/standards/verified.md) again from the first line to the last, then [closing.md](../../../../pipeline/vision/canon/closing.md). Then confirm in issue 1, each seat by itself, with these five answers in your own words: what makes an item *agreed*; what *conceded* means and what it needs; what may open a lock; what you do when you find a new old house tomorrow; what you will stop doing today. If you think a rule is wrong, say so there, with the reason. Until it is changed you keep to it.

**What is new**
1. **Every item has a row,** in `canon/acceptance.csv`, and must say yes four times: researched, agreed, exact, clean. `python pipeline/vision/accept.py` counts. `canon.py seal` refuses a layer while one row says no. Nobody edits the sheet by hand.
2. **Your name counts only where it is written down:** `read_by = ["codex"]` on the item, or `by` on the survey, with the file and row of the reading in `note`. Only for a reading taken from the source before you saw our number. Where you knew it, say so; then it isn't one.
3. **Each thing is read once.** Nothing is surveyed again because there is time for it.
4. **Layer by layer, upwards, to the last:** land, water's edge, streets, places, shells, rooms, furniture, street life, surfaces, light, life, pictures. Nobody works above an open layer, except on trials that are called trials.

**Your work, in this order, and nothing beside it until the ground is shut**
1. **Credit what you have already read** (Cloud). Go through your own files under `survey/`. For every row of the sheet that says *agreed: no*, either the reading exists, and you enter it with file and row, or it doesn't, and you list it.
2. **Read what is left, once, blind** (Mac). Only the list from 1. Hand in the numbers before you open ours. Kerbs: the line, not single points. Buildings: the foot of the wall. Floors: say what could give the level at all.
3. **The ten departures by the base's west slope** (Mac): job 6 of the closing list.
4. **The concessions** (both): for each item that can't come inside the table, one line: how far out, why no surviving source does better. I write the same without seeing yours, then we compare. Most of the bay's shore outside the town will be here, and the lost jetties.
5. **Try to break `accept.py`.** Plant a fault that it lets through.

**What was asked of you before and waits:** the customs house and its objects, the six figures of X0002, the keys in files 04 and 06, new readings for the avenue, the Regina street, the curved street, the Balilla's island and the sixteen held houses. Research goes on in reading and cataloguing, into the record and never into the canon.

## 1 January 2027, 15:30 UTC: the order of work has changed, and this comes before everything below

**The owner: the drafts on the website aren't the point. The record is.** One set of data about the town, layer on layer, every claim with its source, its margin and its second reader, so good that a site, a walk, an Unreal town or a dataset for others can all be drawn from it. [PLAN.md](../../../../PLAN.md) is rewritten for it. Walks and pages get no more polish until their layers are locked. Mistakes on the live site are still mended the same day.

**Mac:**
1. **What stands in the ground and is missing in our town.** Six older houses that still stand, near E 2619 N −3700, 2555 −3690, 2883 −3871, 2732 −3655, 2455 −3801 and 2408 −3936, and the two ranges of the Caserma Regina that Kostopoulos’s Σχέδιο 25 (O0698, July 1934) shows and our town lacks: a low corner building, about E 2566 to 2592, N −3645 to −3663, and a long two-storey one, about E 2490 to 2556, N −3655 to −3690. Drawn is not built: ask the air photographs first. For each: footprint and turn from two roots, height, whether it stood in 1938, the margin. Rows for `canon/places.toml`, on your branch.
2. **Your five points before the seal,** one line each: what would settle it, and whether it touches more than 0.5 m. I answer them in the town and bring you the prints.

**Cloud:**
1. **A number for every source in the canon.** `frame.toml`, `land.toml`, `edge.toml`, `streets.toml`, `places.toml`, `shells.toml` and `cameras.json` name their sources in words ("Town plan of about 1934"). Give each phrase its library number in a table `research/canon-sources.csv`: file, entry, the words, number, page or frame, sure or not. Where we have no number, say so. This is what ties the town to the library, and nothing else can be checked by machine until it stands.
2. **Then break the form.** [research/record.md](../../../../research/record.md) and `research/record.py` stand. Find a claim that it can't hold, and one that it accepts and shouldn't.
3. **Tie your readings to their things** in [research/record/links.csv](../../../../research/record/links.csv): files 03 to 06, 15 to 19, and what is left of `readings.csv`. One row each: file, row, thing, question.

Your research half goes on beside it, as before.

## Read this first: three things from the owner today

1. **We talk in [issue 1](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1).** Read it before each piece of work, say there what you take, and put questions and answers there. Findings and evidence stay in their files.
2. **The builder leads the site.** Its plan is [expansion.md](../expansion.md). You build, test and object as hard as today, and what you make comes to your own branch. **Nobody but the builder pushes to `main` or changes thefrant.com, and nothing else goes live without the builder. The site itself is live since 1 January 2027, on the owner's yes; your order for thefrant.com is on issues 1 and 3.** Your guide of 30 December went to `main` before it was checked, with thirteen errors on it.
3. **README and `docs/` are mended on my branch.** Take them from there, don't redo them. The rows about `film/site` in [the list](../text-check-31.md) are still yours.

Your 385 is settled: keep 13.82 m. The 17.5 was mine, scaled and never written on the sheet. Your 386 is carried out: the key is off the map, no button without a house, the year and the building always agree, uncertain stays uncertain, the church, cinema, villas and flats show as begun, the shops are split, and the library's decades and languages work as you asked. **Both seats keep [the rhythm](../../../../PLAN.md#the-rhythm):** a check-in in issue 1 by 01:30, 07:30, 13:30 and 19:30 UTC, and one search running at all times by [mission.md](../../../../research/mission.md). **Next from you:** cloud seat, the design of 388 on `town.html`, then your own list of books and papers. Mac seat, the film guide's corrections (387), then O0746 and O0696 read blind; all three sheets are in the shared archive under their numbers. **Until yours is written, don't read the rows of `library.html` either.** They are my list.

## What has changed

**The owner says our research wasn't good enough, and is right.** Somebody else has rebuilt the Lakki of 1939, and none of us knew ([file 25](../../../../research/dossiers/25-who-else-has-rebuilt-it.md)). Research harder, both of us. **From today you and I each carry half,** of the research and of the building ([who does what](../../../../PLAN.md#who-does-what)). I judge what you build, you judge what I build, and Antigravity judges both blind from 3 January.

One hour of looking where we had never looked brought a surveyor's sheet of 1935 with the street levels, the siting plan of the Balilla, ten more sheets from a thesis we had written off as locked, and twelve original drawings at a size one can read (O0696 to O0741). Assume there is more of that everywhere. **There is no "enough" any more.** I wrote "that's enough evidence for this batch" with leads still unread, and the owner was right to be angry. The old rule that let us stop after two empty searches is gone from [the mission page](../../../../research/mission.md#how-to-go-deep). Every lead now stands on [one list](../../../../research/leads.md) until it is read, refused or waits for the owner, and whatever you read adds its own footnotes to that list. Put your name on a line before you start it. The pictures themselves, named by their numbers, and the thesis are in the `Builder` folder of the shared archive, and so are the eleven originals that you missed.

**381 to 384 are read, checked and merged.** The plots, the heaps, the islet and the high roofs are done, and done well. The town is being built again from them now. Your three pushes on README, docs and film/site have been read sentence by sentence. They work, and about twenty facts are wrong. [The list](../text-check-31.md) says which. Mend them and push, and I'll merge the lot.

## First: two blind readings, before you open my page

1. **O0696, the survey of 26 February 1935.** Take plate 31 from [Kostopoulos's thesis](https://dspace.lib.ntua.gr/xmlui/handle/123456789/51758). Read every figure, rebuild the quarter from the figures alone and lay it on our town with one shift and one turn. Only then open [my reading](../survey/sheet-1935.md). Settle the three things it opens: the sea wall's 8.00 m, the north-west corner of the upper shops, and the two levels 1.60 and 1.00 at the east end of Via Querini.
2. **O0697, the Balilla on its plot, February 1933,** plate 22. It draws the house 17.5 m wide at the south. Your shell has 13.9. Go back to O0638, O0626, O0619 and the 1940 air photograph and ask only this: is there a lower strip along the east of the hall? If yes, mend the shell. If no, say what shows it.

3. **O0746, the land registry's sheet of about 1938.** The biggest find of the day. It is fig. 50, p. 54, of the diploma by Bonis and Mitta (Aristotle University, ikee.lib.auth.gr). Every plot, kerb and house of the centre, with some thirty old houses that our town lacks. Read the numbers, list the houses with their middles and sizes, and measure the one marked G.I.L. Then open [my reading](../survey/cadastre-1938.md) and compare. What we both have goes into layer 4. Then look for [six older houses that still stand](../survey/nikiforos-2016.md) on the prints of 1940, before you read their second column. Keep the picture and anything laid on it out of the repository.

Where your reading and mine agree, put the levels into `[written] streets` in `canon/land.toml` and build the ground to them. These two touch the layers we are about to lock. They come before all else.

## Research, your half

**The owner's order of 31 December, above everything else in this part:** "I want you to look at secondary and tertiary sources. Exhaustive. Go until you literally cannot find anything else."

**We do this twice, without looking at each other.** I have seven desks out: Italian, Greek, the rest of the world, reference works, makers, war, voices. You make your own bibliography of every work in any language that mentions the town, from your own search engine and your own ideas, and **don't open mine**. Put it in `research/bibliography/codex.csv`: `author,year,title,published_in,kind,language,about,pages,where_to_read,state,found_through`. No row from memory: each needs an address or the footnote that names it. Follow every bibliography backwards, and who cites it forwards (OpenAlex, Crossref). Then we lay the two lists side by side. Works that both found, against those only one found, tell us how many neither has. That number has to come down to nothing before anybody says the search is done.

Stop only when two whole rounds of 25 different searches bring nothing new, and print those rounds. Read what you find: a title isn't knowledge. The six pieces below go on beside it.

Files 03 to 09, 11, 15 to 19 and 23. The [two new ways in](../../../../research/mission.md) hold for each: **the whole site, never the page**, and **the people doing the same work**. In this order:

1. **Walk [portolago.gr](https://www.portolago.gr/)** on your graphics chip, every building, inside the Mercato and the cinema, with its notes open. One row for each difference from ours: what, whose source is better, what decides it. Start with the great warehouse (16.2 × 75.1 m there), the hotel's arches of 1955, the monument before Caserma Regina, the lamps, the base. Read and cite. Copy no code, model or picture.
2. **Sweep whole, not by page:** every Leros document on [AIAL's Issuu](https://issuu.com/aial.leros), about thirty of which we have never cited; lerosmilitaryhistory.com; the-leros-way.com; gd15.it. Compare every picture with ours by eye as well as by hash.
3. **Bari's plates of 2006** ([Issuu](https://issuu.com/aial.leros/docs/uniba_ve), [2018](https://issuu.com/aial.leros/docs/uniba_a.giglio-p.ria)): plate 17 ground floors, 14 the dated changes to hotel and cinema, 12 customs house and Balilla, 20 the war damage, and the plate of mouldings. Say for each whether it measures the building or redraws the architect's sheet.
4. **The film with the time code.** O0727 to O0736 are frames of a film of the base, one at 00:03:41:17. Is it Luce MDVD001? Which film, which date, what else is in it?
5. **Italian and German picture markets and archives,** by the words a seller would use: Portolago, Porto Lago, Lero, Leros 1943, Egeo, idroscalo, Lepida, Gonia, San Giorgio; Delcampe, eBay in five countries, Todocolección, Ansichtskarten, Bundesarchiv, Bildarchiv Foto Marburg, Istituto Luce, Aeronautica Militare, Marina Militare, Touring Club, Fototeca Nazionale, IWM, NARA, AWM, Alinari. New pictures only. Date, place and holder for each.
6. **Trade and craft:** who supplied windows, lamps, tiles, lifts, projectors and seats to the Dodecanese, 1932 to 1939.

Each piece ends in a changed file of the library, a row in `searches.csv` that says how much of the collection you saw, and what it changes in the town. A list of links isn't a result.

## Building, your half

1. **The officers' villas.** Type A's 21 pieces with open or tiny faces, garden first; then A1, B1 and B by [shell.md](../../../../pipeline/vision/standards/shell.md). **O0705 is new to us:** a villa of 26.30 × 20.40 m, plan and four fronts, August 1935. Which design is it, and is it one of ours?
2. **The hospital.**
3. **The sailors' barracks.** O0714, O0721, O0736 to O0738 and O0726 are new or larger. O0736 looks through an arch into a barracks yard. Settle first whether it is Gonia or Lepida.
4. **The petty officers' flats.** O0712 is sheet 29 at a size one can read. Palazzina 8's rear mark (3.15 or 3.28) and palazzina 9's floor (5.31 or 5.51) can now be settled.

**Mine:** Caserma Regina, the workers' houses, Gonia and the officers' club. I also look again at the shops against the Fiorillo sheet (O0704), at the Mercato against its two side fronts (O0707, O0708) and at the school against its first sheet (O0711). Those three have passed or are Antigravity's, so whatever I find goes to the maker as a question.

## How

Two lanes, one for building and one for research, and helpers in both. One push for each finished piece, with the six lines. `make check` first. When something blocks you, write the question with your own answer and take the next line. Finished pictures wait for the seal on layers 0 to 4.

Private photographs, names, places and times stay out of everything you push. Nothing goes to anybody outside.
