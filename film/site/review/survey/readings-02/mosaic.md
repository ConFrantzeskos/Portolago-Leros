# O0633 · Portolago Bay, August 1943

On G 6106/D1, **one pixel spans about 3.06 m across town**. Start at the upper left of the complete 1500 × 1229 sheet. Let u = x − 1000 and v = y − 200, with y increasing downwards. The twelve outer roofs give these grid coordinates in metres.

```
E =  2488.510 + 3.061314 u − 0.076583 v
N = −3760.543 − 0.076583 u − 3.061314 v
```

Each roof contributed one centre, with the ring centre for the market. The shared similarity fit used (x, −y, 0) and (E, N, 0). Leaving one roof out in turn gave a radial RMS error of **3.4 m** for the outer twelve and **4.7 m** across all seventeen. Withholding the following five together raised their error to **7.3 m**. Signs give the position read from the photograph minus the project control.

| Roof | East, m | North, m | Distance, m |
| --- | ---: | ---: | ---: |
| Hotel | +3.9 | +1.4 | 4.1 |
| Cinema | −2.6 | +4.2 | 5.0 |
| Town hall | −2.1 | +7.4 | 7.7 |
| Market | −5.0 | +3.2 | 5.9 |
| Customs | −1.8 | +11.2 | 11.3 |

All five fall north of the controls. The customs roof merges with pale paving. The dark line near x 790 may be a join or crease west of town. The readings show no clear break across the town itself.

The printed 1,000-yard bar gives about 2.90 m per pixel. Long roof pairs across town give 3.05–3.07. Perturbing each outer mark with a standard deviation of 1.5 pixels per axis gave 3.04–3.09 in the middle 95% of 2,000 trials. The trials omit systematic print distortion and roof displacement. Allow one or two pixels for distinct roofs and up to four on the pale waterfront.

## Checks

The first marks are preserved in [marks](mosaic-marks.csv). The church candidate missed by 15 m, and the small patches tentatively labelled Gonia, Casa Rossa and club missed by 35, 30 and 44 m. None gives a secure roof centre. The church is retained in a separate test. Omitting all six neighbouring flats together changes the scale to 3.064 m per pixel.

[roof-tests](mosaic-roof-tests.csv) gives each centre and the offsets when removed from the seventeen, then from the outer set. In the latter test the five central roofs are always absent. [transforms](mosaic-transforms.csv) gives the coefficients and errors for each selection.

## A second choice of centres

I checked the reading against the area centres of the building footprints, keeping the market ring as the exception. My first seven rough marks gave 7.5 m RMS. I went back to an enlarged pixel grid and used fifteen outer centres, including four tentative villas and the six flats. I had seen the first summary by then. These are two readings of one print.

The [second table](mosaic-control.csv) gives the signed errors in metres. Each outside row omits itself. The other rows use all fifteen outside roofs. The three secondary checks never enter the fit. For the last pair of columns the five civic roofs join the fifteen and the roof being tested drops out.

| Five excluded together | East, m | North, m |
| --- | ---: | ---: |
| Hotel | −1.3 | +1.4 |
| Cinema | −0.4 | +1.6 |
| Town hall | −1.5 | +2.5 |
| Market | −6.6 | +2.3 |
| Customs | +5.0 | +5.8 |

At (1000,200) the second solution gives (2486.525, −3760.919). Add (3.078286, −0.089935) per pixel right and (−0.089935, −3.078286) per pixel down. Outer error is 3.08 m fitted and 3.86 m omitting each in turn. Allowing shear and unequal scales raises the latter to 4.48 m. Including the five and omitting one of twenty in turn gives 4.09 m.

**Hold the square.** Both readings put the market a little west. Its offset is under three pixels. Customs changes sign east to west. All five fall a little north in both readings, but the samples share the same image and many controls. A single plane is adequate here for finding a roof. Neither test excludes a small join or a change in relief. These errors exceed the precision needed to move a wall.

## Naval base

[All 21 searches and three marks in the trees](mosaic-base.csv) use the first solution and [plan search positions](base.md). A blank means that a separate object or axis could not be distinguished. Search pixels come from the plan. Observed pixels come from the mosaic. The second fit shifts centres by up to 5 m here, before any allowance for picking. Angles in this table run anticlockwise from grid east modulo 180°. The [original patch readings](triangle.md) run clockwise from image right. H2 in that reading labels a patch and H02 in the search labels a plan outline.

For the yard I measured the smallest rectangles around touching pixels at or above the listed level of grey, including diagonal contact and one pixel for the width of the end samples. The hospital and trees use the principal axes described in the patch reading. Allow about 6 m for a two-pixel change of span, more where surfaces touch.

- **Y19–Y22** give the strongest group. The three parallel bars west to east measure about 21 × 12, 32 × 10 and 34 × 11 m at 89°, 81° and 75°. Their centres fall within 2 m of the search positions. The short western patch Y19 joins pale ground when the threshold falls. Test walls, tanks and roofs against a lower view.
- **Y00 and Y01** have bright runs about 20 and 18 m from the plan centres. They join the track at grey 216. Closer to the plan are a narrow band through (958,260.5) and a light area at (941,262.5), near E 2355 N −3943 and E 2303 N −3947. A dark interval at x 948 separates them. The southern outlines blend into the yard. Neither choice gives two reliable footprints.
- **Y02, Y04, Y12 and Y17** lack a separate outline. **H02, H03 and H04** have marks near the drawing. H01 merges into the main block. H05 and H06 share a stroke with two peaks. H11–H15 offer at most a thin mark near H12. There is no defensible count of separate hospital buildings here.

[Three shapes among the trees](triangle.md) and [shadow directions and time](shadows.md) complete the reading.

**What** — Roof positions, square, naval yard, hospital, trees and morning light.
**Sources** — O0633, G 6106/D1, the same mosaic as O0091 and X0062. X0183 pp. 230–231 supply the plan comparison. The sheet date does not establish the date of every exposure.
**Sheets** — Verified, camera and layers. Whole-sheet pixels. The two fits use the shared similarity solver.
**Seen by** — Independent readers of roof centres, bright shapes and shadows before comparison with the builder. Codex checked the fits and matched the shapes to the plan.
**Inferred** — Likely matches, lighting and apparent solar time. The later print cannot establish occupation in April 1938.
**Needs** — Individual negatives or frames, exposure times and a view showing each wall foot.
