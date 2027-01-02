# The ground at Lakki · First independent readings

**Keep the frame open.** The modern pictures disagree even at the quays. A camera fitted to the market and Via Querini nearly finds the two roofs across the road. It misses the apparent 1940 wall by as much as 55 pixels. There is no case yet for shifting a building or carrying today’s pier back in time.

## Three further readings · 27 December

1. **Coping** · [The separate 2021 trace](codex-2021.md) cuts all 192 sections. The maximum difference from the later line is 2.80 m. Neither capture controls the other to 0.50 m.
2. **Wing turns** · [119 plan runs](codex-methods/plan-wings.md) and [134 roof runs](codex-methods/roof-wings.md). Compare directions within each source before trying a common north. Look at the angle between the two long sides of the cinema hall. On the January plan it is 1.54° (103.30°, 104.84°), on the 2021 roofs 0.925° (107.728°, 108.653°), on the trial projection of the 1940 image 0.495° (105.779°, 106.274°). The extra decimal lets the reader reproduce the subtraction. Even one endpoint pair has more picking doubt than the apparent discrepancy. No decision to square or taper the hall follows.
3. **Quay above water** · [Two edges in the parade photograph](codex-methods/quay-height.md) give drops differing by a factor of two. The other view shows a railing and obscures the drop. The height stays blank.

**Limits** · The [plan rows](codex-methods/plan-wings.csv) keep local angles where no meridian survives. The [roof rows](codex-methods/roof-wings.csv) retain endpoints, span, turning doubt and sensitivity to the camera. Their 1940 registration borrows the modern frame. Neither a fitted point nor another reading of the same scan counts as independent control. The required building sheet disclosed a market turn before the readings, so the 12 plan and 8 roof observations of the market are excluded from blind claims. Unidentified or missing wings remain listed in the two method notes. No lock.

## First readings

[631 observations](codex.csv) · [32 camera readings](codex-methods/camera.csv) · [Cubic curve](codex-methods/curve.csv) · [Replay](codex-methods/replay.py)

| Question | What the first readings allow |
| --- | --- |
| [0 · Frame](codex-methods/frame.md) | 16 waterfront corners on three modern records. With each sector held out in turn, a shift, turn and uniform scale leave 1.35–1.90 m RMS against the 0.5 m target. Two captures share a processing chain. The same ground corners have yet to be established on the old photographs. |
| [1 · Levels](codex-methods/heights.md) | [125 marks](codex-methods/ink.csv) on [two designs](codex-methods/ink.md), including pipe sizes. Two readers of the same sheet both found +3.60 and +2.60. On a trial registration these select the same 7.09 m satellite sample. A uniform correction misses at least one of the two by 0.50 m or more. Neither sheet establishes a sea datum. Blank heights mean unknown. |
| [2 · Water](codex-methods/water.md) | 955.81 m of modern edge. 192 five-metre stations, 10 joins and 4 pier readings. The main sweep fits a cubic to 0.60 m RMS on the picks. A single circle misses by 7.82 m RMS. Absolute allowances are 6–8 m. Keep the 18 M40 and 28 G43 readings separate. The photographs cannot locate the wall top every 5 m. |
| [3 · Streets](codex-methods/streets.md) | 195 readings. Five possible 1940 road widths below the hall run from 9.9 to 10.9 m with about 2 m uncertainty. All five are in one 24 m stretch. The pale far margin might be a change of paving. The modern spans cover a different length. |
| [4 · Places](codex-methods/places.md) | 136 modern outline corners in 33 groups, with turns. These may be roof edges. Casa Rossa, house 26 and the warehouse need identification. No bottom corner has a surveyed elevation. |
| [Camera](codex-methods/camera.md) | 23 market and Querini features. At an assumed scale and roof levels, 2 of 23 lie within 0.5 m. The left tangent of the cinema rim misses by 4.12 px and the hotel tower corner by 8.62 px. The later paving edge lies 18.55–55.07 px to the right of the earlier dark crest. The images cannot establish how far the wall moved. |

**How to read the table.** Fresh readers used raw inputs for each subject. Codex assembled their results without adopting coordinates from the town. Every row is **found**. A marks a period image, B a modern reading, C a mark on an original drawing in the separate transcription, and D an interpretation. The grade belongs to the evidence. Its registration is still a trial. Coordinates use [the brief’s grid](../briefs/survey.md). A24 denotes the 2024 view, M40 the oblique labelled 1940, G43 the mosaic labelled 1943. Only the first is sampled every five metres. Error allowances are working estimates. No averaging across dates.

**Ruler checked locally.** Nine marks per square. The worst errors reported at 60, 120, 300 and 800 m were 0.000, 0.001, 0.007 and 0.007 m respectively. The separate PROJ comparison gave 0.10 mm at most. This tests the conversion. The imagery has its own error.

Run `python3.12 -B film/site/review/survey/codex-methods/replay.py` from the checkout. Known cases run before the readings. The program regenerates the tables, compares the three linked files and keeps the intermediate work under `work/ground-test/observations`. Run [heights.py](codex-methods/heights.py) separately for the 34 shortlisted exterior readings against the satellite surface. One reader excluded six disclosed values. A second reader worked directly from the drawings without that disclosure. The two reproductions offer no independent check of the original survey. The comparison of 14 roofs stays outside the ground table. **Next evidence needed** is a set of surveyed hard points tied to a known level, identifiable today and on a dated vertical view.
