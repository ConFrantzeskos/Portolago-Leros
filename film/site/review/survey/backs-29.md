# Behind the villas · 29 December · Codex

[The builder's second look](strips-29.md) · [Antigravity's first](../evidence/whole-29-antigravity.md) · [The six flats, kept apart](flats-29-codex.md)

## What to look at first

**Look from B towards A1.** A black slot used to run along the earth. I took it for the back of a footpath. Rays at frame positions (170,444), (500,627) and (720,705) went straight through. The camera stood inside B. There is no footpath there. The lower earth in B stopped at a vertical cut facing the outside earth at a different height. There was no wall to hide the gap.

**At the south door of B** both low walls started at +3.80 above the survey zero. The terrace stands at +3.60. Now the two walls and the flight start at +3.30. At the north door those three start at +3.70 below the +4.00 terrace. The buried 0.30 m is an allowance. The path still governs the risers, four north and six south. [Rays from underneath](backs-29/cheeks.csv)

**The first metre behind A** is the difficult end. The high street passes within one grid cell of a low rear coping. Removing the house apron still left earth 0.33 m above the coping. The ground now meets the outside face at the surveyed height. At E2645.065 N−3723.293 the least clearance over the cap footprint is 0.166 m. A high bank still screens part of the coping when looking from farther back.

## Five builds of the whole town

All built with the bare town command, 2,218 objects in the last. [Wall and ground triangles](backs-29/contact.csv) · [Closest sample along each run](backs-29/least.csv) · [The two sides of the cut at B](backs-29/bank.csv)

| Stage | What changed | Cap triangles reaching soil | Sections at or above the cap | Largest split at B |
|---|---|---:|---:|---:|
| Previous | Before this repair | 1,292 | 1,519 | 2.157 m |
| Apron | Keep the house apron off all four graded plots. B's stair and cheeks follow their terraces | 20 | 12 | 1.267 m |
| Rear | Take the open side of the cut at rear walls from the survey surface | 0 | 0 | 1.267 m |
| Bank | At B's unwalled edge use the lower garden grade for both copies of each cut vertex | 0 | 0 | 0 m along 30 edges, end missing |
| Current | Include the corner cell. Where two gardens enter one cell, cut the outside only once | 0 | 0 | 0 m |

The previous 1,292 are 304 at A1, 368 at B and 620 at A. Count a triangle once even if it crosses several patches of ground. The figures describe intersections in the mesh. A tally of individual patches of land would be different.

**How tested.** Intersect the horizontal projections of every upward cap triangle and the ground below it. Evaluate both planes at each vertex of each overlap. The minimum of their difference is there. A planted 10 mm crossing checks the method. 24,144 tested triangles, including the upper parts of the two stone courses and piers at Casa Rossa. No cap left untested. The second check takes a section each 0.10 m, away from openings, through the middle and 0.16 m to either side. The wider Casa Rossa wall takes 0.24 m. All 16,656 sections in the final town returned both a cap and ground. The first two towns had 16,538 sections. The extra 118 at Casa Rossa start in the rear trial.

**The slot.** In the fourth town thirty pairs of edges agreed across 30.924 m. I checked a second way by projecting actual earth triangles into the lower part of the A1 view. Of 19,227 test rays, 1,779 had missed the earth even with all the wall tops clear. In the fourth town the band had gone. Seven rays missed the soil and all seven landed on A1’s enclosure.

**The other way.** Behind B's last pier a dark triangle showed when looking back from inside the garden. The last 0.336 m turned inside one cell. None of the cell's four corners lay in B. The first test counted every edge that existed and missed the one that should have been there. Now the test starts at the sheet coordinates, calculates every intersection with the grid and requires the end as well. All 31 pairs meet along 31.260 m. The two copies are level at every shared point.

**Repeat at every pixel.** Use the same yard geometry against the earlier earth and the final earth. Check the A1 frame at x100–1200, y390–820 and the reverse frame at x680–1349, y275–544. All positions are inclusive. Count a ray as missed only when it meets neither earth nor the yard enclosure.

| View | Rays | Previous misses | Final rays missing earth | Of these on enclosure | Final misses |
|---|---:|---:|---:|---:|---:|
| Towards A1, against the rear trial | 474,531 | 43,969 | 148 | 148 | 0 |
| Towards B's last pier, against the bank trial | 180,900 | 14,732 | 57,820 | 57,820 | 0 |

The earlier sampling every fifth pixel in the first view is recorded above to explain why I turned round. These tests check the rays in the two rectangles. The bank still shows angular facets on the 1.25 m grid. Hold that close view from the film.

## Sheet 28

[All 106 marks as written](backs-29/written.csv) · [Separate surfaces at 30 villa marks](backs-29/plots.csv) · [Inside the boundary](backs-29/offsets.csv)

All 26 street marks pass the builder's test. The garden test still flags four of the thirty villa marks. For each one the original result stays on the sheet. The offsets below check the model on the garden side. They cannot establish where the surveyor stood.

| Mark and height | Original ray | Separate probe in the same build |
|---|---|---|
| A1 NE +3.73 | Local (2.947, 41.968), outside the plot, footpath +4.592 | At (1.5, 38.5), earth +3.697 |
| A north corner below street +2.66 | (40.125, −6.230) on the +4.124 walk | At (37, −3.5), earth +2.634, yard +2.687 |
| A front N +3.70 | (28.968, −5.507) on the +4.049 walk beyond the dividing wall | At (26, −3) and (20, −2.6), yard +3.735 with the 35 mm surface |
| B1 rear S +1.47 | (27.532, 8.556) beneath the upper yard at +2.530 | Earth +1.475 at that very point, +1.482 at (27.5, 10.5) |

The two formerly high marks at the rear corner of A1/B and the west corner of A now pass within the 1.5 m search. Twenty more misses belong to sheet 29 and three to the 1934 plan. Six marks are outside the town. I leave the flats and workers' plots as built. All their walls clear the soil and an as-built garden profile is still wanted.

**What stayed put.** Against the town before this repair the 1,230 stair readings, the 58 cuts behind the walks and all 2,412 first hits at the five street fronts are identical. The ground beneath some paths moved. The top surfaces along 1,707 flight stations, 888 gate stations and 2,034 threshold stations are unchanged. Of the 22 street controls one nearby footpath reading changed by 0.07 mm. On the separate 133-point street walk the footpath readings changed by at most 0.32 mm. The 13,310 contours of the four street surfaces match byte for byte. No uncovered patch remained after the 0.20 mm plan tolerance in [the street test](codex-methods/drape_29.py). All 53 planted controls in the canon passed. No layer is sealed by this.

## Repeat

Run [copings_29.py](codex-methods/copings_29.py) on the saved town, then [contact_29.py](codex-methods/contact_29.py) on the same folder with `--check`. The final check fails on a missing cap, high earth, open split, missed camera ray or unsupported foot. Reproduce the marks with [written_29.py](written_29.py) and [terrace_29.py](codex-methods/terrace_29.py). Metres on the town grid. For the three close views use the ordinary bench clay camera at 1400 by 840.

```
bench.py clay town.blend a1.png 2680.8891,-3720.7905,5.25 2675.5036,-3717.6702,3.60 lens=32
bench.py clay town.blend end.png 2689.8678,-3718.0677,4.25 2691.1881,-3715.0214,2.82 lens=34
bench.py clay town.blend south.png 2671.2434,-3753.5464,4.38 2673.2982,-3751.1969,3.92 lens=33
```

This is a check of the assembled geometry by its maker. Antigravity judges, then the builder looks at the affected walls.
