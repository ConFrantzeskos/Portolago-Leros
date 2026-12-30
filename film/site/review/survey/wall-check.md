# Can we lock the wall?

**No. Keep the present arcs. Leave the disputed lengths open.** A translation is fair. An error in world position shared by the whole town is immaterial here. The problem is whether the **same physical edge** was measured all along it. The second view confirms the broad sweep and fails the local 1.5 m test in at least one place. The straight naval quay also has a different allowance and a separate question of date.

[Rule for the second source](../../../../pipeline/vision/standards/layers.md) · [lines tested at c7764ac](https://github.com/ConFrantzeskos/Portolago-Leros/blob/c7764ac/pipeline/vision/canon/edge.toml) · [2024 picks and method](codex-methods/water.md) · [2021 picks and method](codex-2021.md) · [replay](codex-methods/wall-check.py)

## A mistake the second picture would welcome

At **s345** (E2536.17 N−4010.17), the two readings are +0.149 and +1.791 m from the model. Positive is out towards the water. Move just this piece of model 1.50 m outwards in the calculation. The second reading improves to +0.291 m while the first deteriorates to −1.351. A rule accepting the second reading within half a metre would accept the planted mistake. At s520 the same test works in our favour, taking −0.800 to −2.300. Test the weak places as well as the clear ones.

## What the 0.6 m conceals

I moved the entire 2021 trace +0.36 E, +1.84 N, then cut it again across the original 192 perpendiculars. All cross once. The quick linear calculation gives 0.632 m RMS and 77 differences over 0.5 m. Cutting the shifted curve again gives **0.637 m and 78**. Each station is 5 m further along the 2024 trace. Neighbours share picks. These are distances, not independent votes.

| Comparison, metres | Stations | Mean signed | Median absolute | RMS | Worst absolute | Over 0.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 minus 2024, whole trace | 192 | +0.032 | 0.399 | 0.637 | 2.140 | 78 |
| Same, main sweep | 108 | −0.042 | 0.419 | 0.594 | 1.642 | 44 |
| 2024 minus town wall | 108 | +0.095 | 0.306 | 0.408 | 0.849 | 27 |
| Shifted 2021 minus town wall | 108 | +0.054 | 0.326 | 0.512 | 1.791 | 36 |
| 2021 minus 2024, long quay | 38 | +0.423 | 0.541 | 0.630 | 1.014 | 21 |
| 2024 minus naval line | 38 | −0.888 | 0.886 | 0.895 | 1.077 | 38 |
| Shifted 2021 minus naval line | 38 | −0.465 | 0.335 | 0.740 | 1.354 | 17 |

The 0.5 column is a diagnostic. The naval line itself allows 1.0 m. The 2024 comparison includes readings of the image used to draw the model. The 2021 capture is a different sensor but shares the imagery provider. I used the 2024 **sections**, never the 2024 picks, to sample its independently drawn edge.

**Withhold whole reaches.** Fit a translation by least squares on the signed normals elsewhere, then cut the withheld reach again. Withhold the main sweep and the shift becomes (+0.483,+1.959), withheld RMS 0.624. Withhold the long quay and it becomes (+0.306,+1.623), withheld RMS 0.786. The fit on all normals gives (+0.336,+1.806). A planted +0.90 m north displacement of the main sweep feeds +0.523 m into the fitted north shift if allowed into the fit. It contributes zero if withheld. The shape evidence survives. Rationalising a local error as a translation remains possible.

## Boats or wall?

**Both the pick and my straight line matter. A physical change is unproved.** The first ten long-quay sections average −0.22 m, the last ten +0.92. Even the 17 labelled visible average +0.57 against the 2024 line, versus +0.31 for 21 by moorings. I had represented the whole of W2 with a single chord from pixel (269,521) to (698,479). It is too coarse to decide this question.

A second reader checked both images directly. On the clear stretch s230–260 the 2024 light-to-dark midpoint is itself +0.44 m from my line. The shifted 2021 midpoint is +0.76 m. **That leaves +0.33 m between like edges.** Two short gaps without hulls around s115 and s143 give −0.62 and −0.39. Neither boats alone nor a constant move of the wall explains a change of sign on clear water. The transition spans about 0.6 m on the eastern run and could include the face. The public images cannot separate that face from the top to half a metre. [Repeat the margin check](codex-methods/margin-check.py).

## Exceptions to take back to the prints

- **s340 and s345.** The shifted 2021 trace lies 1.57 and 1.79 m seaward of the model where rock and face were indistinct at first reading. At s345 the images themselves differ by 1.64 m. Reject these as checks of the top until a view along it separates rock, face and coping.
- **s635–640 and s730–745.** Both dates lie more than 0.5 m seaward of the model at six stations, all flagged for rock or face. Check these short spans from the side before moving an arc.
- **s900, s905, s910.** Between dates −2.10, −2.14 and −1.69 m. Two rough proxies and the return beside the broken tip. This is the altered mole with a 4 m allowance. Keep it out of the town-wall score. The date of the change is open.
- **Naval corner.** Today's edge cannot settle whether the earlier one was rounded. Keep its historical outline separate from the straight modern run.

Run `python3.12 -B film/site/review/survey/codex-methods/wall-check.py` from the checkout. The test reads the actual arcs using the builder's own line routine. The original two surveys remain unchanged. A known translation, a rank-deficient straight wall, a signed crossing and recovery of the 192 original distances test the calculation.
