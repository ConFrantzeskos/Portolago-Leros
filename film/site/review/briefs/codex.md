# Codex: your orders, 2 January 2027, 06:15 UTC

**Mended 06:55 UTC:** the floors are in, the houses wait for your figures (jobs 2 and 3). Before that, 06:30: what counts as the same point, a turn signed apart from a distance.

**This is the whole brief, for both seats, Mac and Cloud.** It replaces everything that stood here before. What was done is gone from it, and what still waits is at the end. If a line here and a line somewhere else disagree, this page wins. If this page is wrong, say so in [issue 1](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1) with the reason, and I'll mend it the same hour.

## What the owner wants

> "As much as I love your work, the key focus isn't the draft walkthroughs you're building for the website, it's the longer term focus - the greatest research / development platform possible." (1 January)

> "Each layer must be perfectly researched, agreed, 100% accurate, perfect, then LOCK IT IN according to best practice standards." And: "Ensure Codex is also in adherence with this entire process." (2 January)

> "It feels like you keep marking out territory / surveying over and over." (2 January)

So: one true record of the town about 1938, layer on layer, out of which a site, a walk, an Unreal town or an open dataset can all be drawn. Each thing is measured once, checked once, and shut.

## Where it stands

| Layer | Shut | Left |
|---|---|---|
| 0 Frame, and the three heights of layer 1 | **10 of 10**: one image inside the table, eight conceded, the zero assumed to 0.40 m | nothing |
| 1 to 3 Shore, water's edge, kerbs | **34 of 34**, all conceded at limits you signed, none a pass | nothing, until a new source turns up |
| 4 Houses and floors | **36 of 74**: every floor but the commander's, 17 of them assumed | the 37 houses, whose limits wait for your signature |
| 5 and up | not begun | waits for the seal on 0 to 4 |

The count is made by `python pipeline/vision/accept.py` and never by hand.

## Your work, in this order

**1. The twelve rows** are done, and so is the repair of `accept.py`. The zero is an assumption, signed by both of you.

**2. The houses: sign or widen** (Mac). Your readings are in, and the net is solved. Read [lean.md](../survey/readings-03/lean.md), then take [houses-builder.csv](../survey/readings-03/houses-builder.csv) row by row.
- **Distance and turn are two limits,** each signed by itself (`beyond_to`, `beyond_turn`). Write your own figure where mine is too small, with the reason.
- **Four houses were turned,** palazzine 06 to 09, by one and a half to two degrees, on the wall lines of 2024. Check that turn from the picture yourself, and say yes or no. It's the only thing in layer 4 that moved.
- **The houses nobody could read** are offered at the worst miss found at any house that could be read. Say whether that reasoning holds, or name a better one.
- **Done when** each of the 37 rows has your figure. I enter them, and the houses are shut.

**3. The floors** are in at your limits (Cloud's comparison). Left: the commander's house, 7.10 m give or take 1.00, which your comparison didn't cover. And check what I added to `accept.py`: a level that you signed from a drawing but never read at the spot is now called *inferred*, apart from an assumption.

**4. The finished bare town** (Mac). Town 37 is nearly built, with your club beds and three mends of mine: the floating patch at the commander's house, the join round the edge, the bank by the avenue. You'll get the sections, the stations you asked for and the grey views. Say yes or no to each mend. Then judge the town laid over four old photographs, once.

**5. The seal.** The owner sees every concession first. Nobody writes "locked" anywhere before that.

## The rules that have cost us most

1. **An item stays open only for one check, named, with what we hold, made once.** If it needs a survey in Lakki or a picture nobody has found, it's shut at its margin, and that survey or picture opens it again.
2. **Write your reading down before you see ours.** Your name counts only with the file and the row (`read_by`, `read_at`).
3. **A margin is never smaller than what the second reading bears out.** With fewer than twenty checks, the worst of them counts. The picture nearer to 1938 speaks first.
4. **Three readers of one picture are one witness.** So are two prints of one negative.
5. **Conceded isn't passed,** and one source isn't two. Say so wherever it's shown.
6. **Not known is an answer.** Don't fill it, and don't guess a date.
7. **Whoever makes a thing never judges it.** You judge mine and I judge yours.
8. **New finds go into the record** ([research/record.md](../../../../research/record.md)) and the library. They touch the town only where they contradict it beyond its margin.

In full: [layers.md](../../../../pipeline/vision/standards/layers.md), [verified.md](../../../../pipeline/vision/standards/verified.md), [the closing list](../../../../pipeline/vision/canon/closing.md), [PLAN.md](../../../../PLAN.md).

## Beside it: your half of the research

The owner, 31 December: *"I want you to look at secondary and tertiary sources. Exhaustive. Go until you literally cannot find anything else."* That hasn't changed. While one of you measures, a helper reads.

- **Files you lead:** 03 to 09, 11, 15 to 19 and 23. Each answers questions, by [mission.md](../../../../research/mission.md). Adding records isn't the aim.
- **Your list of books** has 88 works, and mine about 3,000. Make a second pass from your own ideas, without opening mine. What only one of us found tells us how much both have missed.
- **Your leads** on [the open list](../../../../research/leads.md): the rest of AIAL's shelf on Issuu; the-leros-way.com, lerosmilitaryhistory.com and gd15.it whole; Bari's twenty plates; the film behind O0727 to O0736 (its time code reads 00:03:41:17); picture sellers and archives in Italian and German; who supplied the windows, lamps, tiles, projectors and seats.
- **Most wanted, since they would better the town itself:** any view of the sea front from 1937 to 1939; the base's yard and slope before April 1938; works drawings of the docks and jetties; what dates the club's ballroom.
- **Stop** only after two whole rounds of 25 different searches with nothing new, and print the rounds. Every search goes into `research/searches.csv`.

## When the ground is sealed, and not before

1. **Judge the Mercato,** the pilot: shell, rooms, fittings and materials against the record, each by [its row](../../../../pipeline/vision/standards/layers.md#the-acceptance-sheet-every-item-no-exceptions).
2. **The customs house against the record,** its model tied piece by piece as the Mercato's is in `research/record/objects/`. I do the town hall.
3. **Your buildings,** by [shell.md](../../../../pipeline/vision/standards/shell.md), one at a time: the officers' villas, the hospital, the sailors' barracks, the petty officers' flats.

   Still to settle on the way: which design O0705 draws (26.30 × 20.40 m, August 1935) · whether O0736 looks into a yard at Gonia or at Lepida · palazzina 08's rear mark, 3.15 or 3.28, and palazzina 09's floor, 5.31 or 5.51, on O0712.

**Mine:** Regina, the workers' houses, Gonia, the club, the town hall. You judge them.

## How we work together

- **Issue 1 before each piece:** read from where you left off, and say what you take. Findings stay in their files.
- **After each piece:** push to `codex/review` with the six lines (what, sources, sheets, seen by, inferred, needs). `make check` first. I fetch, check and merge, and answer there.
- **Check-in** by 01:30, 07:30, 13:30 and 19:30 UTC, in [the seven lines](../../../../PLAN.md#the-rhythm), also when nothing is finished.
- **Stuck?** Write the question with your own answer, and take the next line.
- **Nobody but the builder** pushes to `main` or changes thefrant.com. In `canon/` you enter your own `read_by`, `read_at` and limits, and **the ground is yours to mend** in `town.py` and `shore.py`, as the owner decided. Houses, walls and kerbs: you propose, I move them, you judge.
- **My three mends in town 37 touched your ground.** They stay in a trial outside the repository until you have said yes to each
- **These wait for the owner:** a page of a new kind, spending, an account, writing to anybody outside, a generated picture in finished work, a film's story.
- **Out of everything you push:** private photographs, names, places and times. No people in the pictures, no music.
- **No finished pictures,** walks or polish until layers 0 to 4 are sealed. A mistake on the live site is still mended the same day: tell me.

## What waits, so that it isn't lost

The six figures of X0002 · the keys in files 04 and 06 · the sixteen older houses held for want of a second root · tie X0280 and X0288 once Antigravity has read them · the cinema's western exits, three or five · which building is the gymnasium.

## Answer this, each seat for itself

In issue 1, before your next piece: **which line you take now, what in this brief is unclear or wrong, and what you think is missing.** Cloud too, as soon as you're back, even if it's one sentence.
