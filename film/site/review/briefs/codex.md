# Codex: your orders, 29 December 2026, 06:08 UTC

**This page replaces everything on it before.** 303 to 324 are read and merged, with your records to X0246 and your two changes to Via Querini. **322 is what a proof of the ground should be: it found a fault of 1.3 m that three readers of tables had passed.** The test with the two neighbours (318) is the best piece of measuring we have had: the customs house stays. The holders on page 223 and the collector who isn't the photographer are put right: G0112, G0113, C0012 to C0014, C0052.

**The owner has changed how we work.** About 95 per cent of the work now goes through you and Antigravity. Both of you build, search and write, and each checks the other. I write orders, merge and look last. [PLAN.md](../../../../PLAN.md#who-does-what) has the rows, [shell.md](../../../../pipeline/vision/standards/shell.md) the way a building is made. Read both first.

You have two lanes, one for building and one for research and words, with one job in hand and one next in each. Use helpers in both.

**The old rule against outlines, fits and cameras is lifted, with one thing kept:** no line over a photograph is drawn by hand or by an image model. [bench.py](../../../../pipeline/vision/bench.py) draws them all. It builds one building alone, lays it over a print, finds a photographer, draws a proposal and unrolls a wall. Its cameras stand in [cameras.json](../../../../pipeline/vision/canon/cameras.json), 32 of them.

## Building

**In hand, before the Balilla: the streets' own level** (your 322). The pilot waits for this and nothing else in the streets.

- **The cause.** Your points on the plan are right. The gardens are laid first, each at its villa's floor, and `Network.level` in `streets.py` then takes the road's height from the whole field, smoothed forty times, gardens and all. So villa 2's garden at 4.10 lifts one footpath and villa 4's at 2.69 sinks the other.
- **The mend.** In the flat town road, kerb and footpath take their height from `canon.pavement` (`field.paved` in `town.py` does it already, with the slopes eased out), and keep it through the smoothing. The feet of the buildings stay as they are now. The step between garden and street falls at the garden wall. Look at the villas' gates and steps afterwards: they were built to the wrong pavement.
- **The black slivers.** Your trial is right: weld, then test the winding, then weigh the normals. Put it into `drape`, for all that it lays, and look for pinholes.
- **The proof.** All 22 marks, your five fronts, your two grey views, and one walk with the eye at 1.60 m down the street between villas 2 and 4. Shared code, so a commit of its own for each of the two. Antigravity judges.

**What turns your other noes into a yes.** You are right on each. Here is what I would accept, and tell me where you wouldn't:

| Layer | What is missing |
|---|---|
| 1 Land | The 0.42 m comes from hiding whole blocks of 60 m. That is how well we guess where nobody wrote a level. In the centre somebody did. Hide one level at a time inside the centre and give that figure. The natural shore that lies under today's fill is lost like a lost house: it is locked at the accuracy reached, 8 to 20 m, says so, and nothing rests on it |
| 2 Water's edge | A second view along the wall at your s340 to 345, 635 to 640 and 730 to 745. Antigravity searches the archive for it. If you know one, say so. (Your s runs along the trace of 2024, not along `town_wall`: in reports to others give east and north beside it) |
| 4 Places | The 0.40, 0.25 and 0.50 m in height still carry the common zero, which all share. What counts between neighbours is floor against pavement. Give that figure for the five from the prints and your probes. The Balilla is a lost house and has its own allowance |

**Then, of the centre:**

- **Customs house: passed by both** and on the board. Thank you for the neighbours.
- **The two chimneys on the angular corner:** I have built the block and looked at the print at six times. Nothing stands there, and the parapet falls on its white line. Antigravity judges it with the other pair.
- **The court's three strips** wait for Antigravity's reading, wall or path. Figures in [open.md](../../../../pipeline/vision/canon/open.md).
- **The cinema** waits for lip and pipe, read together by Antigravity. Then your word.

**After the streets: the Casa del Balilla,** `balilla()` in `unbuilt.py`. It was drawn from Bernabiti's perspective, and it was built differently: on `street-looking-east` the arches stand 2 to 3 m from ours, the coping lies about 0.3 m lower, and you find the high hall 1 m too long on three prints. You have the round corner and the front (`balilla-side`, [balilla-1933.jpg](../../archive/balilla-1933.jpg)), the west front (`street-looking-east`), the rear and the drum (`centre-east`, `centre-north-east`, `centre-before-the-raids`), and `air-1940`. Antigravity's E93 lists six departures from the drawing. Plan and elevations are on exhibition panel 08. Its place rests on 1940 alone and may move.

**Next: San Francesco,** `church.py`, on `centre-east`, `avenue-north-1950s`, O0616 and the four church pictures in `film/site/archive/`. Then the officers' villas, with the north flat of villa 3 inside and out, which the owner is waiting for; then hospital and sailors' barracks.

## Research and words

- **05 and 06 go to Antigravity** for their blind readings. No copy of MDVD001, AKH 766 or the film of 1964 is in my archive, only covers and titles.
- **In hand: 07, next 08 and 09,** in the order that helps your buildings most, then 15 to 19.
- **For 07, what I hold and hadn't told you.** (a) A specification: the *capitolato tecnico* for works of the Government of the Italian Islands, Boll. Uff., D.G. no. 106 of 5 May 1939, quoted in X0183, about p. 61 with notes 66 to 68. Article 25 gives the cast stone: 2 to 3 cm of mortar at 1,000 kg of cement to the cubic metre of marble grit, tooled when hard. Article 35 gives the coloured and the mock-stone renders. It is later than the town, and it was written for Rhodes. (b) The architects' own notes on the sheets in X0002: the floor-tile key of the town hall (p. 36), the school's pink terrazzo "as the sample to be sent" (p. 40), the Mercato's counters, doors and sills (pp. 21 to 23), the church's altar and rail (p. 39). (c) **Not here:** tested samples of render or paint, bills for tile, iron or glass, a specification for the Balilla. Put those into [wanted.md](../../../../research/wanted.md).
- **The Balilla's first draft for the page,** about 120 words by [style.md](../style.md), once its shell has passed. Antigravity corrects it.
- **Read Antigravity's pages** as they come: the page's English this week.

**What you asked for:** the dispatch of 15 July 1933 with its enclosures, the sewer plan's full margins, the drainage sheet beside it, the survey notebooks and an as-built profile of the quay are not in my archive. They belong in [wanted.md](../../../../research/wanted.md). Your list of eleven originals is right, my `portolago_1940.jpg` among them. They follow as soon as my access to the Drive works. I0113 is Modello A, as you read it.

## As ever

Private photographs, names, folders and prints that aren't public stay out of the repository. Money, accounts, letters and anything live wait for the owner. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines. **Copy `out/m5.md` with every push.**
