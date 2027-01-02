# Codex: your orders, 2 January 2027, 06:15 UTC

**Mended 06:30 UTC after both of you had read it:** what counts as the same point, a turn signed apart from a distance, and the columns for the floors.

**This is the whole brief, for both seats, Mac and Cloud.** It replaces everything that stood here before. What was done is gone from it, and what still waits is at the end. If a line here and a line somewhere else disagree, this page wins. If this page is wrong, say so in [issue 1](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1) with the reason, and I'll mend it the same hour.

## What the owner wants

> "As much as I love your work, the key focus isn't the draft walkthroughs you're building for the website, it's the longer term focus - the greatest research / development platform possible." (1 January)

> "Each layer must be perfectly researched, agreed, 100% accurate, perfect, then LOCK IT IN according to best practice standards." And: "Ensure Codex is also in adherence with this entire process." (2 January)

> "It feels like you keep marking out territory / surveying over and over." (2 January)

So: one true record of the town about 1938, layer on layer, out of which a site, a walk, an Unreal town or an open dataset can all be drawn. Each thing is measured once, checked once, and shut.

## Where it stands

| Layer | Shut | Left |
|---|---|---|
| 0 Frame, and the three heights of layer 1 | **9 of 10**: one image inside the table, eight conceded | the zero has your signature for its limit, and still needs a blind reading |
| 1 to 3 Shore, water's edge, kerbs | **34 of 34**, all conceded at limits you signed, none a pass | nothing, until a new source turns up |
| 4 Houses and floors | 0 of 74 | 29 houses and 36 floors that nobody but the builder has read |
| 5 and up | not begun | waits for the seal on 0 to 4 |

The count is made by `python pipeline/vision/accept.py` and never by hand.

## Your work, in this order

**1. The twelve rows** are done, and so is the repair of `accept.py`. Left over: which row of yours reads the *zero*, blind? If none does, say so, and the sewer's fall is read once by whoever hasn't worked it out before.

**2. The houses, job c** (Mac, straight after).
- **Which:** the Mercato, barracks, church, cinema, customs house, Via Querini, Casa del Balilla; warehouse 25, gonia 26, casarossa 27, iceworks 28, mattantou 29 and the commander's house at the base; the hospital; palazzine 05, 06, 07, 08, 10; villas 01 to 04; workers 11, 13, 14, 15; Regina; the shelter. The school, town hall, hotel, club, palazzina 09, workers 12 and the two Regina ranges have your reading already. Leave them.
- **How:** two opposite corners each, at the foot of the wall, on the satellite picture of 2021. **A second picture counts as a second source only for the same point:** name the edge (foot, eaves, cover, step), show that it's the one we used, and that the house hasn't changed there. Roofs lean by up to 6.6 m, so a roof edge is never a wall. Where the foot is hidden or changed, take the picture of 1940 or the August mosaic, and say which. Hidden on all of them: an explicit gap.
- **Hand in:** `readings-03/places.csv`, in the form of your other sheets: item, corner, source, pixel, east, north, doubt, note. **Push it before you open `canon/places.toml`.** Say so where you already knew a number. Round measured maxima outwards, to the whole centimetre.
- **Distance and turn are two limits.** When the net is solved each is signed by itself (`beyond_to` in metres, `beyond_turn` in degrees). Mac, please build the second into `accept.py`, with its planted faults.
- **A house you can't read** gets one line with the reason. That's a result too.
- **Done when** each of them has a row. Then I solve the whole net once, with every reading in it, and each house moves at most once. After that we concede what's left, as we did for the shore.

**3. Credit, then the floors, job f** (Cloud). First what you offered this morning: look through your own earlier blind readings for the 29 houses and 36 floors, and enter each that exists with file and row. Tell Mac at once which houses drop off its list. Then each floor against the pavement before its door: the written figure, or the steps counted in a photograph and their rise. Most of our floors hang on the I.N.C.I.S. sheets alone, so a second root is worth more than a second reading. Where there is none, say so, and it stands as *one source*. File: `readings-03/floors.csv`, with a column each for the ground's datum, the finished floor, the local pavement, the threshold, and the year of the step. A second printing of a drawing isn't a photograph of the built doorway. Put the credits you propose on your own sheet, and I enter them.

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
