# Wing directions on paper

**No grid bearing clears 0.5°.** All 119 traces are design evidence, grade C, found and weak for placement. Even the smallest allowance from picking endpoints alone is 0.67°. A roof comparison must first establish whether the drawn edge survived construction and whether the roof follows that wall. Nothing here moves a building.

## How to read the lines

Run `python3 -B plan-wings.py` to reproduce [the readings](plan-wings.csv) on standard output. The endpoints are manual observations on the indicated image at its original pixel size. Pixel columns increase right, rows down. Left and right name sides on this page. The angle is counterclockwise from page right after reversing image y. Axes repeat at 180°. The provisional bearing runs clockwise from a marked or transferred north. No grid tie is known. A blank means unknown.

The span is the actual distance between marks. Curved Querini fronts have separate short chords for comparison, never a straight replacement for the curve. The school has 36.35 m along the classroom face and 17.08 m on the transverse wing. On the church sheet the left nave wall reads 92.26° and the canonica long wall 157.71°. Their acute angle is 65.45° with 2.74° picking doubt. These relative angles work without north.

The grade C belongs to the ink. Object assignments and the trial transfer of north are judgement (D4), never a placement source. Each endpoint has an estimated radial allowance for line weight, blur and corner selection. For span L and allowance r, the two discs allow an angular error of asin(2r/L). The metre interval uses the longer possible line and shorter possible calibration. Both are conditional on the scan preserving shape and local scale. Paper stretch, drawing accuracy, changes on site and the relation of north to the grid remain unknown. All 24 metre readings use a written dimension on that same sheet. A printed scale ratio alone cannot calibrate pixels.

## Which north

* N has a meridian symbol below the naval base. Its axis measures 89.55° on the page with 2.73° picking doubt. The hospital's four sides stay separate. Nine other naval ranges have page locations only. Their functions cannot be assigned from this print.
* P has no secure north in this reproduction. As a trial only, transfer the arrow of R PDF 15 fig 4 along the line from the circular junction above Piazza Roma to the centre of the long traffic island by the school. The market block, triangular island and western waterfront corner challenge that registration within the same plan family. Keep the primary line. Add the largest angular discrepancy plus that check's endpoint and arrow allowances. This gives a provisional page north of 77.18° with 8.58° doubt before adding the wing's own error. The two schemes differ. The transfer can fail even outside that allowance.
* Every other sheet has local turns only. No generic house type receives the azimuth of a particular lot.

## Sources and gaps

MP means Martinoli and Perotti (1999), printed pages in [the archive index](../../../archive/list.csv). P is `plan-1934.jpg`, N is `base-plan.jpg`, V is `officers-plan.jpg`. R means [Raspollini](https://webthesis.biblio.polito.it/16504/), PDF page number and printed figure. Use the embedded images extracted with `pdfimages -f 15 -l 46 -png`. The script lists each raster size. GAK and INCIS are holding or drawing families. Multiple prints, figures, ends of a line and readers never supply independent corroboration. P and its street sketch are one family. Treat the independence of the housing sheets and the master plan as unknown.

P separates the hotel cross range and end block, cinema hall, civic ranges, both Querini blocks, school, church candidates, barracks group and housing. The eastern six outlines are candidates only. The four ranges around the military yard carry no secure unit names. R PDF 28 figs 17 and 18 repeat the same detail despite different captions. It cannot resolve the hotel and cinema ground plan. The municipal sheet is damaged. Its five partial traces have no secure correspondence to the four built wings. The lost seaward side needs another sheet. V shows all four villas. W locates five workers' sites. Petty officer sheets cover three types. Type 1 has a clipped plan and the six individual site assignments remain open.

The customs drawing MP p255 explicitly names S. Marina and an enlargement. It cannot stand for the Portolago customs house. Casa Rossa, house 26, the naval store and sailors' barracks lack a secure named outline in these reproductions. A labelled site sheet would decide those identities.

The code tests a known triangle, reversed and mirrored axes, north transfer and wrap, missing reference and scale, an exact uncertainty limit and a deliberately short baseline that exceeds tolerance. Coincident points, overlapping error discs, nonfinite coordinates and a collapsed scale must fail. I separately weakened the two-end allowance, overlap check, image y sign, transfer sign, bearing sign and scale bound in memory. The tests caught all six changes. These checks cover the arithmetic alone.

- **What** 119 individual plan traces in this directory, plus a reproducible calculation.
- **Sources** MP pp231, 234 and 264 and R PDF 15, 21, 33, 36, 39, 42 and 44–46.
- **Sheets** Verified, layers, land and buildings. Layer 4 remains open.
- **Seen by** Codex plan reader only. 107 turns read blind. The compulsory buildings sheet disclosed a market turn, so all 12 market traces are excluded from the blind count. It also named villa B's length, visible again on fig 55.
- **Inferred** Endpoint allowances, tentative identifications and the transfer of north.
- **Needs** Independent, labelled plans with orientation and dimensions, and separate roof and ground readings.
