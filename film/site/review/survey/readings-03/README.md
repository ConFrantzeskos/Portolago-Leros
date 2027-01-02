# Job 7: every item of the ground, read once by somebody who didn't make it

[37 positions and the commander’s level](houses-codex.md) · [Rules for searches and levels](searches-and-levels.md) · [Wall contacts](places.md) · [Floor evidence](floors.md) · [Sea datum](datum.md) · [Dock search](dock-works.md) · [The quay, heights and nine images](concessions-02-codex.md) · [Codex's decision on all 36 shore, wall, pier and street limits](concessions-signed-codex.md) · [Gonia](gonia.md) · [Eastern mole](horn.md) · [Street identifications](kerb-edges.md)

One pass, and then it's done. For each row the reader opens the raw source, measures, writes it down, and only then lets the machine compare. Our numbers aren't given here, and whoever reads doesn't look them up in `canon/` first.

**How a reading is written:** one line in a CSV in this folder: `item, source, what was read, east, north, second point east, second point north, height, doubt, how, when`. The doubt is the largest error the reader would bet nineteen to one against. Then the file and its row go into `read_at`, beside `read_by`, on the item in `canon/*.toml`. `accept.py write` does the rest.

**What already exists comes first.** A reading made blind in an earlier round counts. It only needs its file and row named. Nobody reads a thing twice.

## Codex reads, builder made

| | Items | Raw source | What to read |
|---|---|---|---|
| a | The 13 measured kerbs in the middle of the town | `film/site/archive/aerial.jpg` (1940); the satellite picture of 2024 for the ones that survive | four points on the outer edge of each, two at the ends of a straight |
| b | The turn of four houses (job 7b in [closing.md](../../../../../pipeline/vision/canon/closing.md)) | named there | the longest straight walls |
| c | The places of the houses where only the builder has read: barracks, church, cinema, customs, 26 to 29 at the base, hospital, the six palazzine, the four villas, the five workers' houses, Regina, Via Querini, Mercato | the satellite picture of 2024 at the foot of the wall for what stands, 1940 for what has changed since | two opposite corners each. Codex's own roof readings of 2021 count where they name the house |
| d | The seven jetties | the mosaic of August 1943 (sharp copy O0633), 1940, O0338 | root and head on the middle line, width |
| e | The thirteen stretches of shore | the chart of 1924, the mosaic, the American vertical of 27 November 1943 | three points each |
| f | The floors | the I.N.C.I.S. sheets for the houses; the street photographs for the square, Via Querini and the Mercato | the written figure, or the height against a named neighbour |
| g | The nine pictures and plans of the frame | six fresh points each that the builder's fit didn't use | how far they miss |

## The builder reads, Codex made

The officers' club has been solved by both. The sea wall, the naval quay, the two ranges of the Caserma Regina and the older houses of Codex: two ends of each long side, on the sources above. File: `builder.csv`.

## Afterwards

The builder solves the net once with everything in it and sets every building to the answer once. Then each of us writes the concessions alone: what can't be had, and why. Where the two lists agree, the item closes.

## How far a second reading confirms

Settled on 2 January, after [Codex's comparison](comparison.md) and [his check of the sea wall](confirmation.md):

1. **A margin is never smaller than what the second reading bears out:** the distance within which nineteen of twenty of its checks lie. With fewer than twenty checks it's the worst of them.
2. **Nothing is taken off for the reader's own unsteadiness.** The builder had proposed to divide by √2. Codex showed why not: nobody knows how the noise is shared, and a shift that both have in common doesn't show at all.
3. **Where a run was read on pictures of two dates, the one nearer to 1938 speaks.** The date decides that and never the size of a miss.
4. **A check is left out only if the reader had a different edge before him,** and that is written beside it. A big miss alone is no reason.
5. **Natural rock that nobody has built on is where it was.** For such a stretch a blind reading on today's picture speaks, if the same points and inlets can be told apart on both. The mosaic of 1943 then says how well that print was laid on the grid out there. Where anything was built since, the mosaic keeps the word. The builder settled this before receiving the figures. Codex had seen the differences by then. See the [four identifications and all nine comparisons](coast.md).
6. **At an open kerb end** keep the full miss and the distance beyond the end in [the return](kerb-ends.md). Use the component across the end tangent for the street check. This says nothing about where the kerb stops.
7. Small differences can't prove what both readings share. So what this gives is the smallest margin we may write, not the truth.

`accept.py` pairs [comparison.csv](comparison.csv) with the original readings. For 1940 kerbs it takes the [local street level](kerb-levels.csv), with the [edge identifications](kerb-edges.md) recorded on both sheets. For the two walls it's written in `canon/edge.toml` as `confirmed_to`.

**First comparison, before the street levels were applied.** the sea wall goes from 0.50 to 1.38 m and loses its pass, the naval quay from 1.00 to 1.33, and seven of nine kerbs fall back. Both walls go by the picture of 2021, because rule 3 holds even where it hurts: the builder had taken 2024 at first, and Codex put it right. Two kerbs are left, before the upper and the lower shops of Via Querini. Codex holds both: the camera of 1940 was fitted on corners of those very shops, so marks picked through it can't vouch for half a metre.

**At street height** the island and north side street take the place of the shops inside half a metre. Both remain held. The shop limits are 1.01 and 0.93 m after the height test. All 13 streets have a recorded decision.

## Two questions of rule, not yet decided

1. **A thing that only one source ever showed.** The floors of ten houses are written on one sheet by their architects, and three lost jetties are in one picture each. By the letter they can never pass, however well they're read. The builder's answer: a concession here too, called *single source*, one grade lower, with the reason and a second reader who has looked for another and found none.
2. **What "two sources" means for a picture.** A picture laid on the grid is itself the thing that's tested. The builder's answer: it must hold against two controls that don't share a root, for instance the satellite picture of 2024 and the State's survey of 2021.
