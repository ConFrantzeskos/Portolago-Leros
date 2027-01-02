# Street 19 · 29 December · ground check

**Keep the two stones. Recheck the height sent to the footpath.** At afd5347 the same hotel can have an arcade at about 1.00 m and a neighbouring walk at 1.30 m. This discrepancy appears in the placement code. I measured a reduced numerical case below. It needs checking on the assembled mesh.

## Where the level changes

- [town.py 2040–2066](../../../../pipeline/vision/town.py#L2040) removes each portrait pavement and supplies the building’s level as the target for the surrounding street. The hotel and cinema have no climb term. Their targets are the room floors, **1.30 and 1.45**. The [hotel arcade](../../../../pipeline/vision/hotel.py#L122) at the tower is 0.296 m lower. The [cinema portico](../../../../pipeline/vision/cinema.py#L149) is 0.284 to 0.120 m lower.
- [Network.level](../../../../pipeline/vision/streets.py#L371) takes precedence in a 2.6 m band. It subtracts the kerb, the four millimetres of clearance and the fall. The walk adds back the kerb and fall. Away from ends and transitions that leaves **room level minus 4 mm**. The last overlapping building wins. The earlier call to field.paved cannot preserve the relative heights there. The Mercato already passes an array of pavement levels.
- Where a building has surveyed street points, try a pavement array in the band and keep the internal floor datum for thresholds and foundations. Check the separate scalar filter for footings at [town.py 2198](../../../../pipeline/vision/town.py#L2198). Test both orders where the two bands overlap. Then section the final walk and tile surfaces across the openings. The [9 mm joint](shell-code-29.md) alone cannot explain a quarter-metre step.

## Reduced case

I used the two canonical outlines as keep, on the real street network in x2500–3000, y−4050…−3650. The local field was a 1.25 m grid at (2670, −3955) to (2810, −3840) exclusive. Started flat at 1 m, applied the two scalar floor constraints in hotel then cinema order, used town.soft and evaluated grade plus the walk expression at points marked walk. Coordinates below are on each measured sheet. Heights are absolute metres. Local floor is the nearest arcade law continued to the probe. The measured neighbourhood is canon.pavement. The full town uses mesh outlines and other buildings, so the last column shows the effect of the code in this test.

| Probe | Local floor | Measured neighbourhood | Street test | Street above local floor |
|---|---:|---:|---:|---:|
| Hotel (10, −3.92) | 1.124 | 1.135 | 1.297 | 0.173 |
| Hotel (32, −3.88) | 1.019 | 1.027 | 1.294 | 0.275 |
| Hotel (40, −2.45) | 1.004 | 0.998 | 1.295 | 0.291 |
| Cinema (4.12, −1) | 1.181 | 1.167 | 1.442 | 0.261 |
| Cinema (4.12, 10) | 1.252 | 1.249 | 1.444 | 0.192 |
| Cinema (4.12, 21) | 1.324 | 1.320 | 1.447 | 0.123 |

## What else passed or failed

1. At the halfway station of every named stone line I intersected a 2.6 m normal with the actual polygons and sampled stone height. Both shop blocks and both side streets give **0.15 wide, 0.08 high, 0.38 gutter**. The market gives **0.32, 0.13, 0.90**. All four street shapes valid, no gutter area outside the road. Near the ends of the open runs height blends for 4 m, width switches outright at the limit. The walk uses 0.32 everywhere to begin the crossfall. On narrow stones the resulting flat strip is 0.17 m, about 2 mm of fall.
2. [canon.pavement](../../../../pipeline/vision/canon.py#L237) matches 21 of the 22 written marks with allowance at most 0.10 m to within 0.5 mm. At **(2716, −3821)** it returns **2.094325 m** against **2.15 ± 0.03** on [land line 48](../../../../pipeline/vision/canon/land.toml#L48). The near correction follows the exact solve and can disturb it. Constrain the final surface or reapply the marks after the near correction.
3. The same cache stores the first reach and floor calibration for every subsequent call. At the first high-precision mark, default then reach 5 gives 4.6300 then 4.5838 m. Reverse the calls in a fresh process and the results are 4.6300 then 4.6762. I found no non-default caller in production. Key the cache or remove the options. Network.stone works with arrays. A scalar pair raises AttributeError on Point.shape. Its callers here pass arrays.

State checked on the functions and a reduced grid. No pictures drawn or geometry edited.
