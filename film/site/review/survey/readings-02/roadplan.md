# The avenue into the naval base · X0183

**About 8 m is plausible west of the crossing. The only clear pair of probable kerbs lies east of it.** There the inner lines turn round the corners and hold the same spacing for over 40 pixels. At E2450 they are 8.2 ± 1.1 m apart, measured square to the road. The outer pair encloses 14.0 m. The plan gives no material or height for these edges.

| E (m) | Middle N (m) | Original u | North and south v | Span normal to road (m) | What bounds the span |
|---:|---:|---:|---:|---:|---|
| 2300 | −3934.6 ± 4 | 599.5 | 567.7–579.7 | 7.2 ± 2 | Broken line to building wall |
| 2340 | −3928.9 ± 4 | 665.0 | 556.5–571.6 | 9.1 ± 2 | Road margin to stepped wall |
| 2370 | −3923.8 ± 4 | 714.2 | 548.4–562.4 | 8.3 ± 2 | Possible margin to end of stepped wall |
| 2400 | −3914.5 ± 4 | 763.3 | 533.4–546.4 | 7.4 ± 2.5 | Inner limits of two broad bands of ink |
| 2450 | −3894.1 ± 3 | 845.1 | 498.9–513.3 | 8.2 ± 1.1 | Probable kerbs |

The first four spans are trials. At E2300 the line at v562 closes the long outline to the north. Taking that line instead gives 10.8 m. At E2340 the faint stroke at v567 would give 6.3 m, but it breaks up. At E2370 the bend and several marks coincide. At E2400 the heavy northern line follows the triangular garden. From it to the opposite plot edge is 12.4 m. The middle changes little if both outer lines are used there. None of these four sections establishes a separate kerb along the southern wall.

## How to repeat the reading

Printed p. 231 is PDF page 257 counting from one. The plan at upper left is image 9617, 1005 × 1285 pixels. [Marks](roadplan-marks.csv) use its top left as origin, right and down. I traced the lines along the road and checked dark bands in neighbouring columns, allowing for the slope. Width is the difference in rows times 0.61015 divided by √(1 + slope²). Decimal pixels retain the interpolation.

Four 150-pixel square comparisons put the registered 990 × 1268 crop at (6,8) in that image. With x = u − 6 and y = v − 8 the existing fit is

    E =  1939.44591 + 0.61014261 x − 0.00279746 y
    N = −3587.80568 − 0.00279746 x − 0.61014261 y

Three fitted building centres miss by 0.93 m RMS. Six withheld centres miss by 2.72 m RMS, worst 4.87 m. The middle allowances include registration and uncertainty about which line to use. Width allowances cover the chosen edges. They are working margins. Registration error moves the sections together.

- **What** · Five readings on way 303513038.
- **Sources** · X0183, Martinoli and Perotti, p. 231, Gonià plan after 1934.
- **Sheets** · Land, streets, verification and the existing naval plan registration.
- **Seen by** · One independent reader.
- **Inferred** · Road middle and western boundaries. The sheet records a plan.
- **Needs** · An independent view of both kerbs west of the crossing.
