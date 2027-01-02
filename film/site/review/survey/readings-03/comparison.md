# What the independent readings support · 2 January 2027

[Kerbs](kerbs.md) · [Wall directions](turns.md) · [Jetties](jetties.md) · [Waterline](shore.md) · [All differences, including rejected identifications](comparison.csv)

I compared the returns against d54e64fa after the readers had written down their marks. The new entries record a reading. They confer no extra tolerance and grant no exception. The street table gives nine automatic passes using the builder’s own margins. The independent photographs cannot establish that those nine kerbs are correct to half a metre.

| Comparison | Endpoints compared | Median difference | Largest difference |
|---|---:|---:|---:|
| Kerbs, two dates | 72 | 0.68 m | 5.75 m |
| Jetties, including repeat views | 17 | 6.26 m | 13.93 m |
| Waterline, three samples on each stretch | 39 | 16.45 m | 66.88 m |

For kerbs I measured to the nearest point of the line laid out by [canon.line](../../../../../pipeline/vision/canon.py#L92). For shore stretches I used the corresponding polyline. These distances are lower bounds on an error at any particular corner. For jetties I compared each end with its own counterpart. The [table](comparison.csv) uses physical file lines, including the header. End 1 is the first point. The `check` flag means that the difference exceeds the reader’s own allowance. It does not incorporate the reconstruction’s uncertainty.

## Decisions after comparison

- **Hotel and cinema.** The 1940 picks in kerbs.csv lines 10 and 40 agree on the direction along a band across the front of the hotel. The farther ends lie 16.68 and 14.21 m inside the model boundary. This may be an internal terrace edge. Line 33 on the modern picture misses by 5.58 and 3.42 m. None of those pairs gets credit for the external kerb. Lines 11 and 34 show parts of the cinema side on two dates. One could be a step. Keep the hotel end open.
- **Where the more recent picture disagrees.** Check the first point by the upper shops, both points on the west of the island and the end north of the market. Lines 27, 36 and 39 miss by up to 2.76, 4.81 and 5.75 m. They may be later edges. I have left them in the readings and in the comparison. Do not move the old kerbs to meet them.
- **Jetties.** The old views support a widening on the long town jetty. The mooring pier starts 7.7 m from the provisional reading. At the stub the discrepancy is almost 14 m. The apparent widths in the mosaic cannot establish a clear deck width.
- **Shore.** S04 is 266 m from the stretch bearing the beach name but only 16.5 m from the preceding stretch. S22 likewise reads 139 m from the named rock and 10.3 m from Temenia. I kept the original labels in the raw returns. The reader supplied two additional marks without the model coordinates. S40 and S41 replace those two for comparison and differ by 4.5 and 18.1 m. The source uncertainty ranges from 37 to 187 m across the bay. The earlier chart work exposed some model controls to the reader. They were excluded from this registration. The US print has a date conflict, detailed in [the source account](shore.md#checks-from-the-originals).
- **Buildings.** The seven direction measurements in the adjustment link to the [three sets of original readings](../../../../../pipeline/vision/canon/frame.toml). These are direction measurements only. A position check still requires its own evidence. I did not use a roof angle to certify a wall foot.

## Earlier warning at the club

**Follow-up.** The [built garden check](club-beds.md) found paving in bed one. The repair cleared the bed interiors.

After the builder removed the extra landing and clipped the garden, I repeated the isolated street test on 6587e664. Road and kerb overlap fell to zero for the garden and both beds. The reservation clears the garden by 0.35 m and the house by 4.23 m. The underlying pavement still intersects 68.56 m² of garden in plan, including 4.73 m² and 0.06 m² of the first two beds. Check actual levels in the joined town before accepting the surface. [First test and locations](../readings-02/landing.md).
