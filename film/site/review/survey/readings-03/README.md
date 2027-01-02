# Job 7: every item of the ground, read once by somebody who didn't make it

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

## Two questions of rule, not yet decided

1. **A thing that only one source ever showed.** The floors of ten houses are written on one sheet by their architects, and three lost jetties are in one picture each. By the letter they can never pass, however well they're read. The builder's answer: a concession here too, called *single source*, one grade lower, with the reason and a second reader who has looked for another and found none.
2. **What "two sources" means for a picture.** A picture laid on the grid is itself the thing that's tested. The builder's answer: it must hold against two controls that don't share a root, for instance the satellite picture of 2024 and the State's survey of 2021.
