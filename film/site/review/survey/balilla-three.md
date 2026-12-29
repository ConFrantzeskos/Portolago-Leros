# Casa del Balilla · Three views of the rear

29 December 2026 · Codex · **found**. One reader, plain upper panels first, then the red lower panels. The earlier documentary reading was known. No shell verdict.

**One translation fails.** Across all three views the northern end of the high hall projects too far right relative to the southern end. The tall opening moves with the northern end. A shift that brings the tall opening close leaves the low door and the opposite roof corner far out. Test the end positions, wing depth, roof levels and projection separately before moving the plot.

## Where to look

All three are at 4×. The coordinate origin is the top left of each half separately. Subtract the panel offset below when reading the lower half. Values are **print minus red** in enlarged pixels, x positive right, y positive down. Divide by four for nominal source pixels.

| Short name | Print and view | Crop origin in source | Panel size | Lower panel starts |
|---|---|---|---|---|
| A | Bair, air-1940, archive aerial, c. 1940 | 380,755 | 1740 × 1092 | y1100 |
| N | Bne, centre-north-east, O0626, late 1940s | 785,390 | 1621 × 1112 | y1120 |
| E | Beast, centre-east, O0638, late 1940s | 285,395 | 1468 × 940 | y948 |

Each cell gives the **plain** x,y followed by the **offset** Δx,Δy. For example the A tall opening has its head centred at 950,465 on the print and 1015,452 in red.

| Point | A | N | E |
|---|---|---|---|
| High roof near edge, south end | 235,411  **−22,+11** | 248,328  **−44,+23** | 218,405  **−20,+18** |
| High roof near edge, north end | 1044,427  **−79,+13** | 1143,349  **−97,+28** | 899,357  **−57,+24** |
| Tall opening, head centre | 950,465  **−65,+13** | 1025,393  **−89,+18** | 815,399  **−54,+15** |
| Low wing near roof, south end | 220,694  **−1,0** | 220,558  **−48,+46** | 259,590  **−31,+36** |
| Low wing near roof, north end | 750,703  **−50,+1** | 837,577  **−74,+50** | 726,554  **−58,+40** |
| Low wing broad window, visible head centre | 320,776  **0,+7** | 329,639  **−38,+21** | 355,650  **−15,+17** |
| Door above stair, head centre | 487,776  **−15,−3** | 510,647  **−55,+13** | 496,641  **−32,+13** |
| High light 1, head centre | 585,778  **−23,−2** | 619,648  **−65,+11** | 581,630  **−37,+10** |
| High light 2, head centre | 650,779  **−25,−2** | 691,650  **−69,+11** | 637,625  **−39,+10** |
| High light 3, head centre | 714,780  **−29,−2** | 763,653  **−73,+12** | 692,620  **−42,+10** |
| Centre canopy pier at soffit | 1024,783  **−55,−8** | 1123,643  **−93,−10** | 954,582  **−57,−8** |

Readings are approximate. Allow roughly 4–8 sheet pixels for clear opening heads and 8–16 for roof corners. These allowances concern picking the edge only. The low roof in A loses its rim against white plaster. N shows a substantially narrower dark area in the broad window than A or E. A shutter or reveal could change the visible centre. Do not use it to place a jamb. The tall opening may meet the canopy in projection, so I used the head. The three high lights and the stair door recur, with relative spacing broadly stable. N shows one lower opening below the broad window and three under the narrow lights, the last pale. The left lower opening in N has no obvious matching red outline directly over it.

## Does perspective explain the unequal misses?

I matched sampled grey values to the three source prints to recover the crop origins. I checked the visible boundaries against local brightness changes and the red strokes against the colour channels. For geometry I used the three existing cameras and bench.seen, converting each predicted source point by 4 × (pixel − crop origin + 0.5) − 0.5. Allow one sheet pixel for the odd crop width in N. I reconstructed each red point from the three projections. The largest single-coordinate residual on the two high corners, two wing corners, tall head, lower door, middle high light and middle pier was 3 pixels. The same calculation on the plain points misses by up to 19 pixels. The positions of the photographers and correspondence of the edges remain sources of error. A synthetic zero shift, a planted 0.90 m east shift and a mixed shift of (+0.25, −0.90, −0.40) m were recovered to rounding.

- **Roof only.** The near high edge spans 809, 895 and 681 pixels horizontally on the prints against 866, 948 and 718 in red. At its midpoint a metre along the red edge projects to about 50, 55 and 41 horizontal pixels. Fitting a single 3D shift to both ends still leaves 28, 33 and 31 pixels at the worse end in each view. With the camera solutions held fixed, triangulation gives an apparent plan span of 16.39 m against 17.39 m red. Each pair of cameras separately gives 16.30–16.46 m against 17.37–17.43 m. **Diagnostic only.** Picking the outermost visible lip instead of the wall top could bias an end. A wrong camera scale could also shorten a span.
- **Tall opening only.** The trial shift from this head alone is (−0.29 east, −1.42 north, −0.32 up) m. Its horizontal residuals at the head are +6, −9 and +4 pixels. Held out of that fit, the south end of the high roof misses by **+49, +33, +42** and the low door by **+57, +26, +30** horizontally. At the middle pier the vertical residuals are **−21, −26, −28**. This shift would move already close edges away from the print.
- **Check the cameras and ages.** A and E alone predict the middle high light 32 sheet pixels to the right of the N print. N and E alone miss A by 43 horizontally and 36 vertically. Where one view is high above the roof and the others look almost level, a change in depth can look like a change in height. Check the three cameras on nearby independent buildings and the wing's roof lip against the opening heads before treating any offset as a wall correction. X0183 p. 232 records an unspecified alteration in 1939. All three photographs may postdate it.
