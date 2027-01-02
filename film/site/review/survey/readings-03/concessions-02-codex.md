# The quay, the ground and nine images · Codex, 2 January 2027

**Keep the quay at 0.80 m as an estimate. I cannot sign ±0.30 m.** The post in the later picture gives a useful ratio. Calling it a railing post and giving it a height are two further assumptions. My [return on the twelve rows](concessions-02.md) follows. All allowances are in metres. The owner still has to see the exceptions.

## The check at the timber jetty

A reader who had no model heights marked [G0047](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-24.jpg) before calculating a ratio. I checked the original afterwards. I knew the proposal. [Nineteen image marks](quay-posts.csv) use the top left edge of the 894 × 600 image as origin, right and down positive. Pixel centres begin at 0.5. [W0114 and O0665](jetty-prints.md) repeat this view. The 1944–49 date is inferred.

At u ≈ 49 the pale upright measures 366.5 − 345.5 = 21 pixels. The masonry face measures 384 − 367.5 = 16.5 pixels, using the last mottled stones either side of the dark patch. The ratio is **0.79 upright** at equal local scale. Only the neighbouring stones fix the likely waterline. Reflection of the foot and crown about row 384 would put them near 401.5 and 422.5. Both fall in the streak at 392–425. Taking its ends literally gives two different waterlines, 379.25 and 385.25. Ripples and blur make this a weak check.

- Put the four pixel errors at opposite extremes and the ratio spans 11.5 / 27 to 21.5 / 15, or **0.43–1.43**. These are sensitivity limits. They carry no joint probability.
- The dark band at 375.5 instead gives 0.38. Treating the shoulder at 352.5 as the top gives 1.18. The large boat hides the foot of the next upright.
- Only after the marks were fixed did I use the builder's [assumed 0.86 m](../../../../../pipeline/vision/canon/land.toml). That gives **0.68 m**. The ordinary pixel extremes give 0.37–1.23 m. The alternative waterline alone gives 0.33 m. The object's identity, its setback and sea level on that day remain unknown. Even a well measured bollard would give no height in railing posts.

| Item | My decision | What the evidence supports |
|---|---|---|
| quay | Strike ±0.30. Concede **0.48** about 0.80 for working use only. | Covers the reported pixel extremes and separate alternative picks at assumed scale. This is the smallest whole-centimetre allowance covering those cases. The earlier photograph supports the choice of centre. Neither exposure establishes a survey datum or a statistical bound. |
| zero | Concede **0.40** common offset. | The fall of the sewer and the two photographs constrain a plausible sea level. The drawings lack a benchmark. Carry the uncertainty once for the whole town. Never add it between neighbours. |
| ground | Concede **0.79** in the flat town, **3.00** on the west hill. | [Hiding blocks of levels](../ground-method.md) tests the surface inside the town. [Omitting single marks](../land-29.md) shows how individual terrace edges can still fail. The west slope has no nearby chain of written levels. Preserve the larger regional limit explicitly. |

Both ground allowances concern the existing surface. If a change to the weight of the quay in the interpolation changes it, check the held-out levels again before carrying these limits over. An observed level line tied to a sea datum would resolve the common offset. A dated section at the jetty would resolve the freeboard.

## The two I.N.C.I.S. sheets

[34 earlier marks](incis-spots.csv) reproduce the literal entries in [the first record](../codex-methods/heights.py#L118). The six street margins and seventeen exterior marks of sheet 28 are lines 118–140, X0002, PDF p. 44, fig. 51, image 527 at 952 × 748. For sheet 29, G0048 at 815 × 600, lines 143–146 give four street intervals and 147–153 seven exterior intervals. A mark of 4.xx means 4 to under 5. The [reading conditions](../codex-methods/heights.md) still apply. Credit the terrain reading only. The two sheets give neither an absolute zero nor a finished floor here.

## The image grid

I sign the following limits for the stated uses. [The seven sets of six](frame-limits.csv) give the original files and worst rows. For each row take the distance between the two printed coordinate pairs. Take the largest of six, then round **out** to the next whole centimetre so the signed number covers the stored check. Last digits can differ from [the original reductions](frame-check.md), which rounded for display. Leave every image transformation unchanged. The checks show relative disagreement, with no absolute survey tie.

| Item | Decision | Scope |
|---|---|---|
| microsoft | Concede **1.41** | M4 gives 1.400084 from the stored pairs. The centres meet the numerical table. Source imagery and overlap with the original controls remain unknown. I cannot sign independent provenance. |
| esri_2021 | Within the 1.50 table at **1.38** on the ground | V12 gives 1.371349. Two acquisitions. [V10–12](grid-check.md) followed discovery of roof lean. All six ground pairs remain. Exclude apparent roofs from this statement. Their maximum needs 6.60 and their mean north shift is 4.33. |
| openstreetmap | Concede **2.89** | J1. Junctions test the road network. An axis through a broad crossing and a mapped routing node can differ. The original controls and photographic ancestry are unclear. Never place a building by it alone. |
| plan_1934 | Concede **9.83** | P2. The intended villa B corner disagrees with the modern footprint. Plan transfer, corner identity and construction changes are inseparable here. The discrepancy alone does not prove a change of design. |
| oblique_1940 | Concede **3.69** | C1 at Customs. Use for roofs with uncertain height. Retain local pavement and kerb checks separately. |
| oblique_1933 | Concede **3.01** | F.66 rim against the later aerial. The later view helped identify four earlier roofs. This checks the comparison at assumed heights. |

## Three changes of scope

- **square_front** and **hotel_front** move to layer 5 with their controls and existing readings intact. Each remains open there for its own façade.
- **mosaic_1943** can use O0633 in place of the smaller copy. Both prints share one negative. Use the [outer twelve](../readings-02/mosaic-transforms.csv) at 3.06227 m per pixel. Their fit is 2.82 m RMS, 3.39 m omitting each in turn, worst reported holdout 5.29. The [five excluded roofs](../readings-02/mosaic.md) reach 11.33 at Customs. I sign **12 m for an identifiable town roof**. The [east face](mole-east.md) takes **51 m**. [Distant shore picks](shore.md) reach **187 m**. Strike 51 as a blanket figure for the bay. The ending in 1938 remains an inference from August 1943.

A comparison against unverified tracing imagery earns no independent source by itself. For a single surviving source record the exception and lower the grade. The new sheet is a record of decisions, separate from the builder's entry of limits and the owner's review.
