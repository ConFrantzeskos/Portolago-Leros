# How many photographs of the jetties?

**Count O0338, O0287, O0288 and W0120 as one construction view. Count G0047, O0665 and W0114 as one later view from the timber deck.** The first set shows the thin jetty. The later view does not put a second pair of ends on it. The distinctive boats, the fronts and the damage match within each group.

## Prints compared

I checked the originals against the catalogue and the builder's digest list. X0119 is O0338 and X0118 is O0287. O0288 cites O0287 and O0665 cites G0047 in the [builder's list](../../../../../research/catalogue/builder.csv). The checks below compare the actual files in the first two columns. No picture is reproduced here.

| First | Second | Differing bits, 64-bit dHash | Matches | Inliers | RMS in second image, pixels |
|---|---|---:|---:|---:|---:|
| O0338 | O0287 | 38 | 1,744 | 1,605 | 0.346 |
| O0338 | W0120 | 29 | 1,876 | 1,091 | 0.944 |
| G0047 | W0114 | 13 | 2,694 | 2,661 | 0.387 |

All three pairs exceed an eight-bit search threshold. I used [the library's difference hash](../../../../../research/twins.py), then SIFT on the native grey images at contrast threshold 0.02. Match the first to the second by Euclidean descriptor distance. Require a nearest-to-next distance ratio below 0.72. Use a projective fit with RANSAC at two pixels in the second image. Count inliers and take the root mean square of their image distances. Matching print features establishes no town coordinates.

**W0120 needs a local check.** The whole-image fit accepts no point right of column 1766 on O0338. It would put the head of the main pier around (786,466) on W0120, beyond the visible end. Restrict the same matches to 1770 < x < 2260 and y > 850 in O0338. Of 119 matches, 98 survive with 0.596 px RMS. The [recorded main jetty](jetties.md) then runs from (611,338) to (772,454) in W0120. Across the widening the same vessel lies against the deck. The isolated small boat between the two landings and the pair below the thin jetty agree too. For the thin jetty use 1400 < x < 1770 and y > 1000. The 88 surviving matches of 98 give 0.656 px RMS. Its ends transfer to (496,404) and (581,456). The common scene and the matching craft support treating these prints as one witness despite local distortion. No second date is established.

**G0047 and W0114.** The same skiffs flank the planked walk, the same building is broken behind them, and the annotation in W0114 sits over the damaged frontage. Do not use G0047's inferred late 1930s date to establish an intact pre-war street or jetty. The correspondence establishes the common view. It cannot give the exposure day. The builder should review the caption and the relationship in its own catalogue.

## Limits of the search

I searched the three catalogues and dossiers by the terms in [the log](../../../../../research/searches.csv). W0020 has too little setting to name the deck. O0357 shows a ship and obstructions at a different berth. The earlier villa card G0036 belongs to the [pre-quay sequence](../readings-02/card.md). The existing search does not put the short town projection, the thin landing, the mooring stub or the north pier on a second independently located image. The [available frame leads](../../../../../research/wanted.md) include MIPI 6131 and the negative runs ME/528 and ME/569. They remain leads. No paid search was made.
