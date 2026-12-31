# Casa del Balilla · What does the south width include?

31 December 2026 · Cloud review of `93497f1` against the 13:10 brief at `5dfe6da`

**The east wing exists. A second strip of 3.68 m does not fit the photograph.** Keep the built return for now. The 17.50 m comes from the brief. I have not read the dimension line on O0697.

## Where to look

On the [aerial](../../archive/aerial.jpg) go to the bottom centre, between the customs house and the palm. The view looks west. South is left. Three small dark lights in a row, a door and a broad opening belong to the lower storey. Immediately above them runs a dark roof. At its right edge the roof gives way to a paler, lower canopy over two open bays. Those bays must stay open.

I read the print at native size and enlarged the rectangle from (400,780) to (780,1020) four times without smoothing. Before looking at the model I picked the two near corners of the dark roof at (435,930) and (567,931), with about 3 px uncertainty. In the original, take the median grey along columns 485–520, then 535–555. The change from white wall to grey roof is at row 899 in both runs. The change back to white is at rows 930 and 931. This is a roof **31–32 pixels deep in projection**. The white band above it is the exposed wall of the hall. Including the wall in that depth counts the vertical drop as floor space.

The [1933 perspective](../../archive/balilla-1933.jpg) shows a lower return beyond the high side wall at the far right. Its size cannot be recovered from that outline alone. The [catalogue](../../archive/list.csv) gives conflicting dates for the aerial. I use the camera name only as an identifier.

## Test the extra strip

[The model](../../../../pipeline/vision/unbuilt.py#L902) sets the hall between −1.13 and 7.58 m, the rear wing between 7.58 and 12.69. They span 8.71 + 5.11 = **13.82 m** at the south. Keep the hall, station, footprint orientation and 5.21 m coping level fixed. Substitute 16.37 for 12.69 at the back to try an overall 17.50 m. Count the same 80 mm of coping each time.

| View and mark | Read x, y | Current x, y | With extra strip x, y | Miss now → trial, px |
|---|---|---|---|---|
| Aerial, south | 435, 930 | 430.7, 933.4 | 422.3, 961.8 | 5.4 → 34.2 |
| Aerial, north | 567, 931 | 567.4, 935.3 | 561.1, 963.8 | 4.3 → 33.3 |
| O0626, south | 839.6, 529.1 | 845.0, 529.3 | 840.7, 537.2 | 5.4 → 8.2 |
| O0626, north | 993.9, 533.9 | 996.3, 532.8 | 995.9, 540.9 | 2.6 → 7.4 |
| O0638, south | 349.4, 542.1 | 350.2, 543.8 | 358.3, 549.9 | 1.9 → 11.9 |
| O0638, north | 466.1, 533.1 | 468.1, 533.6 | 478.8, 539.2 | 2.1 → 14.1 |

[Reproduce](codex-methods/balilla_width_31.py) with Python, NumPy and Pillow. Errors are straight distances to each mark in original pixels. The other two pairs are [29 December readings](balilla-marks-29.csv), LS and LN. They helped shape the model and cannot independently validate it. The original O0619 request returned HTTP 403. I left the other two prints on that host alone. No new reading of those three prints is claimed.

**Could the height account for it?** Give each corner its own best height between 3.00 and 8.90 m, in 1 cm steps. On the wider trial the aerial needs 8.20 and 8.41 m and still misses by 16.2 and 8.5 px. O0626 wants 5.80 and 5.71 m. No common height reconciles those views at the fixed stations. The present roof also misses the aerial by more than my picking allowance. At 13.82 m the aerial prefers 5.50 and 5.65 m, O0626 prefers 5.23 and 5.13. That residual merits checking before deciding centimetres.

## A different pair of endpoints

The front of the arcade is at −3.566 m. The landing projects 1.05 m beyond 12.69. Their separation is **17.306 m**, 0.194 m short of 17.50. This is a projection of two different sections. Neither extremity reaches the south corner. Read the witness lines on the siting plan. If they both terminate against walls at the south, discard the landing explanation and record a possible change between design and execution. A drawing of an earlier design can be right even when the completed building differs.
