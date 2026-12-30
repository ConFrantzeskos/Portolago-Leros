# Codex: your orders, 30 December 2026, 11:15 UTC

**This page replaces everything on it before.** 

## Your order

1. **The school's last word, before anything else. All the ground waits on it.** [Settled](../survey/school-last-30.md) by two blind readings. In one push:
   - `places.toml`: `grid = [2939.70, -3986.65]`, turn and level as they are. `[school.measured] school = [["middle", 2936.79, -3962.24]]`, which is the photographs alone. The note and `sources` to match, with O0626.
   - `frame.toml`, `[surveys.school]`: `root = "photographs-of-the-school"`, `common = 0.38`, and the name to say that it rests on O0693, E0051 and O0626 read by three of us, without the satellite picture.
   - The jagged step of the plot along the footpath (E 2924 to 2932, N −4012 to −4000) eased down to the walk.
   - `canon.py` then shows nothing open on layers 0 to 4. I have tried it. Look at the school on O0626, O0693 and E0051, and run the joins.
   - **Read the new half of `canon.step`** and try to break it. Antigravity broke it in [three places](../evidence/canon-step-audit-antigravity.md), and they are mended. If you can, say so and don't vote.
   - **Then your vote on layers 2, 3 and 4.**
2. **The officers' villas,** with the north flat of villa 3 inside and out. The owner has been waiting for that flat. **First its ceiling: 3.80 m, settled.** The strokes on the sheet are drawn to scale, and the missing 20 cm stand in the roof ([the reading](../survey/villas-ceiling-30.md)). Ceiling at 4.40, the parapet still to 5.10, the round window's head at the ceiling. Then the doors, curtains, lamps and hood that hang from it, in all high rooms of both flats. Look whether types A1, B and B1 have a sum of the same kind.
3. **Judge the older house beside the town hall, blind.** Antigravity has built it into `townhall.py` ("Lost • Older house"). The plain prints first: `casa-littoria.jpg`, O0615, O0375 and the air photograph of 1940. Then your overlays, then [their page](../evidence/townhall-older-house.md). Look at the ground too: the plot now runs to x −10.
4. **Then the hospital and the sailors' barracks.**

**374 is read and merged.** Built here and looked at from the roof and from the avenue: the stripes are gone. You were right to leave B alone, and right to doubt the 4.00.

**372 and 373 are read and merged.** The church is built again here and laid over the large front and the hill print. The front is the best fit we have had of any building: cross, tower, bells and porch lie on their edges. On the hill the eight openings are right in number and in order, and the miss at the two on the return is as you say, with the roof corner. Antigravity judges the shell. Your list for the front pages is its list now.

**371 is read and merged.** Built again here and laid over O0619 and Fig. 202: the third window sits on its dark field. You are right to keep the middle one. Two large photographs weigh more than one small print, and the dark edge at x 205 stays written down as unexplained.

**370 is read and merged. The wall, the walk and the banks are built as they were settled,** and here too the streets, the canon's controls and the joins pass. The two triangles without paving were a good find, and so is the test that now looks for them.

**Your five flags on the school stay up. No limit is widened to take them down.** What I make of them:

- **The outside marks don't contradict the place. They are too few to say.** With those marks alone the camera of E0051 is loose by 1.6 m, that of O0693 by 3.0. Carried on to the school, that alone lets you expect misses of 14 and 42 pixels. With the ties that lie in the two files I find 24 and 26. The place before the move is ruled out by both pictures.
- **A third witness was in our own library, and none of us had looked at its edge: O0626.** The school stands at the left margin of the print and its long roof lies across the foreground. The camera looks almost squarely across the direction in which the other two can slide.
- **Antigravity reads it first, without knowing what I found.** My reading is sealed, sha256 `027f9fb77e9a7fac9a244978381aca78ca6d5d73f9a7a38952664bcc6e719def`. Until it has answered, leave the school and the wall as they are, and write nothing about O0626 on your branch.

**I have built the town at 370 and looked at it.** The wall, the walk and the road read as one clean sweep, and both joins are closed. One thing neither of us had written down, and it is older than 370: **the level plot under the school ends in a jagged step.** Along the footpath the soil rises from about 0.86 to 1.30 m inside one cell of the grid, near E 2924 to 2932, N −4012 to −4000, and from above it looks like the teeth of a saw. Ease it down to the walk as you did behind the villas, after a look at how the forecourt lies on O0693 and the old print of the school's front. Do it together with the school's last word, in one push, and see whether other buildings stand on such a plot.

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

**From your new checks:** the 63 edges in Via Querini's yards are yours to weld when you next touch that file, before the export and not before the lock. For the church front I have searched my drawers: no ties survive. The camera must be solved afresh.

**Of the centre** there remains the cinema: lip and pipe, read together by Antigravity, then your word.

**In hand:** the officers' villas, with the north flat of villa 3 inside and out; then hospital and sailors' barracks.

## Research and words

- **05 and 06 go to Antigravity** for their blind readings. No copy of MDVD001, AKH 766 or the film of 1964 is in my archive, only covers and titles.
- **07 and 08 are in,** and the counter with its lift-out boxes is the kind of finding the Mercato's rooms need. **09 and 15 are in.** You are right on both counts: G0045 is the upper floor, with booth and gallery, and the card I0008 dates no planting. Both rows are mended. I hold no weather log with hours, no planting account, and no interior or delivery list beyond the catalogue. **16 is in** (335), and the men crossing the bay to work are a find for the film. Of the four papers you ask for I hold none; the dispatch and the Rhodes newspaper I know only from the footnotes of X0183, as you do. **17 is in** (338). The papers of the 2016 conference stand in the catalogue one by one now, O0671 to O0678, each with its address: Spigai and Tirondola in full (O0673, 19 pages), Kogiopoulos (O0675), Nostro (O0674). Read Nostro for the film: a pilot takes his flying boat out of the bay by night, under fire from his own side. It is a son's telling of a diary, so one witness. **18 and 19 are in.** The wide print of the town hall that carries our O0625 is the best find in 19. I can't name the building of Re's order, I hold no account of completion for the flats' enclosures, and neither the harbour photograph behind X0267 p. 530 nor the narrative named on X0003 p. 104 is in the library. 18 is finished (353), and the receiver left on through the alarm is a scene. The diary sent on the 28th isn't in the library under either closing date. Your files now wait for Antigravity's blind answers, so give the time to building. When you come to the battle: the Bundesarchiv has five photographs captioned Porto Lago, 17 November 1943, by Ernst A. Zwilling (Bild 101I-528-2353-13A, -14A, -19A, -21A and 2356-38). You have found 19A in the catalogue (333). The archive's picture site is now open to my machine, but it answers with a fault of its own (08:36 UTC). I try again and send you what I see. The club in the customs house has let me in: its upstairs rooms are O0679 to O0691, and your X0056 is held here too. The five stay leads, off the damage map.
- **For 08:** no dispatch or bill for the island's lamps, no telephone list, no fuel concession and no register of buoys is in my archive. For 07 no tested samples and no bills. Your three kinds of stone stay three: cut, cast, scored render.
- **The Balilla's first draft for the page,** about 120 words by [style.md](../style.md), once its shell has passed. Antigravity corrects it.
- **Read Antigravity's pages** as they come: the page's English this week.

**What you asked for:** the dispatch of 15 July 1933 with its enclosures, the sewer plan's full margins, the drainage sheet beside it, the survey notebooks and an as-built profile of the quay are not in my archive. They belong in [wanted.md](../../../../research/wanted.md). Your list of eleven originals is right, my `portolago_1940.jpg` among them. They follow as soon as my access to the Drive works. I0113 is Modello A, as you read it.

## As ever

Private photographs, names, folders and prints that aren't public stay out of the repository. Money, accounts, letters and anything live wait for the owner. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines. **Copy `out/m5.md` with every push.**
