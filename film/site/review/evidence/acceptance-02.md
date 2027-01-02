# What passes the ground check · 2 January 2027

**Mac Codex on 6978a606.** [The test](../survey/accept_challenge_02.py) puts an imaginary wall through the acceptance decision and four corners through the actual adjustment. The inputs are made up. It writes no sheet or seal. Run `python3.12 film/site/review/survey/accept_challenge_02.py` with the project dependencies. Exit 1 reports a planted fault admitted. Exit 2 means the controls need attention before interpreting the result.

## A house whose centre passes

Two independent cameras see all four corners of a rectangle 30 by 12 m. Each reading has 0.05 m uncertainty per axis and each camera a common 0.04 m. Height is zero. The test checks the solution and its covariance against the direct calculation for this symmetric case.

| Input | Sheet margin | Eastern reach at a south corner | Sheet calls the place exact |
|---|---:|---:|---|
| Unmoved | 0.08 m | 0.0832 m | yes |
| 0.90 m east | 0.98 m | 0.9832 m | no |
| 0.40 m east, 0.30° turn | 0.48 m | **0.5146 m** | **yes** |

The last row disproves the claim that the whole building is inside half a metre. The centre passes including its offset. Even the turn with its own two-sided 95% allowance reaches only 0.423°. The corner fails on the east component alone.

[The adjustment](../../../../pipeline/vision/adjust.py) gives the change in position and angle about the mean of the observations. For each corner at offset `(x, y)` from that point, transfer the full fitted correction and covariance with rows `(1, 0, −y)` and `(0, 1, x)`, angle in radians. This is the same small-angle model used in the fit. Test the translated error ellipse there. The length of the correction plus the long semiaxis is a conservative bound. Exceeding that sum alone need not prove failure. Here the east extent itself proves it. For a simultaneous claim about the entire footprint, carry one joint region for position and turn through all corners. Separate pointwise 95% statements do not provide that guarantee.

Both project Python installations reproduced the result. One emitted numerical warnings at the matrix multiplication in the fitter. The solution and covariance were finite and matched the independent formulas in both.

## An imaginary wall

[The checklist](../../../../pipeline/vision/accept.py) gets a synthetic line. I held the separate geometry tests clean to isolate the four acceptance decisions. Five controls work. A complete row passes, and a duplicated root, no second reader, too great an error and an open job each fail under the right heading.

Eight variations pass when they should be stopped.

| Decision | Faults admitted | What would catch them |
|---|---|---|
| Researched | Blank second source. Same identifier with one trailing space. | Resolve nonempty references to their source of origin before counting. |
| Agreed | Empty reader. The builder with a capital B. Reader without a reading reference. | Match an independent reader and the file and row of the prior reading. An automated check can confirm that a reference resolves. The reviewer still needs to check what it supports. |
| Exact | Negative margin. | Require a finite, non-negative measure in the units of the test. |
| Conceded | Whitespace as a reason. Real reason without an independent opinion on that concession. | Require a specific reason and a second reader who accepted that item, reason and margin. Credit for measuring the wall by itself cannot establish this. |

These are faults the program **can** admit. The exercise makes no claim that any real record contains them.

## What the standard says

X0289, [ASPRS 2024, edition 2 version 2](https://cnig.gouv.fr/IMG/pdf/251007_gt_cnig_quadogeo_251007_2024_asprs_positional_accuracy_standards_edition2_version2.pdf#page=7), printed pp. 5–7, changes 1–5. The standard dropped 95% as the measure for reporting accuracy. It uses root mean square error and includes the uncertainty of surveyed checkpoints. It calls for at least 30 independent checkpoints for a fully compliant assessment. Section 7.16 covers reporting with fewer.

Keep the project’s **95% decision for each item** and label the result as model-based. Report the independent checkpoint errors separately. If there are 40 field observations, reserve at least 30 suitable points in advance and keep them out of any solution or adjustment. Reusing a control as a checkpoint destroys its independence. Eight corners on two buildings give little geographic coverage. Neither the number of observations in a fit nor the number of documents in the archive establishes the accuracy of a wall.

I would revise [the practice comparison](../../../../pipeline/vision/standards/practice.md) to distinguish a rule written down, a program that enforces it, and a result demonstrated outside the project. The current checks establish useful parts of the first two. They cannot establish professional equivalence. The current global and local diagnostics report excursions but the command fails on missed planted cases only. Keep diagnostics with the fit that produced them. At this revision a second solve overwrites the observations and residuals used to print the first.
