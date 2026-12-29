# Casa del Balilla · the front from two streets

29 December · first trial · decline this fit

**A closer fit can still put the first arch in the wrong place.** From the middle of Via Querini, the old porch projects 49 to 65 pixels too far left. From the balcony the miss is 17 to 30 pixels. Simply moving the porch leaves the two outside arches too close together.

## Six readings

Crown of the opening in shade, excluding the outside of the vault. Original pixels, centre of the top left pixel at zero. Read on the prints at six times their size. Allow about three pixels in x and one to three in y. The first crown is less certain, partly obscured in the street view. Read X0038, O0306 and O0372 as one vantage point.

| View | First | Second | Third |
|---|---|---|---|
| W0145, 528 × 687, street-looking-east | 200,188 | 270,183 | 340,179 |
| X0038 fig. 202, 1253 × 1500, balilla-side | 887,1137 | 936,1152 | 976,1165 |

[Repeat the test](codex-methods/crowns_29.py). Keep both cameras and the direction of the building. Project each semicircle with bench.seen. Read the highest point in the image, which need not be the projection of the highest stone. Fit the three heights together and equal spacing. Give every original pixel equal weight. Unroll the front separately with bench.strip at sheet y −3.50, between x −4 and 22, z 1 to 12, 36 pixels per metre. No tracing.

| Trial | Middle x | Front y | Crown above datum | Centre spacing | RMS per coordinate, pixels |
|---|---:|---:|---:|---:|---:|
| Present model | 3.800 | −3.500 | 8.700 | 2.867 | 32.17 |
| Translate the three openings | 6.349 | −3.143 | 8.476 | 2.867 | 6.46 |
| Also let spacing change | 6.364 | −3.152 | 8.470 | 3.384 | 3.74 |

Metres in the earlier sheet frame, [ground and zero](balilla-ground-29.csv). Decimals allow comparison of runs. The trial remains visibly high over arches 2 and 3 in W0145, low over 1 and 2 from the balcony, on the private bench.draw sheets. The inner radius of 1.05 m comes from the old model. From 0.90 to 1.20 the fitted spacing changes by only 4 mm.

## Leave a view out

With the depth fixed at −3.50, W0145 alone gives 3.22 m spacing and misses the first arch on the balcony print by 16 pixels horizontally. The balcony alone gives 3.74 m and misses it by 24 pixels in W0145. Omitting each opening in turn from both views leaves spacings between 3.33 and 3.43 m. In the worst case, arch 1, the missed mark lies 8.8 pixels left and 6.8 above the prediction.

A better number for the opening radius will not resolve the half-metre disagreement between views. Separate the front plane from the vault returns, check the camera against neighbours, and keep [the high hall test](balilla-three.md) independent. W0145 places the north end of the high wall above the first intermediate pier in projection. It does not give their separation in depth. Leave the house where it stands for now.

## Sources checked on the shelves

- G0031 and the exhibition gallery, panel 08. No individual dimensioned sheet at a useful resolution. The front elevation and W0145 both put the first intermediate pier near the high wall's end.
- The 1933 perspective, X0015, X0038 figs. 200–202 and X0003 p. 223. The first opening is filled below a solid head. Two separate lights on the drum. No large letters visible across the west face.
- X0001 p. 74 and X0183 pp. 232, 253 and 263–267, looking for dates and plan scale. The extent of the changes in 1939 still needs a dated view. Follow the references in X0183 for the original sheets.
