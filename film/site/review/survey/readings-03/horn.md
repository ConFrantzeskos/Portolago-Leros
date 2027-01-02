# Where the plans stop on the eastern horn · Codex · 2 January 2027

**Both sheets run out before the end of the mole.** The earlier drawing shows a short step in the shore. The later one rounds the corner. Neither shows the lost terminal face in full. Keep the **20 m outline** for the horn. The [single wartime mark](mole-east.md) on the far side belongs to a separate test.

[Earlier drawing](../../../archive/plan-1933.jpg) · [Later drawing](../../../archive/plan-1934.jpg) · [24 readings](horn.csv) · [Inland controls](horn-inland.csv) · [Transfer between copies](horn-transfer.csv)

## What the reader could trace

One reader took the water-side stroke of each plan without a model or registration. On A, marks 07 to 09 cross a short oblique face, about 15 m in the fit below. The stroke continues to the bottom of the scan. A separate faint mark near (1149,1038) cannot be joined to it. On B the outer of two strokes turns at B06 and continues down and left. The bands merge at the crop. I inspected the later AIAL reproduction too. Its water-side stroke also continues out of the image.

| Test | Earlier drawing A | Later drawing B |
|---|---:|---:|
| Easting at N −4040 | 2896.60 | 2910.62 |
| Easting at N −4065 | 2893.53 | 2905.71 |
| Last visible point E, N | 2889.88, −4093.66 | 2903.95, −4071.82 |
| Distance from that point to the horn outline | 12.97 m | 10.04 m |
| Distance north of the southernmost model end | 41.94 m | 63.78 m |

The gap between the lines at N −4065 is **12.18 m**. The earlier step A07 is 26.57 m from the [wall](../../../../../pipeline/vision/canon/edge.toml) on the approach. It lies well north of the [model horn segment](../../../../../pipeline/vision/canon/land.toml). Do not count it as a measurement of the end. Each row gives distances to three finite features, including those the mark never reached, so a near approach cannot stand in for a terminal match. I would retain the difference between the two designs. The available registration cannot put the whole difference down to construction.

## Registration and its limits

The dates in the file names refer to two designs. [The source history](../../evidence/balilla-sources.md) warns that the decree dates do not date the sheets precisely. These designs can share earlier survey work. I used the inland marks and the independent [O0337 frame](plan-check.md) to place them. No point on the horn, the model or the modern harbour entered either fit.

Start with native coordinates u,v in the tables. Subtract 0.5 from both to get x,y at pixel centres. For A the first matrix takes 1280 × 1048 scan coordinates into the coordinate system of O0337. For B the second takes 2052 × 1532 crop coordinates into the same system. X,Y may fall outside the actual slide for A. Then use the [published rotation and scale](plan-check.md#coordinates-and-error).

```
A   X = 1.743729986 x + 0.043029434 y + 216.608111128
    Y = −0.043029434 x + 1.743729986 y − 55.995617286
B   X = 1.072118326 x − 0.002959726 y + 395.445680294
    Y = 0.002959726 x + 1.072118326 y + 23.664049249
```

**A.** The original controls for the earlier fit were unavailable. I used ten inland correspondences obtained from the two original plans before comparison. B1 and B4 are distinctive building corners, J1 a street jog, X2–X5 the mean of four kerb corners at each junction. X2 and X3 share one street. The reader marked identities B2 and B3 as tentative and X1 as likely to have changed. I excluded those three by identification. X1 would miss by 47 m and B3 could not be transferred reliably to O0337. The registration uses all seven distinct marks without clipping.

To pass these seven later-plan marks to the slide, use the [same local search](plan-check.md#transferring-the-original-six-marks-without-a-second-choice) with a 95 px square enlarged to 97 px, a ±60 px search and the book plate offset (10,14). The similarity fit gives 3.93 m RMS. Leave one out and predict that point from the other six. RMS is **6.44 m**, worst 13.33 m at the far west corner B1. Omitting B1 moves the extrapolated horn marks up to 5.91 m. The northern controls do not surround the horn.

**B.** Correlation directly along the smooth stroke gives nearly tied peaks and fails at the cut. Instead I used 15 surrounding patches away from the trace. The table gives their centre coordinates x,y in the cropped later print with upper left pixel centre (0,0). Search as above with ±55 px and keep peaks at least 0.40 with an advantage of 0.05 over the next peak outside the central 11 px square. Fit one rotation, scale and translation. Residual RMS is 1.76 slide pixels. The predicted positions fall within three columns of the slide stroke's darkest point in a ±8 px row search. Using 81 and 111 px patches changes the marks by at most 0.90 m. Allowing a general affine transform instead changes them by up to 1.41 m.

The pixel doubts in the table concern tracing the chosen stroke. The image transfers share the six-corner frame check of **5.11 m RMS, 9.82 m worst**, with unknown overlap with its old controls. These numbers cannot be combined as independent evidence. A measured point, an uncropped works drawing or a separately registered vertical could reopen the limit.
