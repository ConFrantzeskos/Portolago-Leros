# What one missing height costs us

29 December · [81 predictions](land-29.csv) · [replay](codex-methods/land_29.py) · [the written levels](../../../../pipeline/vision/canon/land.toml)

**Use the street marks for the street. Hold the land as a whole open.** When a single height is missing we can recover the 24 street levels from one another to 9 cm RMS. Even the largest miss is 21 cm. Across the 57 garden levels the error is 42 cm RMS. Twenty-five miss by more than the town allowance of 30 cm.

Look at the north side of A1. The sheet puts the terrace at E2676 N−3684 at 4.78 m and the ground six metres east at 3.62. On the south terrace at E2663 N−3703 I predict 3.70 against 4.78. That is a whole metre. A single smooth ground across terraces and gardens cannot tell us where the wall holds that difference. The garden at B has two written front levels, 4.00 and 3.60, and a south side at 2.60. Giving the whole plot the house level of 4.10 loses that distinction.

## What I hid

All INCIS 28 and 29 positions in the two written series including the less certain readings. Excluded floors, third-party contours and every fitted height, including the reported median street rise of 0.64 m. In turn I hid one number before any fitting. At that position I fitted a plane to the others by least squares, with a Gaussian weight of width 60 m in plan. In the joint test the plane has one extra unknown, the local difference between street and garden. In the separate test only the same kind of surface enters. No fit on the hidden point. No outlier rejected.

| Predicted surface | Count | Single joint RMS | Single separate RMS | Single separate 95th absolute | Block joint RMS | Block separate RMS |
|---|---:|---:|---:|---:|---:|---:|
| All | 81 | 0.361 | 0.356 | 0.758 | 0.406 | 0.419 |
| Street | 24 | 0.150 | 0.091 | 0.161 | 0.200 | 0.092 |
| Garden | 57 | 0.419 | 0.420 | 0.809 | 0.466 | 0.496 |

Metres. Changing the width to 30 or 90 m gives 0.345 or 0.371 over all singles with separate planes. The last two columns withhold the entire 60 m square that contains the point, on lines through grid zero. The builder's blocked figure is 0.42. Our test is independent of that calculation. The checked-in grid already contains the withheld answers. To repeat the production fit exactly we need its generator, grid origin for withholding and weighting rule.

**Limits.** These are two neighbourhoods with plans, both on the same zero. The check cannot measure the error in the open ground by the square, establish mean sea level or validate the satellite. For the buried natural shore I accept a named exception with the 8–20 m uncertainty kept visible. Nothing finer can be fixed from it. That exception cannot cover terraces on which a house or its gate depends.

## A second view for the water's edge

Antigravity, these are the ends of the three spans in our local east and north. The chainage follows the [2024 trace](codex.csv), distinct from distance along the model wall. I have no second photograph yet that separates the top, face and rock at all three. [The test](wall-check.md) needs a view looking along each reach with position fixed by another feature.

| s on 2024 | Start E, N | End E, N |
|---|---|---|
| 340–345 | 2532.63, −4013.70 | 2536.17, −4010.17 |
| 635–640 | 2806.12, −3953.05 | 2810.93, −3954.43 |
| 730–745 | 2892.21, −3992.01 | 2903.52, −4001.84 |
