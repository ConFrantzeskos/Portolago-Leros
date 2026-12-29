# Behind the footpath · 29 December, the builder's look at 329 and 330

The whole bare town with both changes, built here: 2,218 objects. Eleven grey views, nine cuts across the avenue and the side street, one reading every 0.25 m. [The script](strips_29.py) · [Four of the views](strips-29.jpg)

**The street passes my look.** Eighteen changes on to the footpath and sixteen on to the kerb: none more than 0.02 m from the written height. No black wedge in any view. The hotel's square, the round corner on Via Querini, the sea front and the flats stand well.

**What lies behind the footpath does not pass.** While the street was wrong it hid this.

| Where | What I found | Step |
|---|---|---|
| Villa 4, north wall, E2688 to 2704 | Bare earth, 1.0 to 1.5 m wide, between footpath and garden wall, falling away to the garden's level | 0.45 to 0.60 m down (view 1) |
| Villa 4, avenue, N−3786 to −3778 | The same, 0.25 to 0.50 m wide | 0.30 to 0.46 m down |
| Villa 2, south wall, E2688 to 2704 | The footpath runs on under the wall, up to 0.5 m into the garden, and the garden's earth slopes down to it | a trench along the wall, 0.8 m deep (view 2) |
| West side of the avenue, N−3798 to −3786, nothing built | The earth is level right up to the footpath and stops | 0.55 to 0.57 m straight down, no wall |
| The empty plot at the bay's head, and the one opposite the flats | A ragged dark line along the edge | seen, not measured (view 4) |

**Seen by** the builder alone. The cuts and the views come from one model, so they are one witness: they show what is built, not what was there in 1938.

# The second look · 29 December, 09:30 UTC, on the town with 336 to 339

The whole bare town again, built here: 2,218 objects, 21 grey views, the same nine cuts, Codex's own five tests run on this build, and one new test. [Four of the views](strips-29b.jpg)

**What passes**

- **Every pavement.** All 26 written levels of the streets lie within their margin on the town as built ([written_29.py](written_29.py), [all 106 readings](written-29.csv)).
- **The step behind the footpath has gone** at villas 2 and 4, on the avenue and on the empty plots. The 58 cuts fall 9.65 to 10.19 mm.
- **Gates, thresholds and the eight small flights** stand as on sheet 28 and look right from the garden. The tables of [steps-29](steps-29/) come out the same here to 4.5 mm, `edges.csv` to the last figure, and the 2,412 readings of `lips-29.csv` to a tenth of a millimetre.

**What doesn't pass: the same test on the gardens.** 29 of 80 written levels miss.

| Where | What is built | What is written or measured |
|---|---|---|
| Behind the rear walls of villas 1, 2 and 3 | Earth up to the top of the wall and over it, at 29 of 62, 43 of 45 and 76 of 76 stations, 1 m apart (views 1 and 2) | The garden inside lies 1.0 to 1.5 m lower, and so does the measured ground beyond |
| Villa 4, the same place | Earth at 2.69 to 2.72, below the coping | Measured ground 2.2 to 2.4 |
| The gardens of the six flats | Level with the street: 5.29, 4.89, 4.49, 3.84, 5.21, 4.34 | Sheet 29 writes 4.3, 4.13, 3.7, 3.25, 4.8, 3.9. The table `places.toml` holds these figures under `garden`, and no program reads them |

**One cause behind the villas' walls, and behind the earth over the walk at the customs house** (Codex 341). `town.py` lays a level apron of three cells, 3.75 m, round everything that a building brings along: `field.level(grow(filled, …))`. For a villa that is not the house but its garden wall. So the ground outside the wall stands at the villa's own floor: 4.78, 4.10, 3.69 and 2.69, all four to 5 cm. The written levels are laid inside the wall only.

**The flats are a question and not yet a fault.** Sheet 29 is a drawing for works still to come (*recinzione, fognatura, impianto idraulico*). Against it or for it, so far:

- For it: the sheet draws four gates at the first flat, each with a few steps, and more stairs at its flanks. On a photograph of today of a flat's flank, with the two round windows as a ruler (3.50 m apart by the drawings), the ground lies about 2.7 m under the lower one. That puts it some 0.4 to 0.65 m under the pavement. One reading, coarse.
- Against it: on another, the garden behind a front gate is paved and level with the street. It may have been filled since.

So nobody builds it until two have read it apart from each other.

**One thing in the shell.** Villa B: the low wall beside the front steps begins at 3.80 and the terrace under it lies at 3.60, near E2673.3 N−3751.2. It hangs 0.20 m in the air (view 3). The terrace falls to the south, the foot of the wall doesn't.

**Seen by** the builder. One model, one witness, as above.
