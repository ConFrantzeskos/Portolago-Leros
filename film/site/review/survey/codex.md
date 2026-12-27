# The ground at Lakki · First independent readings

**Keep the frame open.** The modern pictures disagree even at the quays. A camera fitted to the market and Via Querini nearly finds the two roofs across the road. It misses the apparent 1940 wall by as much as 55 pixels. There is no case yet for shifting a building or carrying today’s pier back in time.

[631 observations](codex.csv) · [32 camera readings](codex-methods/camera.csv) · [Cubic curve](codex-methods/curve.csv) · [Replay](codex-methods/replay.py)

| Question | What the first readings allow |
| --- | --- |
| [0 · Frame](codex-methods/frame.md) | 16 waterfront corners on three modern records. With each sector held out in turn, a shift, turn and uniform scale leave 1.35–1.90 m RMS against the 0.5 m target. Two captures share a processing chain. The same ground corners have yet to be established on the old photographs. |
| 1 · Levels | No verified link between the architects’ zero and mean sea level. Blank heights mean unknown. Keep sewer inverts, paving, floor labels and satellite surface readings separate. |
| [2 · Water](codex-methods/water.md) | 955.81 m of modern edge. 192 five-metre stations, 10 joins and 4 pier readings. The main sweep fits a cubic to 0.60 m RMS on the picks. A single circle misses by 7.82 m RMS. Absolute allowances are 6–8 m. Keep the 18 M40 and 28 G43 readings separate. The photographs cannot locate the wall top every 5 m. |
| [3 · Streets](codex-methods/streets.md) | 195 readings. Five possible 1940 road widths below the hall run from 9.9 to 10.9 m with about 2 m uncertainty. All five are in one 24 m stretch. The pale far margin might be a change of paving. The modern spans cover a different length. |
| [4 · Places](codex-methods/places.md) | 136 modern outline corners in 33 groups, with turns. These may be roof edges. Casa Rossa, house 26 and the warehouse need identification. No bottom corner has a surveyed elevation. |
| [Camera](codex-methods/camera.md) | 23 market and Querini features. At an assumed scale and roof levels, 2 of 23 lie within 0.5 m. The left tangent of the cinema rim misses by 4.12 px and the hotel tower corner by 8.62 px. The later paving edge lies 18.55–55.07 px to the right of the earlier dark crest. The images cannot establish how far the wall moved. |

**How to read the table.** Fresh readers used raw inputs for each subject. Codex assembled their results without adopting coordinates from the town. Every row is **found**. A marks a period image, B a modern reading and D an interpretation. The grade belongs to the evidence. Its registration is still a trial. Coordinates use [the brief’s grid](../briefs/survey.md). A24 denotes the 2024 view, M40 the oblique labelled 1940, G43 the mosaic labelled 1943. Only the first is sampled every five metres. Error allowances are working estimates. No averaging across dates.

**Ruler checked locally.** Nine marks per square. The worst errors reported at 60, 120, 300 and 800 m were 0.000, 0.001, 0.007 and 0.007 m respectively. The separate PROJ comparison gave 0.10 mm at most. This tests the conversion. The imagery has its own error.

Run `python3.12 -B film/site/review/survey/codex-methods/replay.py` from the checkout. Known cases run before the readings. The program regenerates the tables, compares the three linked files and keeps the intermediate work under `work/ground-test/observations`. The comparison of 14 roofs stays outside the ground table. **Next evidence needed** is a set of surveyed hard points tied to a known level, identifiable today and on a dated vertical view.
