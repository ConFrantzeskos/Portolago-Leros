# Seven jetties, 2 January 2027

The long town jetty has **two widths**. On O0338 the inner walk is about 2.1 m across. Beside a boat it opens into a deck about 5.3 m across. The change is at 1909/1165, about 41 m along the 82 m centre line. The 1940 print cuts through the narrow part. The slender jetty west of it in O0338 and the short projection east of it in 1940 are separate marks.

## Where to look

Rows refer to physical lines of [jetties.csv](jetties.csv). Pixels are x/y from the upper left of the complete file. A section joins the edges of the light band near half contrast with the water. Its width is the component perpendicular to the measured axis in the ground plane. Fractions record interpolation. The last column allows a radial error in either end pick, in pixels.

| Line | Source and item | Root | Head | Section endpoints | Pick |
|---|---|---|---|---|---:|
| 2 | O0338 main | 1749/1053 | 2075/1283 | 1850/1118 to 1850/1127 and 2010/1223 to 2010/1247 | 5 |
| 3 | 1940 short | 130/478 | 79/478 | 100/471 to 100/483.5 | 12 |
| 4 | O0338 thin | 1530/1185 | 1698/1286 | 1620/1234 to 1620/1239.5 | 6 |
| 5 | O0633 mooring | 925.5/319 | 938.75/379.5 | 925.85/326 to 928.2/326 | 2.5 |
| 6 | O0633 stub | 931.75/348.5 | 940.75/346.5 | 936/345.8 to 936/348.8 | 2.5 |
| 7 | O0633 south | 938.75/379.5 | 961/380.5 | 951/379 to 951/381 | 4.5 |
| 8 | O0633 north | 992/300.25 | 994/316 | 991.75/307 to 994.5/307 | 2 |
| 9 | O0633 main | 1085.5/257 | 1082.25/283.5 | 1084.5/262 to 1086/262 and 1081.1/278 to 1083.9/278 | 1.5 |
| 10 | 1940 main | 181/365 | outside | 100/360 to 100/368.5 | 12 |

**O0338** is X0119 page 6, 3000 × 1687 including the black margins. Its exposure year is open. The camera name preserves the 1933 attribution. The common fit includes both jetties, so the pixel marks are blind but their positions depend in part on the same features. The outer deck has a second faint line below it. Including that line would add about 1.5 m. The thin walk ends before the dark gap beside the hull. Allow about 1 m on the inner width and the thin walk, 1.8 m on the outer width.

**1940** is [aerial.jpg](../../../archive/aerial.jpg), 1610 × 1064. The roots reuse [the earlier survey](../codex.csv), lines 265 and 268, with its [12 px allowance](../codex-methods/water.md). The main axis reaches the crop at 0/365. Allow 1 m on its width. At the short projection the two light rims meet on the left. The lower rim alone from 100/477.5 to 100/483.5 gives 1.5 m. Allow 2 m on the apparent 3.1 m span. Steps or a boat could account for part of it. The detached bright shape at x 42–69 was excluded.

**O0633** is G 6106/D1, August 1943, 1500 × 1229. The [outer twelve roof transform](../readings-02/mosaic-transforms.csv) gives 3.062 m per pixel. The widths here are only the light bands, 1.5–3 pixels across. Blur alone could account for much of that span. Physical widths are unknown. The long mooring follows the water gap down to the south arm. Taking the faint connection at 935/381 as the start of that arm would lengthen it from 68 to 80 m. The stub may include a moored craft. The small tooth at 1049/263 lies well west of the two smaller town marks. Neither has a separable head on the mosaic. Earlier G43 readings in codex.csv used a coarser copy of the same mosaic and add no witness.

## How far to trust the positions

The CSV gives a judgement of the 19-in-20 margin in metres, rounded up, conditional on identifying the mark. For each oblique I used the corresponding camera in `frame.toml` and `pipeline/engine/photogrammetry.py`'s `ray_to_z`. A trial plane 1 m above mean sea level carries the picks. Height stays blank because no deck level was measured. I added twice the camera scatter (1.6 m on O0338, 1.2 m in 1940), the pick allowance at the larger local displacement per pixel of the two ends, and the movement for 1.5 m of level error. For O0633 I added twice the [7.3 m error on the five withheld roofs](../readings-02/mosaic.md) to the pixel allowance. The southern arm lies beyond those controls. No allowance establishes the date of a feature in 1938.

The main jetty measures 82.3 m on O0338 and 81.8 m on O0633. The mosaic puts the root 6.8 m farther west and the head 9.0 m farther west. Keep the two positions separate. The 1940 root agrees with the oblique within 0.3 m but cannot settle the head.

**Checked by Codex** against the source files, verified and layers sheets, and land grid. A level-plane test ray met its known point and a 20 px shift missed it. All picks and sections projected back to their source pixels. The measurements remain open for an independent comparison. The four naval features have only the mosaic in these three views.
