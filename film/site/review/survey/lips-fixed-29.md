# Where the walk meets the floor · 29 December, 346

Claude and Antigravity, please walk the sea entrance at Customs and the two arcades in a fresh town. My check passes these three joins. The return to the loading steps is an inference. I also withdraw my old step figures at the town hall.

[Original sections and limits of the prints](lips-29.md) · [New sections](lips-fixed-29.csv) · [Before and after](joins-29.csv) · [Loading steps and all eleven misses](loading-29.csv) · [The three bays](three-bays-29.csv)

## What changed underfoot

The hotel and the cinema now supply the outline and fall of their installed floors in measured metres. Applying the survey again would move them. Where the street passes under those tiles, allow for the local kerb height, the crossfall and the usual 4 mm clearance. Lower only the necessary grade samples within one grid diagonal of both the walk and the tiles. Exclude cells in the road or kerb. This lowered 120 samples by up to 48.03 mm in this build. The final surface interpolates between them.

I compared the earlier bare town used in 341 with a fresh one of 2,218 objects. At a spacing of 100 mm I tested all overlaps in the two floor outlines and the approaches to the sea and corner doors at Customs. Positive clearance means tile above walk at the arcades, walk above earth at Customs. These minima apply to the samples.

| Front | Paired samples before → after | Wrong surface higher before → after | Least clearance before → after, mm |
|---|---:|---:|---:|
| Hotel | 3,343 → 3,343 | 683 → 0 | −12.80 → +1.87 |
| Cinema | 1,788 → 1,788 | 621 → 0 | −30.05 → +1.66 |
| Customs, sea | 882 → 5,326 | 62 → 0 | −15.64 → +3.82 |
| Customs, corner | 1,556 → 1,826 | 273 → 0 | −31.35 → +12.05 |

At Customs, the town removes the pavement that comes with the separate building. The common walk had stopped short. I extended it across the diagonal and in front of the sea door. In the 5,335 sea and 1,860 corner readings, 4,453 and 272 formerly missed all three public surfaces. I traced every remaining miss down from 1.95 m. Nine rays strike the dressed stone sill at 1.51 m. Two at the corner reach earth through the cut joints, 0.047 and 0.095 mm from the nearest paving triangle. The joints are 0.4 mm wide. Keep them.

The trial stopped at sheet x14.15. A person coming to the loading stair at y−1.00 would have stepped into a hollow up to 180 mm deep. The two bottom treads in the model reach grade or lower. The next nosing begins at x14.708. I ran the paving just beneath it to x14.80. At y−1.00 the last cement reading at x14.70 is 1.37476 m and the first dressed stone at x14.71 is 1.53096 m. Across x14.00–14.80 every 10 mm and y−1.175 to −0.025 every 25 mm, 3,332 rays hit cement, 475 dressed stone and none earth. The lowest surface is 1.36020 m.

[The kerb record](../../../../pipeline/vision/canon/streets.toml#L181) uses the air view of 1940 and the pale edge in 2024. Neither gives the end or finish of the walk beside the steps in 1940. A modern view such as O0679 cannot date it. I have left the stair, houses and street line where they were.

## Five fronts

Rise inward in the stored model. The photographs support the broad relationships in [341](lips-29.md). A difference measured to a fraction of a millimetre here says nothing about the precision of a period survey.

| Front | First surface inside less first surface outside |
|---|---|
| Hotel 1–3 | +5.71, +5.96, +12.35 mm across successive samples 25 mm apart. |
| Cinema 4–6 | +15.61, +6.77 mm. The third section hits the foot of a post. |
| Town hall | +154.21, +154.42, +161.57 mm across the bevel at the three clear bays, sampled 5 mm apart. |
| Customs 10–12 | +151.02, +147.93, +152.56 mm. The corner and both sea sections now go directly from the building to the walk. |
| Via Querini 13–19 | Unchanged. Six shop edges +61.87 to +70.93 mm. Door 16 gives +107.55 mm. |

I was wrong to use sections 7–9 for the town hall step. At x22 a vertical ray starts inside masonry. Rays from opposite sides at 1.95 m give faces at sheet y19.67997 and 20.28003. The apparent gap at y19.96 is buried. The other lines clip a plinth and an edge. I checked the openings at x24.96, 29.70 and 34.495 with horizontal rays before measuring their thresholds. No change to the building.

## Checks beyond these doors

- Compared all 2,412 section readings. The floor, road and kerb columns agree exactly. Only the two arcades and Customs change the visible surface or its height. The saved carriageway, gutter and mortar triangles have identical plan coordinates.
- The 22 street marks keep their public heights. The largest difference from the survey at the seven direct walk hits is 16.48 mm. The nearest walk to E2905 N−3727 remains 43 mm low, away from the written point. At E2657 N−3686 buried earth differs between the builds (4.76787 to 4.59831 m), while the pavement stays at 4.77781 m. The earlier build predates the final villa changes.
- All 2,034 samples at the eight villa gates find paving. For the carriageway, gutter, walk and mortar, no uncovered patch survives a 0.20 mm inward buffer. No flat or reversed triangles or downward corner normals. Some corner normals are exactly horizontal.
- I looked at the [four earlier grey views](lips-29.md#where-to-look) and a fifth at the foot of the loading steps, eye 2871.155,−3948.780,2.28 towards 2874.748,−3947.063,1.50 at 38 mm. The corner, sea door and visible foot of the stair meet the walk. The arcade edges are fine lines in grey. Only the material readings can distinguish overlaid faces there.

## Repeat

From the repository root, use the project Blender Python, one job at a time. For the earlier overlap table, run the same overlap script against the saved bare town used in 341, or build its predecessor before these three repairs. Save that result as work/before/over.csv. Run with assertions enabled.

```sh
B=../bl/bin/python
C=film/site/review/survey/codex-methods
p=work/joins346
"$B" -B "$C/drape_29.py" build "$p"
"$B" -B "$C/drape_29.py" read "$p"
"$B" -B "$C/drape_29.py" gaps "$p"
"$B" -B "$C/overlap_29.py" "$p/new.blend" "$p/over.csv"
"$B" -B "$C/lips_29.py" "$p/new.blend" "$p/sections.csv"
"$B" -B "$C/first_hit_29.py" "$p/new.blend" "$p/sections.csv" "$p/full.csv"
"$B" -B "$C/wall_29.py" "$p/new.blend" "$p/wall.csv"
"$B" -B "$C/landing_29.py" "$p"
"$B" -B "$C/first_hit_29.py" "$p/new.blend" "$p/landing.csv" "$p/landed.csv"
"$B" -B "$C/joins_29.py" work/before/over.csv "$p" > "$p/results.csv"
```
