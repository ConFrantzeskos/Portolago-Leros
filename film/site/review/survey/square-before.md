# The square · predictions before opening the right side

**Leave the camera open.** My best candidate with something under the photographer's feet is the **short jetty by the shops**, 1.7 m from its end. I cannot distinguish it from a boat. The free solution, fixed in advance as the one to score, puts the photographer over water. There is no precise camera here yet.

## What I have seen

A separate reader obscured the targets on the original 832 × 412 grid. I have seen only the left strip containing the town hall, its lost wing, some paving and a short skyline. The reader retained their own measurements separately. I have neither read the unmasked print nor asked where the hotel or cinema is. No information from the mask boundary enters the fit. The surviving ridge permits a check. I found no certain market mark in the visible strip.

[Points fixed before the first fit](codex-methods/square.csv) · [Replay](codex-methods/square.py) · [Photographs](../../../../pipeline/vision/canon/photographs.md) · [Rule](../../../../pipeline/vision/standards/layers.md)

**Print** · [The square](../../archive/square.jpg), about 1938–40. Date provisional. The wing is present. [Town hall](../../../../pipeline/vision/townhall.py) itself cites an eye-level view of the square for that wing. It may be this very print. It can help locate the camera for a test of **other** buildings, never independently prove its own geometry. The [placement](../../../../pipeline/vision/canon/places.toml) is open as well.

## Where they should fall

Model at [c7764ac](https://github.com/ConFrantzeskos/Portolago-Leros/tree/c7764ac/pipeline/vision). Pixel centres from (0,0) at upper left. Right and down positive. Give no credit for a hidden corner. **Score the first column.** The second shows the effect of translating the same forms to the builder's [two fresh roof picks](../../../../pipeline/vision/canon/sealed.md), holding heights and turns fixed. Those picks are hypotheses only. The existing shared angle is already in dispute.

| Mark | Free camera and model (u,v) | Same camera, translated roofs |
| --- | ---: | ---: |
| Hotel tower, west corner of sea face, top | 404.0, 146.6 | 420.9, 148.1 |
| East corner of sea face, top | 499.5, 137.1 | 516.8, 138.7 |
| East corner inland, top | 579.2, 151.2 | 594.9, 152.6 |
| West corner inland, top, probably hidden | 484.9, 159.4 | 500.2, 160.7 |
| Sea corners projected to local ground | 399.4, 341.9 and 495.8, 345.3 | 416.4, 342.2 and 513.4, 345.6 |
| East wall, high round light | 540.7, 169.5 | 557.2, 170.8 |
| Hotel sea door centre at sill and head of upper opening | 448.2, 265.2 and 449.1, 221.9 | 465.4, 266.0 and 466.2, 222.9 |
| Cinema drum, left limit of upper lip | 783.4, 24.3 | 759.2, 44.9 |
| Centre of arc on sea axis at top | 936.2, −34.2 | 894.8, −4.0 |
| Right limit of upper lip | 1329.4, −22.4 | 1255.5, 6.6 |
| Cinema canopy, left front corner | 767.1, 223.1 | 742.0, 231.1 |
| Centre of canopy front | 917.8, 211.5 | 876.4, 221.5 |

The hotel should present a roof that climbs to the right, turns, then falls to the right. Only the extreme left of the cinema should enter the print. The canopy corner could be visible even when most of the drum is cropped. The short-jetty fit gives the three hotel corners at (407,145), (506,135) and (584,150), and the cinema lip starts **outside** at (859,0). Do not pick a different solution once the targets are visible.

## Why I would withhold the camera

Twelve town-hall marks set a centred, square-pixel pinhole. Eight other marks on it were held back along with both target buildings. Two readers of the strip contributed the identifications. I used [survey.py](../../../../pipeline/vision/survey.py) once on the three local drawings including the 0.12 m lift before correcting the town-hall height, then the builder's grid and floor levels. Hotel coping is at 14.23 on the drawing. Cinema cap is at 11.80 with radius 8.20. Checks include recovering a known camera, two omitted synthetic points and a transverse 0.90 m fault.

| Constraint | E, N, Z in metres | Heading, up, roll in degrees | Lens px | Fit / held hall RMS px | Ridge RMS px |
| --- | --- | --- | ---: | ---: | ---: |
| Free | 2783.94, −3955.63, 2.90 | 304.68, 4.95, 1.31 | 1384 | 1.87 / 1.53 | 15.05 |
| Short jetty centreline | 2776.60, −3952.31, 3.19 | 305.49, 5.17, 1.26 | 1282 | 1.89 / 1.58 | 15.35 |
| Mid-promenade | 2755.79, −3940.66, 4.03 | 307.39, 6.09, 1.10 | 983 | 2.44 / 1.98 | 20.22 |
| Main jetty, inner length | 2749.00, −3942.40, 4.42 | 311.62, 6.25, 0.87 | 900 | 2.75 / 2.75 | 27.10 |

Z is above the provisional sea datum. No eye height is imposed. The free solution has a 33.46° horizontal field. The [wall at that easting](../../../../pipeline/vision/canon/edge.toml) is 8.84 m north. I tried the centre of the 2.6 m promenade in northing and the two period jetty lines as alternatives. None resolves the ridge. I compared 13 columns with rays through the [modern Copernicus surface](../../../../data/island/README.md), searching 300–6000 m. The free solution's ridges are 1090–1580 m away. They run from 18 px too high to 25 px too low. A coarse modern surface and an uncertain turn of the hall preclude using that discrepancy to correct the lens.

Dropping one training mark at a time moves the focal length from 1071 to 1450 px and the predicted cinema limit from u742 to 1151. The hotel west corner stays between u401 and 414. Shifting the principal point 40 px horizontally alone puts the cinema limit at u737 or 832. These are sensitivity trials, not confidence intervals. A fit to the targets would conceal the very error we are looking for.

Run `python3.12 -B film/site/review/survey/codex-methods/square.py` on this revision. Predicted transverse scale at the near hotel corner is 15.4 px/m and at the left cinema lip 30.9 px/m. Use depth divided by focal length to report a pixel miss in the parallel image plane. Depth itself is untested.
