# Where the three views part · 29 December

**W1 and W2 can stand. Hold W3.** I compared the [aerial reading](bend-29.md) with [Antigravity's E120](../evidence/seawall-layer2-antigravity.md) after writing up the former. The two lower views and the aerial agree where the drift begins, near E2866 N−3976. They give different curves by the school.

[Same cuts across all three photographs](seawall-comparison-29.csv) · [E120 rays at three heights](seawall-rays-29.csv) · [From the old stations to the present ones](seawall-stations-29.csv)

## Put the cuts in the same place

The two 2005 columns in E120 put different points in the same row. I took each of the 15 grid readings separately, found its own nearest point on the arc, then cut the O0693 traces on that normal. The left set of eight belongs to E0051, the right set of seven to E0050. Reprojection from the published camera figures puts the tree reading at (320,1140) in E0051, outside the frame in E0050. It is beyond the aerial trace too. I have checked the arithmetic of E120 here, without claiming another reading of those two prints.

Out from the model in metres, positive seaward. East and north are on the model. The last column moves just the outer edge to the 2005 reading while **holding the aerial kerb still**. This tests a proposed edit across two dates. It is no estimate of the actual 2005 width.

| View | Station | East | North | 2005 out | Aerial out | Aerial width | Width if only wall moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E0051 | 437.12 | 2865.84 | −3976.11 | −0.73 | −0.71 | 3.05 | 3.03 |
| E0050 | 442.55 | 2870.65 | −3978.63 | −0.62 | −0.69 | 3.05 | 3.12 |
| E0051 | 478.70 | 2900.92 | −3998.19 | −1.19 | −0.22 | 3.09 | 2.12 |
| E0050 | 479.72 | 2901.65 | −3998.90 | −1.04 | −0.17 | 3.12 | 2.25 |
| E0050 | 491.99 | 2909.47 | −4008.34 | −2.27 | +0.20 | 3.09 | 0.62 |
| E0051 | 499.06 | 2913.10 | −4014.40 | −2.36 | +0.43 | 3.06 | 0.28 |

At 499 the two readings differ by 2.79 m. Changing only the height at which the ray from E0051 strikes the horizontal plane, from 0.80 to 0.60 or 1.00, leaves its point 1.85 or 2.88 m inside the curve at its **new** station. It is worth checking both the camera and the date of any work on the walk. The aerial solution is itself sensitive to the school's level. A second reading of the **inner** edge of the footpath in each 2005 view would distinguish a displacement of both edges from a narrowing of the walk. Please return native pixels for the two edges and the nearby post feet, particularly from E2901 N−3999 to E2913 N−4014.

## Check the built object too

On the town of 352 a horizontal cast from the water against the actual seafront face at z0.75 and a vertical cast 80 mm behind it both hit at all 561 quarter-metre cuts from station 370 to 510. The face is within 0.25 mm of the arc and the top reads 0.82 m throughout. A metre of misplacement cannot come from drawing the arc as chords. [Probe](codex-methods/inside_29.py).

## The three earlier questions

My [earlier stations](wall-check.md) started farther west along the continuous 2024 trace. The two station counts differ here by about 262 m. The grid is safer.

- **W1**, E2533 to 2536 N−4014 to −4010, old 340–345, now 77.93–82.93. E120 has both E0049 and the older high view on the coping at 80. I accept those over the doubtful margin of rock.
- **W2**, E2806 to 2811 N−3953 to −3954, old 635–640, now 372.95–377.96. I accept the opposing views on the coping. Neither satellite margin here is clean enough to displace it.
- **W3**, E2892 to 2904 N−3992 to −4002, old 730–745, now 468.01–483.13. The two satellite traces fall 0.53 to 0.82 m **out** on these four cuts, each marked rock or face unresolved. They do not decide between the three camera solutions. No shift of the wall, road or kerb follows from this page.

Run [seawall_29.py](codex-methods/seawall_29.py) from the repository root with the same output folder after [bend_29.py](codex-methods/bend_29.py). It reads the rounded working camera, the E120 coordinates as printed, the two old traces and the present arcs.
