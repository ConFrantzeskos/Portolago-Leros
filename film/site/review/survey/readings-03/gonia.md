# The two lines at Gonia · Codex · 2 January 2027

**The outer stroke west of the harbour belongs to the mooring pier. The quay runs inland of it.** Between them the [naval plan](../../../archive/base-plan.jpg) shows three crossings. On the 2024 picture two gaps interrupt the pier. The middle crossing remains conspicuous. A continuous line on the plan and an interrupted one today are compatible with the unbroken pier on the [1943 mosaic](jetties.md).

[57 plan marks](gonia-plan.csv) · [18 modern sections](gonia-today.csv) · [Quay and piers](../../../../../pipeline/vision/canon/edge.toml) · [Shore outlines](../../../../../pipeline/vision/canon/land.toml)

## West quay and pier

The first reader marked the water-side stroke W. Its middle three marks lie 15.0–15.4 m from the wall and 0.4–1.9 m from the mooring axis. I asked for a separate reading of the inland line before giving the reader the registration. The seven additional sections separate three strokes. I is the shore, J faces it across the channel, and O repeats the outer stroke W. At crossings 2, 3 and 4 the width from I to J is 11.85, 11.79 and 11.13 m, measured normal to the mooring. J to O gives 3.71, 4.31 and 4.61 m. The middle crossing ends near E 2271.6, N −4208.6 on J. A cross stroke in the channel cannot locate the spur projecting out to sea.

| Check | Result | Limit of the comparison |
|---|---|---|
| I1–I5, main face | 0.44–1.04 m to the model wall and 0.14–1.43 m to the broader west shore | The turn I0 is 2.15 m from the wall. At I6 the wall has ended, 7.68 m away. I6 is 3.65 m from the shore. |
| W1 to W5 | Straight span 192.30 m | This is one rim, with the last mark at the turn onto the landing. |
| Midpoints of J and O, sections 1–6 | 0.06–1.73 m from the mooring axis | The drawing gives a strip. Its material and the dates of the links remain unknown. |
| Three modern wall marks | 0.12–0.38 m from the wall | A modern comparison sharing the base image. |
| Nine modern deck midpoints | 0.13–1.37 m from the axis | Three on each fragment. Width normal to the axis 3.83–4.23 m, median 4.06 m. The model uses 4.30 m. |

**Keep 10 m on the west shore and 7.70 m for the extent of the mooring.** The surviving pieces support its direction. They cannot fix the attachments of 1938 or justify reducing the earlier endpoint allowance. The 1.33 m working limit on the long face of the naval wall concerns that face alone.

## North quay

B1 falls 0.7 m from the angled wall. N1–N6 miss the straighter wall by 0.6–2.4 m and the shore by 2.0–4.4 m. The turn N7–N8 continues beyond the model wall and comes within 1.6 m of the shore. The first mark of the bend and the later shore do not distinguish a round transition from a pair of straight runs in 1938. **Keep 8 m on the north shore.**

The reader proposed a tentative short diagonal M1–M4 based on broken ink and a possible transverse head. M1 is at E 2333.5, over 120 m from the model's northern jetty. Its continuation is uncertain. The dark R line runs into writing. Neither that group nor the tiny marks on the southern arm supply an earlier witness for the stub or the northern jetty. Keep both in the August 1943 record only.

## Southern landing

The A1–A5 axis runs from (2295.55, −4303.02) to the centre of the loop at (2366.92, −4306.70). It spans **71.47 m**, against 72.17 m for the recorded line. End to corresponding end gives **7.48 and 6.15 m**. The plan lies south of the model by 3.07–4.62 m across. A6 is the rim of the loop. The two pairs U and D are about 3.04 m apart. With several pixels of doubt at each stroke this does little to settle the width.

Today the harbour-facing lip at three sections runs **2.21–2.87 m south** of the old centreline. For a symmetric 5 m deck its north edge would lie 2.5 m north. The rebuilt apron has a step, with a projecting outer part extending far beyond the historical head. It would be unsafe to equate the modern lip with the side of the old walk. **Keep the 9.76 m allowance** and the older axis pending a dated works drawing. The plan supports a roughly 72 m arm. It does not resolve the root seen faintly in 1943.

## How to repeat

- The [base plan registration](../readings-02/roadplan.md) uses the cropped X0183 plate, 990 × 1268. For u,v in the table use x = u − 0.5 and y = v − 0.5. Then E = 1939.44591 + 0.61014261 x − 0.00279746 y and N = −3587.80568 − 0.00279746 x − 0.61014261 y. Six held-out centres gave 2.72 m RMS and 4.87 m worst. The pixel doubts apply to re-reading ink, conditional on identification.
- A separate reader measured the [Esri tiles](../../../../../research/catalogue/codex.csv) before seeing any model positions. X0305 shows the attachment. X0359, X0360 and X0361 carry the sections, all from GE01 on 10 August 2024, coverage X0340. The reader chose each edge by eye and interpolated at grey 115. Thresholds 95 and 135 and adjacent lines changed the picks by under 1 px except the final curved shoulder, 1.46 px. The table allows 2–3 px per edge. Esri reports 5 m accuracy for the coverage.
- Tile coordinates start on the upper left outer edge. Add u,v directly to 256 times the tile column and row at zoom 18. Convert the web map pixel to longitude and latitude, then to the town grid with [ruler.utm](../../../../../pipeline/vision/ruler.py). For a pair the table reports the midpoint. Project the span onto the normal to the first-to-last mooring direction. The signed column on the southern arm uses positive north across its eastward axis. Other distances are to finite lines. Measuring all five distances for each plan point exposes alternative identifications. Only like edges and corresponding ends can be compared directly.

All four limits are proposals for the stated uses. The photographs and plan share errors within each source. A close numerical fit cannot date a surviving section.
