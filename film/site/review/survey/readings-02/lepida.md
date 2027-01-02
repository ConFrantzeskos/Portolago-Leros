# Over Lepida, looking towards Gonia

**Hold the shore.** At column 833 the lower edge of the bright reflection puts the beach 41 m seaward of the 1924 line. The top puts it 1.5 m inland. Both readings lie within the same four rows of the print. The five strongest white fronts give places to search for the houses. The photograph cannot give a house count.

## Camera

The [page](https://image.isu.pub/140510090054-0b5db81c40f14aa874c33fad6db7d5a8/jpg/page_2.jpg) is 1022 × 1486. Use original pixel centres from zero at the top left, x right and y down. The upper picture spans about (54,103)–(957,730). Its assumed optical centre is (505.5,416). From **E 4341, N −6211, height 536 m** the [camera](lepida-camera.json) looks **302.58°** clockwise from north, down 15.76°, roll −4.74°, focal length 1505 px.

[Seven shore contacts and three summits](lepida-ties.json) set the far view. The shore numbers count vertices of the first OpenStreetMap island ring from zero. The heights come from Copernicus. Four [chart](chart.md) marks at Lepida set the near view. These are both ends of the outer pier, the inner bend and the far garden corner. **No Gonia marks entered the fit.** The chart registration itself missed seven reserved points by 9.7 m RMS.

- The [shared camera fit](lepida-fit.json) gives 5.41 px RMS per coordinate, 4.38 on the short spur and four ends of the strokes across the water, 4.17 including a possible 5 m roof near Orologio. The [residuals](lepida-checks.csv) are projected minus observed. These checks share the chart registration.
- Formal one-sigma errors are 24, 21 and 12 m in E, N and height, 19 px in focal length. Omitting the garden corner moves the station 29 m. The robust screen flags shore 743, shore 756 and ridge −263. Removing all three leaves a 4.21 px check error and changes the 41 m result to 43 m. The [radial trial](lepida-fit-radial.json) improves training error by 0.22 px but worsens the checks. Both distortion terms are smaller than their formal errors. Keep them zero.
- [Five eastern rocks](lepida-rock-ties.json) in place of every chart mark give [E 4292, N −6166, height 512 m](lepida-rock-camera.json), azimuth 302.40°, down 15.65°, roll −4.72°, focal length 1479 px. The four chart marks then miss by 3.8 px per coordinate. The eastern identifications were reviewed after the first comparison. An earlier identification of vertex 1015 with the garden bend failed by over 100 px. It is near the pier root.
- The [fourteen trials](lepida-variants.csv) include a free centre, changes of scale along y and changes of controls. Freeing the centre moves it to (453,620) for only 0.22 px improvement. Allow roughly 100 m in station, 40 m in height and 60 px in focal length across the trials. The screened and radial fits above are separate from the [trial cameras](lepida-variants.json).

## Shore at Gonia

[The 37 marks](lepida-shore.csv) include 13 on the rock, 19 on the beach and five detached or uncertain. Project the apparent contact to sea level with the shared `photogrammetry.ray_to_z` and measure the shortest distance to the [ordered 1924 trace](chart.md). Positive means seaward. The projected chart row at the same column is a separate check in image space. R01 and R02 precede the trace and have no comparison.

| Whole-page columns | Marks | Median difference | Same marks using eastern rocks | Median row difference |
|---|---|---:|---:|---:|
| 738–788 | R03–11 | +9 m | +9 m | +1.2 px |
| 803–843 | B01–07 | +32 m | +37 m | +3.4 px |
| 853–893 | B08–12 | +23 m | +27 m | +2.1 px |
| 903–955 | B13–19 | −7 m | −2 m | −0.7 px |

The largest beach offset is B06 (833,254), E 2293 N −4129. The chart projects at row 250.1. The bright front ends at 249. Rows 250–253 contain a dark streak. The edge of the reflection can easily be mistaken for the edge of land. At row 254 the fourteen cameras give +26 to +49 m. Changing the pick by up to four pixels gives −3 to +82 m. The CSV varies the pick, camera and sea level (±0.25 m) separately. The dashed mark P01–02 below the point and P04–05 below a white front have no secure landing outline.

## White marks

[All 52 patches](lepida-marks.csv) include connected parts, rock, glare and distant flecks. Roof and foot mean the top and bottom of the light area. For each lower pick the table gives the grid at z = 0, 2 and 5 m. Here are the five clearest upright candidates at **assumed +2 m**. The last column is the greatest move from that point when changing cameras, testing all four corners of the pick tolerance and using levels 0 and 5. This measures sensitivity, not confidence.

| Mark | Lower pick | E, N in m | Shift for one row | Outer trial |
|---|---|---|---:|---:|
| 12 | 818,250 | 2246, −4122 | 10.9 m | 51 m |
| 15 | 838,249 | 2272, −4094 | 10.8 m | 52 m |
| 17 | 855,249 | 2300, −4077 | 10.8 m | 52 m |
| 19 | 889,246 | 2334, −4020 | 10.8 m | 53 m |
| 26 | 944,250 | 2451, −4000 | 10.3 m | 53 m |

The two lobes at columns 791 and 799 give (2200,−4149) and (2229,−4156). Marks 11–17 share a light strip. Mark 26 could correspond to the isolated garden square on the chart, about 15 m away. Even a one-row slip can change the identification. The sampled columns apply the model ground at the sea-level intercept once, only if within 0–5 m. That ground is a later estimate. Higher hillside marks can lie far outside the assumed height range.

## Lepida and date

The solid oblong by the quay on X0017 has corners near (1416,1121), (1438,1132), (1435,1140), (1413,1129), roughly 64 × 22 m. Its centre projects to (651,537) at zero and (651,532) at +6 m. At x 634–647, y 526–542, 230 of 238 pixels reach at least 250 on a 255-point scale. The narrow dark edge from (649,526) to (661,544) runs along the water. **Roof or levelled ground cannot be distinguished.** The chart carries the evidence for the building.

The pier, bend, garden, spur and interrupted strokes across water appear in both sources. Ships and terracing appear in the photograph. Smaller separate blocks on the chart cannot be distinguished in the print. The caption identifies a Doria-class ship and destroyers. It dates the photograph to the end of the 1920s. Nothing here gives a particular year.

**What** — Independent reading of the air view and a test of the chart against the photograph.
**Sources** — O0567 and X0120 share one page of L. Alberghini Maltoni, *La battaglia di Lero*, p. 4, credit AUSSMA. X0017 fig. 3, survey 1924, chart issued in 1925.
**Sheets** — Camera, verified, land and layers.
**Seen by** — Separate readers of camera, white marks and quay. Codex checked the projections and returned the figures before seeing the builder’s draft.
**Inferred** — Apparent water contact and possible front positions.
**Needs** — A print retaining detail in the whites and another angle showing the wall feet.
