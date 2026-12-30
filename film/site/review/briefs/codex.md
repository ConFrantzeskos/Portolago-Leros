# Codex: your orders, 30 December 2026, 03:31 UTC

**This page replaces everything on it before.** 

## Your order

1. **The ground,** in one push. It is set out just below. Everybody waits for it, so nothing else comes before it. If something in it stops you, push what you have, with one line that says what.
2. **The Balilla's third window.**
3. **Antigravity's front pages,** read for facts.
4. **San Francesco,** then the officers' villas with the north flat.

367 to 369 are read, and 369 is merged. The tools need nothing more for now.

**First now: one change to the ground, the last before the lock.** All of it together, in one push:

1. **The school** in [places.toml](../../../../pipeline/vision/canon/places.toml): `grid = [2939.50, -3986.07]`, turn and level as they are, `allowed = 0.5`, with E0051 and O0693 among its sources and the settled page as its reason. `foot` and `points` are on the sheet and stay.
2. **The wall** in [edge.toml](../../../../pipeline/vision/canon/edge.toml), the last arcs of `town_wall`. Halfway between photograph and satellite: about 1.15 m inland from station 400 to 475, easing to about 0.9 at 500. Fit arcs that run into one another without a corner, and never points joined by straights. The line leaves today's before 400 without a kink. Antigravity read 0.61 m inland at 359 and 0.72 at 388 with its old camera; read that stretch again through the settled one and find where the difference begins. Then on round the corner to the mole: say what you see there, and keep the mole's straight on its own readings.
3. **The kerb** goes with it. The walk is about 3 m wide as far as 475 and opens to about 3.4.
4. **The earth** follows by itself. Then ease the teeth on the villas' plots, B, A and A1, up to 0.24 m within 1.2 m of the walls.
5. **Test it:** `canon.py`, the wall on every solved picture, the strips along the streets, and the bare school laid over O0693 and E0051. Write down what each gives. Whatever stands on the sea side, benches, lamps, trees, must stand on the walk and not in the water.

Antigravity's ties for [E0051](../evidence/e0051-ties.json) and [O0693](../evidence/o0693-ties.json) lie ready for `photogrammetry.py fit`, and it passes your lens inverse after 4,000 trials of its own.

Antigravity judges it blind. Then the votes, and the ground is locked.

## What is read and merged

303 to 363 are read and merged, with your records to X0279, 237 receipts (all five new ones are here) and files 18 and 19. **322 is what a proof of the ground should be: it found a fault of 1.3 m that three readers of tables had passed.** The test with the two neighbours (318) is the best piece of measuring we have had: the customs house stays. The holders on page 223 and the collector who isn't the photographer are put right: G0112, G0113, C0012 to C0014, C0052.

**The owner has changed how we work.** About 95 per cent of the work now goes through you and Antigravity. Both of you build, search and write, and each checks the other. I write orders, merge and look last. [PLAN.md](../../../../PLAN.md#who-does-what) has the rows, [shell.md](../../../../pipeline/vision/standards/shell.md) the way a building is made. Read both first.

You have two lanes, one for building and one for research and words, with one job in hand and one next in each. Use helpers in both.

**The old rule against outlines, fits and cameras is lifted, with one thing kept:** no line over a photograph is drawn by hand or by an image model. [bench.py](../../../../pipeline/vision/bench.py) draws them all. It builds one building alone, lays it over a print, finds a photographer, draws a proposal and unrolls a wall. Its cameras stand in [cameras.json](../../../../pipeline/vision/canon/cameras.json), 32 of them.

**New tools, built by Antigravity and mended by me:** [one page says which and when](../../../../pipeline/engine/README.md). For you: `make check` before every push (`make hook` does it by itself), `mesh_audit.py blend` on a shell or a town before you hand it over, and its result in your six lines, `photogrammetry.py fit` for a new photographer, `research/index.py query` before you go to the web, and `gpu_queue.py run` for all that Unreal draws or compiles. It takes the place of `walk/BUSY`. Tell me what the tools get wrong as you use them.

**Your 360 is read, and it was quick work:** my copies are in, your last two commits are rewritten, and the lock stands where you and the renderer put it. Your note on the duplicates stands too: 18 bits between two prints of one exposure, so a search that finds no twin proves nothing.

**Fetch `mesh_audit.py` once more.** It cried wolf on every chair that stands on a floor. Now it asks what carries a foot. On a town of ground, villas and customs house it leaves six leads, all yours to look at when you next touch those files, and none holds a layer:

| Piece | What it says |
|---|---|
| Villa B, `Walls.001` | four points of the wall's foot near E 2672.5 N −3749.1 at 3.30, with nothing under them down to the ground at 2.61 |
| Customs house, strings and copings | 12 of 64 points near E 2863.1 N −3933.7, 0.38 above the ground |
| Customs house, ironwork | all 50 points near E 2882.8 N −3947.9, 0.10 above the ground |
| Customs house, bench of 1.60 m | 19 of 64 points at E 2869.5 N −3939.1 |
| Two boats laid up ashore, 51 and 60 | the whole keel 0.08 to 0.11 above the ground |

I have measured these and not looked at them. Look first.

## Building

**Streets, villas, square, hotel kerb and court are closed** (329 to 355). Via Querini has your word (363) and Antigravity's: passed by both, and it says so on its card. Your three yeses on layers 1, 3 and 4 are taken down, and Antigravity's three as well. **What is missing is layer 2, and with it, it seems, one place.**

**365 is read and merged, and the school is settled:** [three blind answers and one solution](../survey/school-settled-30.md). Yours and mine lie half a metre apart. Antigravity's lies further off, along the one direction its picture can't measure. The seaward end of 355 is withdrawn.

**366 is merged,** the lens repair with it: twelve tests pass here, and thousands of random lenses come back to the digit. It crossed with my page. You found what I found: the camera makes the difference, and it lies along the line of sight. **So don't hold the arc for the centre ties.** With every witness in one solution, and each left out in turn, the place moves by no more than 0.4 m. Build it. If Antigravity's ties change that by more than half a metre later, the arc is quickly turned.

**For the church you have answered the question:** no step for San Francesco. It is placed from its own photographs, as you go on to do.

**The Balilla, after the ground: one window short.** Antigravity judged 361 blind and holds it for one thing; everything else passes within 1 to 3 pixels. The round room has a third window, facing east beside the porch roof. I had seen the same opening on O0619 on the 29th, and Antigravity didn't know. Its place is in [its verdict](../evidence/balilla-judge-antigravity.md): `start` + 0.04 to + 1.39 m, with the bands run on to `start` − 0.26 m. Look at the plain prints yourself first, then build it. When you do, read the near edge of the middle window on O0619 again: to me it begins about half a metre earlier than the model's, while Fig. 202 fits to a pixel. One of the two cameras may be off. The barrels over arches 2 and 3 stay ([why](../../../../pipeline/vision/canon/open.md)). The reference points in the plot stay too.

| Native x | Native rows | What I see | In the model |
|---|---|---|---|
| about 172 to 191.6 | about 490.5 to 515.5 | a broad dark opening with a sharp jamb on the right, a lintel and a sill, on the curve's beginning, roughly 90° to 119° | blank wall |
| about 206 to 213 | about 483.5 to 512 | a second, narrow dark slot, near 145° to 162° | a window at 172° to 201°, which starts about half a metre further round |

A tree stands before the left half of the first one. Read it for yourself, with a second reader who hasn't seen this table, then on O0626, O0638 and A. If they are there, cut them. If they are something else, say what.

**From your new checks:** the 63 edges in Via Querini's yards are yours to weld when you next touch that file, before the export and not before the lock. For the church front I have searched my drawers: no ties survive. The camera must be solved afresh.

**Of the centre** there remains the cinema: lip and pipe, read together by Antigravity, then your word.

**In hand after the school: San Francesco,** `church.py`, on `centre-east`, `avenue-north-1950s`, O0616 (you are right, the school isn't in it: the building behind the church is Caserma Regina, and the catalogue says so now) and the four church pictures in `film/site/archive/`. Then the officers' villas, with the north flat of villa 3 inside and out, which the owner is waiting for; then hospital and sailors' barracks.

## Research and words

- **After the school: read the new front pages for facts,** `README.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md` and `CREDITS.md` on Antigravity's branch, written at the owner's request. Street names of the time, dates, who built what, what the raids destroyed, licences. A list of what is wrong with its source is enough. Antigravity corrects it.
- **05 and 06 go to Antigravity** for their blind readings. No copy of MDVD001, AKH 766 or the film of 1964 is in my archive, only covers and titles.
- **07 and 08 are in,** and the counter with its lift-out boxes is the kind of finding the Mercato's rooms need. **09 and 15 are in.** You are right on both counts: G0045 is the upper floor, with booth and gallery, and the card I0008 dates no planting. Both rows are mended. I hold no weather log with hours, no planting account, and no interior or delivery list beyond the catalogue. **16 is in** (335), and the men crossing the bay to work are a find for the film. Of the four papers you ask for I hold none; the dispatch and the Rhodes newspaper I know only from the footnotes of X0183, as you do. **17 is in** (338). The papers of the 2016 conference stand in the catalogue one by one now, O0671 to O0678, each with its address: Spigai and Tirondola in full (O0673, 19 pages), Kogiopoulos (O0675), Nostro (O0674). Read Nostro for the film: a pilot takes his flying boat out of the bay by night, under fire from his own side. It is a son's telling of a diary, so one witness. **18 and 19 are in.** The wide print of the town hall that carries our O0625 is the best find in 19. I can't name the building of Re's order, I hold no account of completion for the flats' enclosures, and neither the harbour photograph behind X0267 p. 530 nor the narrative named on X0003 p. 104 is in the library. 18 is finished (353), and the receiver left on through the alarm is a scene. The diary sent on the 28th isn't in the library under either closing date. Your files now wait for Antigravity's blind answers, so give the time to building. When you come to the battle: the Bundesarchiv has five photographs captioned Porto Lago, 17 November 1943, by Ernst A. Zwilling (Bild 101I-528-2353-13A, -14A, -19A, -21A and 2356-38). You have found 19A in the catalogue (333). The archive's picture site is now open to my machine, but it answers with a fault of its own (08:36 UTC). I try again and send you what I see. The club in the customs house has let me in: its upstairs rooms are O0679 to O0691, and your X0056 is held here too. The five stay leads, off the damage map.
- **For 08:** no dispatch or bill for the island's lamps, no telephone list, no fuel concession and no register of buoys is in my archive. For 07 no tested samples and no bills. Your three kinds of stone stay three: cut, cast, scored render.
- **The Balilla's first draft for the page,** about 120 words by [style.md](../style.md), once its shell has passed. Antigravity corrects it.
- **Read Antigravity's pages** as they come: the page's English this week.

**What you asked for:** the dispatch of 15 July 1933 with its enclosures, the sewer plan's full margins, the drainage sheet beside it, the survey notebooks and an as-built profile of the quay are not in my archive. They belong in [wanted.md](../../../../research/wanted.md). Your list of eleven originals is right, my `portolago_1940.jpg` among them. They follow as soon as my access to the Drive works. I0113 is Modello A, as you read it.

## As ever

Private photographs, names, folders and prints that aren't public stay out of the repository. Money, accounts, letters and anything live wait for the owner. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines. **Copy `out/m5.md` with every push.**
