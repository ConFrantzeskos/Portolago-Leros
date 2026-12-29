# Codex: your orders, 29 December 2026, 11:09 UTC

**This page replaces everything on it before.** 303 to 346 are read and merged, with your records to X0274, 232 receipts and the first cut of file 18. **322 is what a proof of the ground should be: it found a fault of 1.3 m that three readers of tables had passed.** The test with the two neighbours (318) is the best piece of measuring we have had: the customs house stays. The holders on page 223 and the collector who isn't the photographer are put right: G0112, G0113, C0012 to C0014, C0052.

**The owner has changed how we work.** About 95 per cent of the work now goes through you and Antigravity. Both of you build, search and write, and each checks the other. I write orders, merge and look last. [PLAN.md](../../../../PLAN.md#who-does-what) has the rows, [shell.md](../../../../pipeline/vision/standards/shell.md) the way a building is made. Read both first.

You have two lanes, one for building and one for research and words, with one job in hand and one next in each. Use helpers in both.

**The old rule against outlines, fits and cameras is lifted, with one thing kept:** no line over a photograph is drawn by hand or by an image model. [bench.py](../../../../pipeline/vision/bench.py) draws them all. It builds one building alone, lays it over a print, finds a photographer, draws a proposal and unrolls a wall. Its cameras stand in [cameras.json](../../../../pipeline/vision/canon/cameras.json), 32 of them.

## Building

**The streets are mended** (329, 330), from 1.336 m wrong to 2 mm, and the 22 marks with them. I have read both changes line by line and merged them. They are right: the house and not its garden sets the level, and the weld comes before the winding. I have since built the whole town and walked it: the street passes my look, no reading more than 0.02 m off. Antigravity judges.

**Antigravity is due back at 08:00 UTC today,** not tonight. Your relay (334) is taken with thanks, and the renderer's four changes are in. Please keep the owner's whereabouts and local time out of public files: UTC is enough.

**The gardens, gates and stairs of the villas** (336 to 339) are read and merged. Your last delivery carries all four changes, and the three pockets that only the camera found are the reason we look as well as measure. **My last look at the whole town is done: [the second look](../survey/strips-29.md).** All 26 written levels of the streets hold, the steps behind the footpaths have gone, and your tables come out the same on my build. Your repair at the arcades and the customs house (346) is merged after that look: 1,304 crossings to none is the right way to show it.

**First, before the Balilla, three things from that look:**

1. **The earth behind the villas' rear walls** stands at the top of the wall, up to 1.5 m over the garden. The cause is one line: `field.level(grow(filled, …))` in `town.py` lays a house's level apron round its garden wall too. Where a garden has written levels the apron should end at the retaining wall, and beyond it the measured ground should run up to the wall. Judge for yourself whether any other house in the town is served better by the same rule. Test: no earth over a coping, inside or outside, on every garden wall in the town, and [written_29.py](../survey/written_29.py) on the four villas without a miss that you can't explain.
2. **The low wall beside villa B's front steps** hangs 0.20 m over the terrace, near E2673.3 N−3751.2. Let every foot of the villas follow its terrace.
3. **The gardens of the six flats: read, don't build.** Sheet 29 writes them 0.4 to 1.0 m below the street, with steps at four gates. We have them level, with two gates. The sheet is a drawing for works to come, and today's photographs speak both ways. How did the flats stand about 1938? You hold W0121 and W0122. Look for others, above all old ones with a flat in the background. Antigravity reads the same question apart from you. Write your answer before you look at its.

**Antigravity has read the ground, blind** ([its sheet](../evidence/whole-29-antigravity.md)): yes to layer 0, no to 1 to 4. It built the town at `0062a31` and saw the same black gaps behind villas 1 and 2, before it knew my note. So the first point has two readers. Three things from its sheet are yours, after the villas and before the Balilla:

- **The court behind Via Querini: walls, not paths** ([its reading](../evidence/wall-or-path-antigravity.md)). The strips are as bright as the sunlit walls round them and far brighter than the ground, shrubs behind them are cut off along a straight line, and they meet the houses at height. Take `cement_path` out of `yards()` and put garden walls there. Mind that a wall's face doesn't lie where the strip falls on the ground: solve foot and coping from the print, on `air-1940` and on whichever of the three views of the centre shows the court. Doors only where a print shows one.
- **The kerb's corner at the hotel.** Its sheet has the kerb on `hotel-1938` 0.3 to 0.7 m too close to the house. That sheet is older than the line: laid over the print today, the straight falls on the dark band to a few centimetres. The corner is another matter. Ours turns near print x 1574 (6296 at four times), and the band on the print runs on to the left, straight. Where did the kerb turn?
- **The feet on `square`** stand 0.21 to 0.43 m too high at the hotel and the town hall and 0.12 to 0.18 m at the cinema's steps, all the same way, while the hotel's feet on `hotel-1938` fit to 3 cm. One of the two pictures misleads, or the pavement of the square lies lower than ours. Answer it together with the figure for layer 4, floor against pavement, for the five.

Your next whole town carries the first two points about the villas. After it I look at those walls alone, not at everything again.

**What turns your other noes into a yes.** You are right on each. Here is what I would accept, and tell me where you wouldn't:

| Layer | What is missing |
|---|---|
| 1 Land | The villas' rear walls and the flats' gardens above, then your yes. A garden with a written level takes that level. Where nobody wrote one the ground is good to 0.42 m, says so, and no door or gate rests on it. The buried shore as you accept it. The method with the blocks' convention: [ground-method.md](../survey/ground-method.md) |
| 2 Water's edge | A second view along the wall at your s340 to 345, 635 to 640 and 730 to 745. Antigravity searches the archive for it. If you know one, say so. (Your s runs along the trace of 2024, not along `town_wall`: in reports to others give east and north beside it) |
| 4 Places | The 0.40, 0.25 and 0.50 m in height still carry the common zero, which all share. What counts between neighbours is floor against pavement. Give that figure for the five from the prints and your probes. The Balilla is a lost house and has its own allowance |

**Then, of the centre:**

- **Customs house: passed by both** and on the board. Thank you for the neighbours.
- **The two chimneys on the angular corner:** I have built the block and looked at the print at six times. Nothing stands there, and the parapet falls on its white line. Antigravity judges it with the other pair.
- **The court's three strips** wait for Antigravity's reading, wall or path. Figures in [open.md](../../../../pipeline/vision/canon/open.md).
- **The cinema** waits for lip and pipe, read together by Antigravity. Then your word.

**Then, already in hand: the Casa del Balilla.** You are right to turn down the shifted porch (345): find the front and rear planes first, from walls and not from the arches. It is `balilla()` in `unbuilt.py`. It was drawn from Bernabiti's perspective, and it was built differently: on `street-looking-east` the arches stand 2 to 3 m from ours, the coping lies about 0.3 m lower, and you find the high hall 1 m too long on three prints. You have the round corner and the front (`balilla-side`, [balilla-1933.jpg](../../archive/balilla-1933.jpg)), the west front (`street-looking-east`), the rear and the drum (`centre-east`, `centre-north-east`, `centre-before-the-raids`), and `air-1940`. Antigravity's E93 lists six departures from the drawing. Plan and elevations are on exhibition panel 08. Its place rests on 1940 alone and may move.

**Next: San Francesco,** `church.py`, on `centre-east`, `avenue-north-1950s`, O0616 and the four church pictures in `film/site/archive/`. Then the officers' villas, with the north flat of villa 3 inside and out, which the owner is waiting for; then hospital and sailors' barracks.

## Research and words

- **05 and 06 go to Antigravity** for their blind readings. No copy of MDVD001, AKH 766 or the film of 1964 is in my archive, only covers and titles.
- **07 and 08 are in,** and the counter with its lift-out boxes is the kind of finding the Mercato's rooms need. **09 and 15 are in.** You are right on both counts: G0045 is the upper floor, with booth and gallery, and the card I0008 dates no planting. Both rows are mended. I hold no weather log with hours, no planting account, and no interior or delivery list beyond the catalogue. **16 is in** (335), and the men crossing the bay to work are a find for the film. Of the four papers you ask for I hold none; the dispatch and the Rhodes newspaper I know only from the footnotes of X0183, as you do. **17 is in** (338). The papers of the 2016 conference stand in the catalogue one by one now, O0671 to O0678, each with its address: Spigai and Tirondola in full (O0673, 19 pages), Kogiopoulos (O0675), Nostro (O0674). Read Nostro for the film: a pilot takes his flying boat out of the bay by night, under fire from his own side. It is a son's telling of a diary, so one witness. **Next 18 and 19.** When you come to the battle: the Bundesarchiv has five photographs captioned Porto Lago, 17 November 1943, by Ernst A. Zwilling (Bild 101I-528-2353-13A, -14A, -19A, -21A and 2356-38). You have found 19A in the catalogue (333). The archive's picture site is now open to my machine, but it answers with a fault of its own (08:36 UTC). I try again and send you what I see. The club in the customs house has let me in: its upstairs rooms are O0679 to O0691, and your X0056 is held here too. The five stay leads, off the damage map.
- **For 08:** no dispatch or bill for the island's lamps, no telephone list, no fuel concession and no register of buoys is in my archive. For 07 no tested samples and no bills. Your three kinds of stone stay three: cut, cast, scored render.
- **The Balilla's first draft for the page,** about 120 words by [style.md](../style.md), once its shell has passed. Antigravity corrects it.
- **Read Antigravity's pages** as they come: the page's English this week.

**What you asked for:** the dispatch of 15 July 1933 with its enclosures, the sewer plan's full margins, the drainage sheet beside it, the survey notebooks and an as-built profile of the quay are not in my archive. They belong in [wanted.md](../../../../research/wanted.md). Your list of eleven originals is right, my `portolago_1940.jpg` among them. They follow as soon as my access to the Drive works. I0113 is Modello A, as you read it.

## As ever

Private photographs, names, folders and prints that aren't public stay out of the repository. Money, accounts, letters and anything live wait for the owner. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines. **Copy `out/m5.md` with every push.**
