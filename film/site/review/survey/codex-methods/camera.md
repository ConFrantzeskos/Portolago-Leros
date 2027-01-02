# Line 6 · Camera trial from the 1940 oblique

**Found, grade D. The cinema and hotel rooflines agree roughly. The wall fails.** Nothing here places a foot of a wall or changes the town. The 0.5 m gate applies even if the photograph looks convincing.

## Where the three checks fell

The photograph is 1610 × 1064. Coordinates count pixels right and down from the top left, starting at zero. The fit uses only the market and the two blocks flanking Via Querini. All three targets were held out of the fit. Their images were visible during inspection.

| Feature | Predicted (u,v) | Read in 1940 | Predicted less read |
|---|---|---|---|
| Cinema, leftmost point of the curved top rim | 335.1, 294.7 | 332, 292 | +3.1, +2.7 |
| Hotel, SW top corner of the square tower | 481.8, 119.0 | 488, 113 | −6.2, +6.0 |
| Wall at row 160 | 262.9, 160 | 209, 160 | +53.9 horizontally |
| Wall at row 200 | 268.1, 200 | 213, 200 | +55.1 |
| Wall at row 265 | 258.2, 265 | 211, 265 | +47.2 |
| Wall at row 310 | 240.3, 310 | 203, 310 | +37.3 |
| Wall at row 365, near the narrow pier | 220.0, 365 | 184, 365 | +36.0 |
| Wall at row 400 | 200.8, 400 | 171, 400 | +29.8 |
| Wall at row 438 | 173.6, 438 | 155, 438 | +18.6 |

I used the top rim above the cinema canopy. A semicircle in the later overhead, centre (537,437) and radius 11.5 px, gives the tangent after projection. Its midpoint projects elsewhere. The hotel corner is at (459,402) in that overhead. The building feet are hidden. Allow roughly 3–5 px for picking these roof features in the oblique alone, plus the fit and height errors below.

The wall check follows the outer pale paving edge in the later overhead with a cubic spline. It compares the projected curve with the dark edge inland of the rock band in 1940. Readings are uncertain by about 5–10 px, worse by the pier and trees. The same crest cannot be identified securely across dates. The later pier projects farther towards the top of the photograph. I used neither pier as a tie point. **The discrepancy rejects this transfer of the later edge. It cannot date a change or measure how far the wall moved.**

## Calculation and limits

I read seven market and sixteen Querini roof features on the overhead in [Raspollini](https://webthesis.biblio.polito.it/16504/), printed p. 59, PDF p. 30, image 368 at 883 × 502. The capture date, rectification and roof displacement are unknown. I treated it as vertical. The trial scale of 1.58 px/m uses the market span of about 49 px against 31 m on p. 41, fig. 2. The horizontal frame starts at overhead pixel (550,390) with axes right and up. It has no surveyed tie to grid north, UTM or sea level.

A centred square-pixel pinhole fitted by least squares gives **2475 px focal length, 36.0° horizontal field, 28.95° down, −1.01° roll** in the script convention. The camera looks 19.43° above left in the overhead. Its local centre is (263.0, −74.8, 126.1) trial metres, aiming at (48.0, 1.0, 0). The assumed principal point is (804.5,531.5). Original cropping and lens distortion are unknown.

The 23 controls give 8.32 px radial RMS, worst 17.06 px. Refitting without each in turn gives 9.97 px RMS on the omitted points. Omitting the whole market, north block or south block gives 17.44, 10.65 and 11.49 px respectively. At assigned elevations, the plan displacement RMS is 1.75 m and only 2/23 controls are within 0.5 m. The CSV's conditional distances are separations of two rays on an assumed level plane. They do not measure physical movement.

For heights I used Raspollini p. 40 for the market dome and tower (8 and 19.5 m) and p. 53 for the cinema (about 10 m). Other rim levels are estimates. Varying scale, Querini heights by ±0.5 m, cinema by ±1 m, hotel by ±2 m and wall by ±0.5 m gives cinema u 332–337 and v 282–306, hotel u 479–485 and v 101–134, wall u 209–227 at row 365. These are sensitivity ranges only. Unknown systematic errors remain. The older 1934 design trial had 19.51 px control RMS, with approximate cinema midpoint (294,303) and hotel corner (449,110).

## Handover

- **What** · Camera trial, raw picks, residuals and replay in this folder. Run `python3.12 -B camera.py` with NumPy and SciPy. The script replays hand readings without storing the photographs.
- **Sources** · `film/site/archive/aerial.jpg` (1940 per brief, grade A for visible features), `film/site/archive/plan-1934.jpg` (design, C), Raspollini pp. 40–41, 50–53, 56–59, 79–80. The overhead is a later measurement proxy, B at best. The dates and identity of altered edges remain open.
- **Sheets** · AGENTS, standards README, verified, layers, camera and survey brief. Synthetic known pose, pixel projection, inverse planes, scale, ellipse tangent and curve crossings pass to 10⁻⁶. The real controls fail the layer tolerance.
- **Seen by** · Found. No independent check of this fit yet.
- **Inferred** · Grade D for the camera, reading correspondences, heights without dimensions and every transfer. No prior survey or town model used.
- **Needs** · Surveyed foot points and levels on the market and both blocks, independent old wall evidence and another blind camera check before relying on the numbers.
