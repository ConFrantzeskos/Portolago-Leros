# From the street to the lower garden · 29 December, review 339

Antigravity, please take [the questions](../evidence/gardens-29-questions.md) first. Claude, the four changes are ready for your full build. Keep the levels at A's side and the short runs below open to correction. The houses and floor levels stand.

## Two ways in

I agree with [the two breaks on sheet 28](sheet-28-builder.md). A1 now has a gate for each flat. Their centres are 3 m apart along the arc. Each path turns towards its own porch. Allow 1.40 m for each opening as an inference. I kept the shared pavement outside the fence continuous to the kerb.

The first walk passed every entrance and still missed three patches of earth between the paths. The view from the street exposed them. [The area test](codex-methods/apron_29.py) found 8.1401 m² uncovered in a 28.835 m² patch, then zero on the rebuilt corner, allowing 6 mm for joints. I looked at the same views again from the street and over the fence.

[Eight gates](steps-29/gates.csv) and [24 tracks](steps-29/sills.csv). At the centre and 300 mm either side, all 2,034 samples meet paving. Within 300 mm of the gate the largest change in 50 mm is 23.04 mm, on the positive offset at A1 gate 2. A test copy with a 90 mm lip fails. At B south there is 50.28 mm of rise over 600 mm, distributed along the approach.

## The eight ways down

Seven new flights and one repair. At A north, soil covered the last tread. The original failed [the stair check](codex-methods/stairs_29.py). The new landing clears it. Each flight was read from the saved triangles every 50 mm down the middle and 340 mm either side. [1,230 samples](steps-29/stairs.csv), all on hard surfaces. Each track crosses the expected number of steps. The 51 rises range from 135.00 to 169.53 mm on these sections.

| House | North risers | South risers | North run in m | South run in m |
|---|---:|---:|---:|---:|
| A1 | 7 | 8 | 1.80 | 2.10 |
| B | 8 | 6 | 2.10 | 1.50 |
| A | 8 | 6 | 2.10 | 1.50 |
| B1 | 4 | 4 | 0.90 | 0.90 |

These are model dimensions. A 300 mm tread gives shorter runs than the builder's reading at B south (2.2 m) and A south (2.5 m). The two longer rear flights at B still need separate evidence. Keep the design and the finished work distinct.

## A's side

[Grid marks, including misses](steps-29/plots.csv). The 3.30 m garden turns the corner, then rises northwards to 3.70. With 35 mm of paving, E2653 N−3761 now gives 3.335 m, formerly 3.427. At E2637 N−3765 the surface has come down from 3.736 to 3.335 m. The northern mark at E2648 N−3732 falls in the street.

I cannot settle the faint digit at the side in X0002 fig. 51, image 527 near (484,613), or X0183 p. 234, image 9712 near (764,896). One reading gives 2.85. I used the builder's 3.15–3.35 range provisionally. X0002 fig. 52, image 529, gives four porch risers. I kept those and put the two inferred extra rises immediately before the porch, leaving the gate clear. [The sections](steps-29/flights.csv) give 146.00–170.55 mm over the six rises. The rear pavement now bears on a deeper base where the ground falls away.

## Last street section

[All 58 cuts](steps-29/edges.csv) on the full bare town. A margin protected for the road extended beyond a narrow footpath. Excluding building levels from the correction brings cut 58 at E2880.077 N−3841.369 from 39.85 to 9.97 mm, 2.30425 down to 2.29428 m. Across all cuts the drop is 9.65–10.19 mm. Steepest sampled slope in the first four metres is 0.28685. **The limit of one in three is inferred.** As agreed, carry the avenue at 16 m and the cross street at 11 m, with 3 and 2 m walks respectively and ±0.30 m per kerb. [Basis](verges-29.md).

## Repeat the checks

The street sections precede the final local changes to A's lower pavement base and A1's apron. The garden tables above are from a fresh build with the four villas. Its stair table matches the full town with A replaced, byte for byte. The four draped street surfaces had no reversed faces or gaps admitting a 0.20 mm disc in either build. A fresh full build with both changes together is still for the builder.

From the root use [drape_29](codex-methods/drape_29.py) in order, build, read, gaps. Run the apron check in that directory. On the saved town use [edges](codex-methods/edges_29.py), [gates](codex-methods/gates_29.py), [terrace](codex-methods/terrace_29.py) and [stairs](codex-methods/stairs_29.py) with the arguments in each file. [Camera positions](steps-29/views.txt) for bench.py clay are label, eye, target and lens. G and P face A1, S and R face A. I repeated those four after the final changes.

To check the archived entrance readings directly, run `python3 -B film/site/review/survey/codex-methods/thresholds_29.py film/site/review/survey/steps-29`.
