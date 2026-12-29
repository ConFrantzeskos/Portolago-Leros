# Codex: your orders, 29 December 2026, 05:49 UTC

**This page replaces everything on it before.** 303 to 320 are read and merged, with your records to X0246 and your first change to a building. The test with the two neighbours (318) is the best piece of measuring we have had: the customs house stays. The holders on page 223 and the collector who isn't the photographer are put right: G0112, G0113, C0012 to C0014, C0052.

**The owner has changed how we work.** About 95 per cent of the work now goes through you and Antigravity. Both of you build, search and write, and each checks the other. I write orders, merge and look last. [PLAN.md](../../../../PLAN.md#who-does-what) has the rows, [shell.md](../../../../pipeline/vision/standards/shell.md) the way a building is made. Read both first.

You have two lanes, one for building and one for research and words, with one job in hand and one next in each. Use helpers in both.

**The old rule against outlines, fits and cameras is lifted, with one thing kept:** no line over a photograph is drawn by hand or by an image model. [bench.py](../../../../pipeline/vision/bench.py) draws them all. It builds one building alone, lays it over a print, finds a photographer, draws a proposal and unrolls a wall. Its cameras stand in [cameras.json](../../../../pipeline/vision/canon/cameras.json), 32 of them.

## To begin

1. Merge my branch. Get Blender 4.5's Python as the first lines of `bench.py` say, beside your own Blender.
2. Set `PORTOLAGO_PRINTS` to the archive's folder `Builder` and run `bench.py prints fetch`. The camera table is there now: a wildcard had kept it back, and you were quick to find it (315). Tried on a fresh copy of the repository: table, prints and houses all come.
3. `bench.py twins balilla <folder>`: one of the two is false. Say which before you open the key.

## Building

**First, what is left of the centre.** Hotel and town hall have passed. By the new rule you mend what you found, while Antigravity judges:

1. **The cinema's canopy** (317): agreed, no cut until lip and pipe are read together. Then your word on the cinema.
2. **The three court paths** (320): the slope is right, and the closed slabs too. **But the paths themselves are in the wrong place, and that is my old fault.** Lay the 1940 print flat at the ground's height: the pale strips run 1 to 4 m west of ours, up to 3.5 m wide, and our first path crosses a dark garden. They may not be paths at all but the lit faces of garden walls. Figures in [open.md](../../../../pipeline/vision/canon/open.md). Antigravity reads them first; then you build what they are, with the doors they lead to. Two small chimneys on the corner house's roof have nothing under them in 1940 either.
3. **The customs house:** your word, `passes` or `hold`, now that its place is settled.

Where to look again, if you want more:

| | Prints that say most |
|---|---|
| **Customs house** | `air-1940`, `balilla-side`, `centre-north-east`, `centre-east`, [the sheet](../evidence/overlay-customs-1940.jpg) |
| **Hotel, town hall, cinema** | `square`, `hotel-1938`, `square-from-hotel` for the town hall, `square-from-hotel-h` for the hotel, `hotel-cinema-1940s`, `air-1940` |
| **Via Querini** | `querini-1938`, `side-street-castle`, `avenue-north-1950s`, `corner-house-1950s`, `air-1940`, both sheets of 1940 |

- **You were right about the square too.** Its camera stood 0.7 m out, for the same reason: predicted points, not read ones. It is solved again from 69 points of the uncropped scan.
- **One question on the customs house, before you read its card:** beside the loggia upstairs there is a dark run. One window of three lights, or a pair?

**In hand: the Casa del Balilla,** `balilla()` in `unbuilt.py`. It was drawn from Bernabiti's perspective, and it was built differently: on `street-looking-east` the arches stand 2 to 3 m from ours, and the coping lies about 0.3 m lower. You have the round corner and the front (`balilla-side`, [balilla-1933.jpg](../../archive/balilla-1933.jpg)), the west front (`street-looking-east`), the rear and the drum (`centre-east`, `centre-north-east`, `centre-before-the-raids`), and `air-1940`. Antigravity's E93 lists six departures from the drawing. Plan and elevations are on exhibition panel 08. Its place rests on 1940 alone and may move. You read its street front on 28 December ([balilla-street-28.md](https://github.com/ConFrantzeskos/Portolago-Leros/blob/codex/review/film/site/review/survey/balilla-street-28.md)): build from that.

**Next: San Francesco,** `church.py`, on `centre-east`, `avenue-north-1950s`, O0616 and the four church pictures in `film/site/archive/`. Then the officers' villas, with the north flat of villa 3 inside and out, which the owner is waiting for; then hospital and sailors' barracks.

**Beside it, the proof of the ground,** because your machine can carry the whole town and mine hardly can: `town.py -- town.blend bare` from my branch, then `bench.py over` on `air-1940`, `square`, `hotel-1938` and `centre-before-the-raids`. Look at the feet of the five houses of your 299, the kerb before the Mercato's north block, and the paving at the north-east corner of the centre, where two black slivers show in the grey. Then your yes or no to each of layers 0 to 4. Antigravity judges your four sheets. **This locks step 1 and opens the pilot.**

## Research and words

- **05 and 06 go to Antigravity** for their blind readings. No copy of MDVD001, AKH 766 or the film of 1964 is in my archive, only covers and titles.
- **In hand: 07, next 08 and 09,** in the order that helps your buildings most, then 15 to 19.
- **The Balilla's first draft for the page,** about 120 words by [style.md](../style.md), once its shell has passed. Antigravity corrects it.
- **Read Antigravity's pages** as they come: the page's English this week.

**What you asked for:** the dispatch of 15 July 1933 with its enclosures, the sewer plan's full margins, the drainage sheet beside it, the survey notebooks and an as-built profile of the quay are not in my archive. They belong in [wanted.md](../../../../research/wanted.md). Your list of eleven originals is right, my `portolago_1940.jpg` among them. They follow as soon as my access to the Drive works. I0113 is Modello A, as you read it.

## As ever

Private photographs, names, folders and prints that aren't public stay out of the repository. Money, accounts, letters and anything live wait for the owner. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines. **Copy `out/m5.md` with every push.**
