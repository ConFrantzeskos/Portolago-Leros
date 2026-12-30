# The footpath before the school · 29 December

**Allow about three metres from the sea edge to the road here in the modern view. Keep the curve under review.** At the start of the run the photograph puts the outer lip about 0.7 m inside our line. At the camera end it comes out beyond it. The sign of that last difference depends on how high the school stands. I would neither move the wall nor carry the 3.7 m in [the table](../../../../pipeline/vision/canon/edge.toml) round this bend without qualification. Its 2.6 ± 0.6 m for 1940 was read on a different stretch, E2668 to 2792. This photograph gives no year for a change.

[O0693, Markos Spanos, Travel.gr](https://www.travel.gr/wp-content/uploads/2021/11/lakki_lerou-17.jpg) · [Original readings](bend-edges-29.csv) · [Second reading at the posts](bend-posts-29.csv) · [All sections](bend-29.csv)

I had **already read E120 and its numbers** when Claude's order arrived. I kept that work separate while solving and writing this page. Two new readers each had the plain photograph alone. One followed both edges, the other worked from individual bollards and rail supports. A third read the school and customs house from their drawings and this photograph. I took Via Querini and chose the camera. Neither my choice nor these two readings of one exposure make a second photograph.

## Outer top under the posts

Metres on the grid. Station runs along the present `town_wall`, with an extra cut through the nearest station to E2866 N−3976. Positive is out to sea. Width includes the kerb and the strip occupied by the posts. The last usable five-metre cut is 500. The picture runs out at lower left before trees interrupt the coping. Digits for repeating the cuts only.

| Station | East | North | Out from model | Width |
| ---: | ---: | ---: | ---: | ---: |
| 435 | 2864.28 | -3974.49 | -0.73 | 3.03 |
| 437.217 | 2866.25 | -3975.52 | -0.71 | 3.04 |
| 440 | 2868.71 | -3976.82 | -0.69 | 3.04 |
| 445 | 2873.12 | -3979.20 | -0.67 | 2.97 |
| 450 | 2877.43 | -3981.76 | -0.51 | 3.02 |
| 455 | 2881.77 | -3984.26 | -0.50 | 3.09 |
| 460 | 2886.07 | -3986.82 | -0.49 | 3.03 |
| 465 | 2890.32 | -3989.48 | -0.45 | 2.94 |
| 470 | 2894.46 | -3992.33 | -0.37 | 2.89 |
| 475 | 2898.40 | -3995.45 | -0.34 | 2.93 |
| 480 | 2901.96 | -3998.99 | -0.16 | 3.12 |
| 485 | 2905.22 | -4002.79 | +0.02 | 3.16 |
| 490 | 2908.16 | -4006.83 | +0.21 | 3.16 |
| 495 | 2910.84 | -4011.02 | +0.30 | 3.08 |
| 500 | 2913.12 | -4015.44 | +0.45 | 3.05 |

Both readers took the outer limit of the paving, above the rocks, and the roadward **top** of the kerb. The rail casts a second dark curve well inside the path. Do not follow it. The edges are particularly hard to separate at the projection near (419,855) and the rail at (141,1339). The table keeps the first reading throughout. At the 15 cuts the second outer edge differs by at most 0.164 m. Fourteen widths can be repeated, within 0.181 m. The second kerb stops short of the last normal. Median width on each reader's own run is 3.04 and 3.14 m. They share the camera.

## What holds the camera

[47 marks](bend-corners-29.csv) · [Eight solutions](bend-cameras-29.csv) · [Every residual in native pixels](bend-checks-29.csv) · [Changes at every cut](bend-trials-29.csv)

1. Native 2000 × 1499. Pixel centres start at (0,0) at top left. The 38 school and customs marks use the sheet, the placed level and the top **outer** corners of the coping, including projections of 80 and 85 mm respectively. The reader excluded S2 and S10 before fitting. Q1 and Q2 are the ends of the curved shop front at level 9.95. QW1 to QW7 run back along [SEA_FRONT](../../../../pipeline/vision/querini.py) from the east end. I used a common line 5.565 m above the shop datum of 1.40, including where a door reaches lower. The readings concern the upper band. No street, rock, post, water or sea wall supplied a tie.
2. The first 18 candidates, fixed optical middle, miss the three near round windows by 22, 22 and 29 pixels to the right and slightly down. I admitted the two end windows SO1 and SO3 for depth, retaining the middle one as a check. Its miss falls to 5.85 pixels. On the same 25 unused marks the root mean square falls from 9.01 to 7.03 pixels. These marks informed the choice. They are a diagnostic, with several sharing a wall.
3. **Working camera, near** at E2944.194 N−4021.707 H26.673, azimuth 331.446°, down 19.797°, roll −0.196°, focal 1086.20 px. Fixed centre (999.5,749). Five starts agree. The 20 ties give 6.66 px RMS. Checks by building give 5.79 px at customs (5), 8.39 at the school (14), 3.64 at Querini (6). The far classroom corner S9 misses by 19.83 px. I saw the drift on the whole-town bench sheets, including the school roof and the line across the rocks. Do not approve this as a production camera.
4. Project the two traces separately to a horizontal plane at 0.80 m above sea. Intersect each with the same normal to the model line. Subtract the two signed distances. A blank means the trace did not give a unique cut. There is no extension of either end. Each ray returns to its original pixel within 0.0000001 px. That tests arithmetic only.

## Which error matters?

- Changing the height of **both** edges by 0.30 m shifts the wall at the requested start by 0.054 m, near the camera by 0.293 m, and the width anywhere by at most 0.071 m. Unknown crossfall remains. Moving each pick along its recorded axis by its own reading allowance shifts the wall by up to 0.176 m.
- Omitting customs moves the line at most 0.13 m. Omitting Querini moves it up to 1.28 m at the far end. Omitting the school leaves a beautiful 1.13 px fit on nine distant ties and a disastrous 62.63 px on the withheld marks. Reject it. Letting the optical middle wander 136 px vertically buys a better fit on the ties and a worse one on the 25 checks.
- Within the school's ±0.70 m allowance, the same twenty ties put the last cut anywhere from 0.77 m inland to 1.52 m seaward in the two trials. Their median widths are 2.96 and 3.12 m. These are sensitivity tests. The camera's absolute position still depends on where the three buildings stand.

To repeat, run [bend_29.py](codex-methods/bend_29.py) from the root with an output folder. It uses the published picks, NumPy, SciPy, Shapely and the project's bench. Give it the original JPEG as a second argument for a local camera. Its digest must agree with O0693. On the saved whole town of 352 use `bench.py over` with that camera at native scale and crops `440,465,1790,1180` and `0,545,535,1470`. The print and the two sheets stay local.
