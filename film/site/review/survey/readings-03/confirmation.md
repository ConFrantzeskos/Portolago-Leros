# Sea wall and naval quay · 2 January 2027

**Hold the half-metre claim. Keep the corrected bend.** The two decisions concern different things. The school photographs support the inward move. The two complete satellite traces still fail to establish the position of the whole wall to half a metre. The initial acceptance sheet took the maker’s tolerance directly. The [revised rule](README.md#how-far-a-second-reading-confirms) has since withdrawn the wall pass and seven of the nine [street ticks](comparison.md).

## Which line was measured

The [first comparison](../wall-check.md) used [the old arcs](https://github.com/ConFrantzeskos/Portolago-Leros/blob/c7764ac2/pipeline/vision/canon/edge.toml). The [new comparison](wall-check.csv) uses [the line with the school bend corrected](https://github.com/ConFrantzeskos/Portolago-Leros/blob/edc66ba3/pipeline/vision/canon/edge.toml). The same 108 stations are labelled **Main sweep** in [the 2021 reading](../codex-2021.csv). The figure of 129 in the earlier account cannot be substituted for that count. The 38 stations labelled **Long quay** test part of the naval quay. The other 46 of the original 192 belong to other reaches. No point was rejected for the size of its error.

Metres, positive towards the water. For the absolute 95th percentile sort the magnitudes and take index ceil(0.95 × (n − 1)) counting from zero. This is an observed warning level. Coverage on future observations remains unknown.

| Line and reading | Mean signed | RMS | Absolute 95th | Largest | Over written margin |
|---|---:|---:|---:|---:|---:|
| First town wall · 2024 | +0.095 | 0.408 | 0.782 | 0.849 | 27/108 |
| First town wall · shifted 2021 | +0.054 | 0.512 | 1.007 | 1.791 | 36/108 |
| Current town wall · 2024 | +0.403 | 0.764 | 1.481 | 1.960 | 54/108 |
| Current town wall · shifted 2021 | +0.361 | 0.837 | 1.713 | 1.822 | 46/108 |
| Long quay · 2024 | −0.888 | 0.895 | 1.067 | 1.077 | 8/38 |
| Long quay · shifted 2021 | −0.465 | 0.740 | 1.326 | 1.354 | 11/38 |

Use 0.50 m for the town wall and 1.00 m for this comparison with the naval line. The layer target is still 0.50 m. The naval offsets run inland on both dates at s75–110 by over a metre. Check the edge by the moorings and the historic line separately.

**How to repeat.** Run the [wall comparison](../codex-methods/wall-check.py) with each revision of the line. Use `data` for the 2024 positions and directions. Cut the [raw 2021 trace](../codex-methods/quay21.py) with `sections` after moving it (+0.36, +1.84) m once. Call that signed result r. Cut each wall on the same normals to give e. The two distances are −e and r − e. All 192 intersections of the shifted trace are unique. The unshifted trace reproduces the published distances to within 0.001 m. This test deliberately applies no local house correction to either trace.

The [school work](../ground-30.md) moved 45 of the matched points by more than 1 mm, s600–820 in the Codex chain. At [s735](wall-check.csv#L91) the 2024 offset rose from +0.822 to +1.960 m as the line moved 1.138 m inland. Both dates exceed +0.50 m at s625–660 and s680–790. At the other 63 points the RMS distances are 0.392 and 0.525 m. **The remaining disagreement at [s345](wall-check.csv#L13) predates the repair.** It cannot be attributed to the school.

## Why the school stays

For the bend, use [the local reductions](../ground-bend-30.csv) where the [step in the image](../school-settled-30.md) was addressed. Those stations start at the round head of the wall. Their numbers are **different** from the Codex chain above. At the regular five-metre stations 400–500 subtract `wall_out` from each available published reading. Keep the signs. This recovers the earlier results.

| Reading on that reach | Mean signed | RMS | Absolute 95th | Largest | Over 0.50 m |
|---|---:|---:|---:|---:|---:|
| O0693 outer edge | +0.125 | 0.241 | 0.412 | 0.435 | 0/21 |
| O0693 posts | +0.260 | 0.272 | 0.408 | 0.442 | 0/21 |
| O0693 Antigravity | +0.218 | 0.341 | 0.655 | 0.655 | 5/20 |
| Satellite with the local correction | −0.241 | 0.309 | 0.489 | 0.489 | 0/16 |

The three readings of O0693 share a single exposure. Their mean and the satellite helped decide the bend. These are useful checks of consistency. They cannot certify the fitted curve on independent evidence. Retain all five departures on Antigravity's trace.

## What to count

Two readings can give the very same differences when a very good line is compared with a noisy pick, or when both readings have equal noise. Dividing the RMS by √2 assumes the latter, independent errors and negligible bias. A shared shift can leave an arbitrarily small difference. Nor are adjacent five-metre sections independent observations of a curve. A close fit to many of them does not remove an error shared by one photograph.

Keep the signed bias, RMS, absolute percentile, maximum and runs of local departures by source. For a separate check of a smooth fit, leave out continuous reaches, then compare the withheld measurements and the survey on the ground. A one-dimensional normal distance at a wall, a two-dimensional corner displacement and the worst corner of a building have different error distributions. No common multiplier has been applied. No margin, fit or concession changes here.
